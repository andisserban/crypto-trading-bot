#!/usr/bin/env python3
"""
Paper Trading Bot - MACD Strategy
Runs on real-time data, simulates trades, reports daily
"""

import ccxt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import json
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from strategies_v2 import MACDStrategy

class PaperTradingBot:
    """
    Paper trading bot that simulates trades on real-time data
    """
    
    def __init__(self, symbol='BTC/USDT', timeframe='1h', initial_capital=10000,
                 risk_per_trade=0.02, fee_rate=0.001, exchange_name='bybit'):
        """
        Initialize paper trading bot
        """
        self.symbol = symbol
        self.timeframe = timeframe
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.risk_per_trade = risk_per_trade
        self.fee_rate = fee_rate
        
        # Initialize exchange
        self.exchange = getattr(ccxt, exchange_name)({
            'enableRateLimit': True,
        })
        
        # Initialize strategy
        self.strategy = MACDStrategy(12, 26, 9)
        
        # Trading state
        self.position = 0  # 0 = no position, 1 = long
        self.position_size = 0
        self.entry_price = 0
        self.stop_loss = 0
        self.take_profit = 0
        
        # History
        self.trades = []
        self.equity_history = []
        
        # Load state if exists
        self.load_state()
        
    def load_state(self):
        """Load previous state if exists"""
        state_file = f'paper_trading_state_{self.symbol.replace("/", "_")}.json'
        if os.path.exists(state_file):
            with open(state_file, 'r') as f:
                state = json.load(f)
                self.current_capital = state.get('capital', self.initial_capital)
                self.trades = state.get('trades', [])
                self.equity_history = state.get('equity_history', [])
                print(f"📂 Loaded previous state. Capital: ${self.current_capital:.2f}")
    
    def save_state(self):
        """Save current state"""
        state = {
            'capital': self.current_capital,
            'trades': self.trades,
            'equity_history': self.equity_history,
            'last_update': datetime.now().isoformat()
        }
        state_file = f'paper_trading_state_{self.symbol.replace("/", "_")}.json'
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)
    
    def fetch_data(self, limit=100):
        """Fetch recent OHLCV data"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(self.symbol, self.timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            return df
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return None
    
    def check_position(self, current_price, high, low):
        """Check if stop loss or take profit hit"""
        if self.position == 1:
            # Check stop loss
            if low <= self.stop_loss:
                self.close_position(self.stop_loss, 'stop_loss')
                return True
            
            # Check take profit
            if high >= self.take_profit:
                self.close_position(self.take_profit, 'take_profit')
                return True
        
        return False
    
    def open_position(self, price):
        """Open a long position"""
        # Calculate position size based on risk
        risk_amount = self.current_capital * self.risk_per_trade
        stop_distance = price * 0.02  # 2% stop
        self.position_size = risk_amount / stop_distance
        
        # Limit to available capital
        max_position = (self.current_capital * 0.95) / price
        self.position_size = min(self.position_size, max_position)
        
        self.entry_price = price
        self.stop_loss = price * 0.98  # 2% stop
        self.take_profit = price * 1.04  # 4% target
        self.position = 1
        
        # Apply fee
        self.current_capital -= self.position_size * price * self.fee_rate
        
        trade = {
            'type': 'entry',
            'timestamp': datetime.now().isoformat(),
            'price': price,
            'size': self.position_size,
            'stop_loss': self.stop_loss,
            'take_profit': self.take_profit,
            'capital': self.current_capital
        }
        self.trades.append(trade)
        
        print(f"📈 OPEN LONG at ${price:.2f} | Size: {self.position_size:.4f} | "
              f"SL: ${self.stop_loss:.2f} | TP: ${self.take_profit:.2f}")
        
        self.save_state()
    
    def close_position(self, price, reason):
        """Close the current position"""
        if self.position == 0:
            return
        
        pnl = (price - self.entry_price) * self.position_size
        pnl_pct = (price - self.entry_price) / self.entry_price * 100
        
        # Apply fee and update capital
        self.current_capital += pnl - (self.position_size * price * self.fee_rate)
        
        trade = {
            'type': 'exit',
            'timestamp': datetime.now().isoformat(),
            'price': price,
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'reason': reason,
            'capital': self.current_capital
        }
        self.trades.append(trade)
        
        emoji = "✅" if pnl > 0 else "❌"
        if reason == 'stop_loss':
            print(f"🛑 STOP LOSS at ${price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)")
        elif reason == 'take_profit':
            print(f"🎯 TAKE PROFIT at ${price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)")
        else:
            print(f"📉 CLOSE at ${price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%) {emoji}")
        
        # Reset position
        self.position = 0
        self.position_size = 0
        self.entry_price = 0
        
        self.save_state()
    
    def run_cycle(self):
        """Run one trading cycle"""
        print(f"\n{'='*60}")
        print(f"🔄 Paper Trading Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        # Fetch data
        df = self.fetch_data(limit=100)
        if df is None:
            print("❌ Failed to fetch data")
            return
        
        current_price = df['close'].iloc[-1]
        high = df['high'].iloc[-1]
        low = df['low'].iloc[-1]
        
        print(f"📊 {self.symbol} Price: ${current_price:.2f}")
        print(f"💰 Paper Capital: ${self.current_capital:.2f}")
        print(f"📈 Position: {'LONG' if self.position == 1 else 'NONE'}")
        
        # Update equity history
        self.equity_history.append({
            'timestamp': datetime.now().isoformat(),
            'equity': self.current_capital,
            'price': current_price
        })
        
        # Check if position should be closed (SL/TP)
        if self.position == 1:
            if self.check_position(current_price, high, low):
                return  # Position closed
        
        # Generate signals
        df = self.strategy.generate_signals(df)
        signal = df['signal'].iloc[-1]
        
        # Check for entry signal
        if self.position == 0 and signal == 1:
            print("🚀 Entry signal detected!")
            self.open_position(current_price)
        
        # Check for exit signal
        elif self.position == 1 and signal == -1:
            print("🔻 Exit signal detected!")
            self.close_position(current_price, 'signal')
        
        else:
            print("⏳ No action needed")
        
        self.save_state()
    
    def get_stats(self):
        """Get trading statistics"""
        completed_trades = [t for t in self.trades if t['type'] == 'exit']
        
        if not completed_trades:
            return "No completed trades yet"
        
        winning_trades = [t for t in completed_trades if t['pnl'] > 0]
        losing_trades = [t for t in completed_trades if t['pnl'] <= 0]
        
        win_rate = len(winning_trades) / len(completed_trades) * 100
        total_pnl = sum([t['pnl'] for t in completed_trades])
        
        sl_exits = len([t for t in completed_trades if t.get('reason') == 'stop_loss'])
        tp_exits = len([t for t in completed_trades if t.get('reason') == 'take_profit'])
        signal_exits = len([t for t in completed_trades if t.get('reason') == 'signal'])
        
        stats = f"""
📊 PAPER TRADING STATISTICS
{'='*60}
Initial Capital: ${self.initial_capital:,.2f}
Current Capital: ${self.current_capital:,.2f}
Total Return: {((self.current_capital - self.initial_capital) / self.initial_capital * 100):+.2f}%

Total Trades: {len(completed_trades)}
Win Rate: {win_rate:.1f}%
Total P&L: ${total_pnl:,.2f}

Exit Breakdown:
  🎯 Take Profit: {tp_exits}
  🛑 Stop Loss: {sl_exits}
  📉 Signal: {signal_exits}
{'='*60}
"""
        return stats
    
    def run_continuous(self, interval_minutes=60):
        """Run bot continuously"""
        print(f"🚀 Starting Paper Trading Bot")
        print(f"Symbol: {self.symbol}")
        print(f"Timeframe: {self.timeframe}")
        print(f"Strategy: MACD (12, 26, 9)")
        print(f"Initial Capital: ${self.initial_capital}")
        print(f"\n⏱️  Checking every {interval_minutes} minutes...")
        print(f"Press Ctrl+C to stop\n")
        
        try:
            while True:
                self.run_cycle()
                
                # Print stats every cycle
                print(self.get_stats())
                
                # Wait for next cycle
                print(f"\n⏳ Sleeping for {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Bot stopped by user")
            print(self.get_stats())
            self.save_state()

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Paper Trading Bot')
    parser.add_argument('--symbol', default='BTC/USDT', help='Trading pair')
    parser.add_argument('--timeframe', default='1h', help='Timeframe (1h, 4h)')
    parser.add_argument('--capital', type=float, default=10000, help='Initial capital')
    parser.add_argument('--interval', type=int, default=60, help='Check interval (minutes)')
    parser.add_argument('--stats', action='store_true', help='Show stats only')
    
    args = parser.parse_args()
    
    bot = PaperTradingBot(
        symbol=args.symbol,
        timeframe=args.timeframe,
        initial_capital=args.capital
    )
    
    if args.stats:
        print(bot.get_stats())
    else:
        bot.run_continuous(interval_minutes=args.interval)

if __name__ == "__main__":
    main()
