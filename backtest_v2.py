import pandas as pd
import numpy as np
from datetime import datetime

class BacktesterV2:
    """
    Paper trading backtest engine V2 with Risk Management
    - Stop loss
    - Take profit
    - Position sizing
    """
    
    def __init__(self, initial_capital=10000, risk_per_trade=0.02, fee_rate=0.001):
        """
        initial_capital: Starting capital in USD
        risk_per_trade: Risk per trade (0.02 = 2% of capital)
        fee_rate: Trading fee (0.001 = 0.1% for Bybit)
        """
        self.initial_capital = initial_capital
        self.risk_per_trade = risk_per_trade
        self.fee_rate = fee_rate
        self.trades = []
        self.equity_curve = []
    
    def run(self, df, strategy, verbose=True):
        """
        Run backtest on historical data with stop-loss and take-profit
        """
        # Generate signals
        df = strategy.generate_signals(df)
        
        # Initialize tracking variables
        capital = self.initial_capital
        position = 0  # 0 = no position, 1 = long
        position_size = 0
        entry_price = 0
        stop_loss = 0
        take_profit = 0
        
        self.trades = []
        self.equity_curve = []
        
        for i, (timestamp, row) in enumerate(df.iterrows()):
            current_price = row['close']
            high = row['high']
            low = row['low']
            signal = row['signal']
            
            # Calculate current equity
            if position == 0:
                equity = capital
            else:
                unrealized_pnl = (current_price - entry_price) * position_size
                equity = capital + unrealized_pnl
            
            self.equity_curve.append({
                'timestamp': timestamp,
                'equity': equity,
                'price': current_price,
                'position': position
            })
            
            # Check stop loss / take profit for open position
            if position == 1:
                # Check if stop loss hit
                if low <= stop_loss:
                    # Stop loss triggered
                    exit_price = stop_loss
                    pnl = (exit_price - entry_price) * position_size
                    pnl_pct = (exit_price - entry_price) / entry_price * 100
                    capital = capital + pnl - (position_size * exit_price * self.fee_rate)
                    position = 0
                    
                    self.trades.append({
                        'type': 'exit',
                        'timestamp': timestamp,
                        'price': exit_price,
                        'side': 'long',
                        'pnl': pnl,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'stop_loss',
                        'equity_after': capital
                    })
                    
                    if verbose:
                        print(f"🛑 STOP LOSS at ${exit_price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)")
                    continue
                
                # Check if take profit hit
                if high >= take_profit:
                    # Take profit triggered
                    exit_price = take_profit
                    pnl = (exit_price - entry_price) * position_size
                    pnl_pct = (exit_price - entry_price) / entry_price * 100
                    capital = capital + pnl - (position_size * exit_price * self.fee_rate)
                    position = 0
                    
                    self.trades.append({
                        'type': 'exit',
                        'timestamp': timestamp,
                        'price': exit_price,
                        'side': 'long',
                        'pnl': pnl,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'take_profit',
                        'equity_after': capital
                    })
                    
                    if verbose:
                        print(f"🎯 TAKE PROFIT at ${exit_price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)")
                    continue
            
            # Check for entry signal (buy)
            if position == 0 and signal == 1:
                # Calculate position size based on risk
                # Risk = 2% of capital
                # Position size = Risk / Stop loss distance
                risk_amount = capital * self.risk_per_trade
                stop_distance = current_price * 0.02  # 2% stop loss
                position_size = risk_amount / stop_distance
                
                # Limit position size to available capital
                max_position = (capital * 0.95) / current_price  # 95% max to leave room for fees
                position_size = min(position_size, max_position)
                
                entry_price = current_price
                stop_loss = entry_price * (1 - 0.02)  # 2% stop
                take_profit = entry_price * (1 + 0.04)  # 4% target (1:2 risk/reward)
                position = 1
                
                # Apply entry fee
                capital = capital - (position_size * entry_price * self.fee_rate)
                
                self.trades.append({
                    'type': 'entry',
                    'timestamp': timestamp,
                    'price': entry_price,
                    'side': 'long',
                    'size': position_size,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'equity_before': capital
                })
                
                if verbose:
                    print(f"📈 BUY at ${entry_price:.2f} | Size: {position_size:.4f} | "
                          f"SL: ${stop_loss:.2f} | TP: ${take_profit:.2f}")
            
            # Check for exit signal (sell) - strategy exit
            elif position == 1 and signal == -1:
                exit_price = current_price
                pnl = (exit_price - entry_price) * position_size
                pnl_pct = (exit_price - entry_price) / entry_price * 100
                
                capital = capital + pnl - (position_size * exit_price * self.fee_rate)
                position = 0
                position_size = 0
                
                self.trades.append({
                    'type': 'exit',
                    'timestamp': timestamp,
                    'price': exit_price,
                    'side': 'long',
                    'pnl': pnl,
                    'pnl_pct': pnl_pct,
                    'exit_reason': 'signal',
                    'equity_after': capital
                })
                
                emoji = "✅" if pnl > 0 else "❌"
                if verbose:
                    print(f"📉 SELL at ${exit_price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%) {emoji}")
        
        # Close any open position at the end
        if position == 1:
            final_price = df['close'].iloc[-1]
            pnl = (final_price - entry_price) * position_size
            pnl_pct = (final_price - entry_price) / entry_price * 100
            capital = capital + pnl - (position_size * final_price * self.fee_rate)
            
            self.trades.append({
                'type': 'exit',
                'timestamp': df.index[-1],
                'price': final_price,
                'side': 'long',
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'exit_reason': 'end_of_test',
                'equity_after': capital
            })
        
        # Calculate metrics
        results = self._calculate_metrics(capital, verbose)
        
        return results
    
    def _calculate_metrics(self, final_capital, verbose=True):
        """Calculate performance metrics"""
        equity_df = pd.DataFrame(self.equity_curve)
        
        # Basic metrics
        total_return = (final_capital - self.initial_capital) / self.initial_capital * 100
        
        # Calculate drawdown
        equity_df['peak'] = equity_df['equity'].cummax()
        equity_df['drawdown'] = (equity_df['equity'] - equity_df['peak']) / equity_df['peak'] * 100
        max_drawdown = equity_df['drawdown'].min()
        
        # Trade metrics
        completed_trades = [t for t in self.trades if t['type'] == 'exit']
        
        if len(completed_trades) > 0:
            winning_trades = [t for t in completed_trades if t['pnl'] > 0]
            losing_trades = [t for t in completed_trades if t['pnl'] <= 0]
            
            win_rate = len(winning_trades) / len(completed_trades) * 100
            avg_win = np.mean([t['pnl'] for t in winning_trades]) if winning_trades else 0
            avg_loss = np.mean([t['pnl'] for t in losing_trades]) if losing_trades else 0
            
            total_pnl = sum([t['pnl'] for t in completed_trades])
            profit_factor = abs(sum([t['pnl'] for t in winning_trades])) / abs(sum([t['pnl'] for t in losing_trades])) if losing_trades else float('inf')
            
            # Exit reason breakdown
            sl_exits = len([t for t in completed_trades if t.get('exit_reason') == 'stop_loss'])
            tp_exits = len([t for t in completed_trades if t.get('exit_reason') == 'take_profit'])
            signal_exits = len([t for t in completed_trades if t.get('exit_reason') == 'signal'])
        else:
            win_rate = 0
            avg_win = 0
            avg_loss = 0
            total_pnl = 0
            profit_factor = 0
            sl_exits = tp_exits = signal_exits = 0
        
        results = {
            'initial_capital': self.initial_capital,
            'final_capital': final_capital,
            'total_return_pct': total_return,
            'total_pnl': total_pnl,
            'max_drawdown_pct': max_drawdown,
            'total_trades': len(completed_trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'stop_loss_exits': sl_exits,
            'take_profit_exits': tp_exits,
            'signal_exits': signal_exits,
            'equity_curve': equity_df,
            'trades': self.trades
        }
        
        if verbose:
            self._print_results(results)
        
        return results
    
    def _print_results(self, results):
        """Print formatted results"""
        print("\n" + "="*60)
        print("📊 BACKTEST RESULTS V2 (with Risk Management)")
        print("="*60)
        print(f"Initial Capital: ${results['initial_capital']:,.2f}")
        print(f"Final Capital: ${results['final_capital']:,.2f}")
        print(f"Total Return: {results['total_return_pct']:+.2f}%")
        print(f"Total P&L: ${results['total_pnl']:,.2f}")
        print("-"*60)
        print(f"Total Trades: {results['total_trades']}")
        print(f"Win Rate: {results['win_rate']:.1f}%")
        print(f"Profit Factor: {results['profit_factor']:.2f}")
        print(f"Max Drawdown: {results['max_drawdown_pct']:.2f}%")
        print("-"*60)
        print("Exit Breakdown:")
        print(f"  🛑 Stop Loss: {results['stop_loss_exits']}")
        print(f"  🎯 Take Profit: {results['take_profit_exits']}")
        print(f"  📉 Signal: {results['signal_exits']}")
        print("="*60)

if __name__ == "__main__":
    # Test backtest V2
    import sys
    sys.path.append('.')
    from data_fetcher import DataFetcher
    from strategies_v2 import EMAcrossoverV2, RSIStrategyV2, MACDStrategy
    
    print("Fetching BTC data for backtest V2...")
    fetcher = DataFetcher('bybit')
    df = fetcher.fetch_ohlcv('BTC/USDT', '4h', 500)
    
    if df is not None:
        print(f"\nRunning backtests on {len(df)} candles (4h timeframe)\n")
        
        # Test EMA Crossover V2
        print("\n🔵 EMA CROSSOVER V2 (with Trend Filter & Risk Management)")
        backtest_ema = BacktesterV2(initial_capital=10000, risk_per_trade=0.02)
        ema = EMAcrossoverV2(20, 50)
        results_ema = backtest_ema.run(df, ema)
        
        # Test RSI V2
        print("\n🟢 RSI V2 (with Trend Filter)")
        backtest_rsi = BacktesterV2(initial_capital=10000, risk_per_trade=0.02)
        rsi = RSIStrategyV2(14, 30, 70)
        results_rsi = backtest_rsi.run(df, rsi)
        
        # Test MACD
        print("\n🟡 MACD Strategy")
        backtest_macd = BacktesterV2(initial_capital=10000, risk_per_trade=0.02)
        macd = MACDStrategy(12, 26, 9)
        results_macd = backtest_macd.run(df, macd)
        
        # Summary comparison
        print("\n" + "="*70)
        print("📈 STRATEGY COMPARISON V2")
        print("="*70)
        print(f"{'Strategy':<20} {'Return':>10} {'Trades':>8} {'Win Rate':>10} {'Max DD':>10}")
        print("-"*70)
        print(f"{'EMA V2':<20} {results_ema['total_return_pct']:>+9.2f}% {results_ema['total_trades']:>8} {results_ema['win_rate']:>9.1f}% {results_ema['max_drawdown_pct']:>9.2f}%")
        print(f"{'RSI V2':<20} {results_rsi['total_return_pct']:>+9.2f}% {results_rsi['total_trades']:>8} {results_rsi['win_rate']:>9.1f}% {results_rsi['max_drawdown_pct']:>9.2f}%")
        print(f"{'MACD':<20} {results_macd['total_return_pct']:>+9.2f}% {results_macd['total_trades']:>8} {results_macd['win_rate']:>9.1f}% {results_macd['max_drawdown_pct']:>9.2f}%")
        print("="*70)
