import pandas as pd
import numpy as np
from datetime import datetime

class Backtester:
    """
    Paper trading backtest engine
    Simulates trades based on strategy signals
    """
    
    def __init__(self, initial_capital=10000, fee_rate=0.001):
        """
        initial_capital: Starting capital in USD
        fee_rate: Trading fee (0.001 = 0.1% for Bybit)
        """
        self.initial_capital = initial_capital
        self.fee_rate = fee_rate
        self.trades = []
        self.equity_curve = []
    
    def run(self, df, strategy, verbose=True):
        """
        Run backtest on historical data
        
        df: DataFrame with OHLCV data
        strategy: Strategy object with generate_signals method
        """
        # Generate signals
        df = strategy.generate_signals(df)
        
        # Initialize tracking variables
        capital = self.initial_capital
        position = 0  # 0 = no position, 1 = long
        position_size = 0
        entry_price = 0
        
        self.trades = []
        self.equity_curve = []
        
        for i, (timestamp, row) in enumerate(df.iterrows()):
            current_price = row['close']
            signal = row['signal']
            
            # Calculate current equity
            if position == 0:
                equity = capital
            else:
                # Calculate unrealized P&L
                unrealized_pnl = (current_price - entry_price) * position_size
                equity = capital + unrealized_pnl
            
            self.equity_curve.append({
                'timestamp': timestamp,
                'equity': equity,
                'price': current_price,
                'position': position
            })
            
            # Check for entry signal (buy)
            if position == 0 and signal == 1:
                # Enter long position
                entry_price = current_price
                position_size = capital / entry_price * (1 - self.fee_rate)
                position = 1
                
                self.trades.append({
                    'type': 'entry',
                    'timestamp': timestamp,
                    'price': entry_price,
                    'side': 'long',
                    'size': position_size,
                    'equity_before': capital
                })
                
                if verbose:
                    print(f"📈 BUY at ${entry_price:.2f} | Time: {timestamp}")
            
            # Check for exit signal (sell)
            elif position == 1 and signal == -1:
                # Exit long position
                exit_price = current_price
                pnl = (exit_price - entry_price) * position_size
                pnl_pct = (exit_price - entry_price) / entry_price * 100
                
                # Apply exit fee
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
                    'equity_after': capital
                })
                
                emoji = "✅" if pnl > 0 else "❌"
                if verbose:
                    print(f"📉 SELL at ${exit_price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:+.2f}%) {emoji}")
        
        # Close any open position at the end
        if position == 1:
            final_price = df['close'].iloc[-1]
            pnl = (final_price - entry_price) * position_size
            capital = capital + pnl
            
            self.trades.append({
                'type': 'exit',
                'timestamp': df.index[-1],
                'price': final_price,
                'side': 'long',
                'pnl': pnl,
                'pnl_pct': (final_price - entry_price) / entry_price * 100,
                'equity_after': capital,
                'note': 'Position closed at end of backtest'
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
        else:
            win_rate = 0
            avg_win = 0
            avg_loss = 0
            total_pnl = 0
            profit_factor = 0
        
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
            'equity_curve': equity_df,
            'trades': self.trades
        }
        
        if verbose:
            self._print_results(results)
        
        return results
    
    def _print_results(self, results):
        """Print formatted results"""
        print("\n" + "="*50)
        print("📊 BACKTEST RESULTS")
        print("="*50)
        print(f"Initial Capital: ${results['initial_capital']:,.2f}")
        print(f"Final Capital: ${results['final_capital']:,.2f}")
        print(f"Total Return: {results['total_return_pct']:+.2f}%")
        print(f"Total P&L: ${results['total_pnl']:,.2f}")
        print("-"*50)
        print(f"Total Trades: {results['total_trades']}")
        print(f"Win Rate: {results['win_rate']:.1f}%")
        print(f"Profit Factor: {results['profit_factor']:.2f}")
        print(f"Max Drawdown: {results['max_drawdown_pct']:.2f}%")
        print("="*50)

if __name__ == "__main__":
    # Test backtest
    import sys
    sys.path.append('.')
    from data_fetcher import DataFetcher
    from strategies import EMAcrossover, RSIStrategy, BreakoutStrategy
    
    print("Fetching BTC data for backtest...")
    fetcher = DataFetcher('bybit')
    df = fetcher.fetch_ohlcv('BTC/USDT', '4h', 500)  # 4h candles for longer term
    
    if df is not None:
        print(f"\nRunning backtests on {len(df)} candles (4h timeframe)\n")
        
        # Test EMA Crossover
        print("\n🔵 EMA CROSSOVER STRATEGY (20/50)")
        backtest_ema = Backtester(initial_capital=10000)
        ema = EMAcrossover(20, 50)
        results_ema = backtest_ema.run(df, ema)
        
        # Test RSI
        print("\n🟢 RSI STRATEGY (14, 30/70)")
        backtest_rsi = Backtester(initial_capital=10000)
        rsi = RSIStrategy(14, 30, 70)
        results_rsi = backtest_rsi.run(df, rsi)
        
        # Test Breakout
        print("\n🟡 BREAKOUT STRATEGY (20)")
        backtest_breakout = Backtester(initial_capital=10000)
        breakout = BreakoutStrategy(20)
        results_breakout = backtest_breakout.run(df, breakout)
        
        # Summary comparison
        print("\n" + "="*70)
        print("📈 STRATEGY COMPARISON")
        print("="*70)
        print(f"{'Strategy':<20} {'Return':>10} {'Trades':>8} {'Win Rate':>10} {'Max DD':>10}")
        print("-"*70)
        print(f"{'EMA Crossover':<20} {results_ema['total_return_pct']:>+9.2f}% {results_ema['total_trades']:>8} {results_ema['win_rate']:>9.1f}% {results_ema['max_drawdown_pct']:>9.2f}%")
        print(f"{'RSI':<20} {results_rsi['total_return_pct']:>+9.2f}% {results_rsi['total_trades']:>8} {results_rsi['win_rate']:>9.1f}% {results_rsi['max_drawdown_pct']:>9.2f}%")
        print(f"{'Breakout':<20} {results_breakout['total_return_pct']:>+9.2f}% {results_breakout['total_trades']:>8} {results_breakout['win_rate']:>9.1f}% {results_breakout['max_drawdown_pct']:>9.2f}%")
        print("="*70)
