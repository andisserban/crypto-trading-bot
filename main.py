#!/usr/bin/env python3
"""
Crypto Trading Bot - Main Runner
Run backtests and paper trading
"""

import os
import sys
import json
from datetime import datetime

from data_fetcher import DataFetcher
from strategies import EMAcrossover, RSIStrategy, BreakoutStrategy
from backtest import Backtester

def run_backtest_analysis(symbol='BTC/USDT', timeframe='4h', days_back=30):
    """
    Run complete backtest analysis on a symbol
    """
    print(f"\n{'='*70}")
    print(f"🚀 CRYPTO TRADING BOT - BACKTEST ANALYSIS")
    print(f"Symbol: {symbol} | Timeframe: {timeframe}")
    print(f"{'='*70}\n")
    
    # Calculate limit based on timeframe
    candles_per_day = 24 if timeframe == '1h' else (6 if timeframe == '4h' else 1)
    limit = days_back * candles_per_day
    
    # Fetch data
    print(f"📥 Fetching {days_back} days of historical data...")
    fetcher = DataFetcher('bybit')
    df = fetcher.fetch_ohlcv(symbol, timeframe, limit)
    
    if df is None or len(df) < 50:
        print("❌ Failed to fetch sufficient data")
        return None
    
    print(f"✅ Loaded {len(df)} candles")
    print(f"Date range: {df.index[0]} to {df.index[-1]}")
    print(f"Price: ${df['close'].iloc[0]:.2f} → ${df['close'].iloc[-1]:.2f}")
    print()
    
    # Test strategies
    strategies = {
        'EMA Crossover (20/50)': EMArossover(20, 50),
        'RSI (14, 30/70)': RSIStrategy(14, 30, 70),
        'Breakout (20)': BreakoutStrategy(20),
    }
    
    results = {}
    
    for name, strategy in strategies.items():
        print(f"\n{'='*70}")
        print(f"🔍 Testing: {name}")
        print(f"{'='*70}")
        
        backtest = Backtester(initial_capital=10000, fee_rate=0.001)
        result = backtest.run(df, strategy, verbose=True)
        results[name] = result
    
    # Print comparison
    print(f"\n{'='*70}")
    print("📊 FINAL COMPARISON")
    print(f"{'='*70}")
    print(f"{'Strategy':<25} {'Return':>12} {'Trades':>10} {'Win Rate':>12} {'Max DD':>12}")
    print(f"{'-'*70}")
    
    best_strategy = None
    best_return = -999
    
    for name, result in results.items():
        print(f"{name:<25} {result['total_return_pct']:>+11.2f}% {result['total_trades']:>10} "
              f"{result['win_rate']:>11.1f}% {result['max_drawdown_pct']:>11.2f}%")
        
        if result['total_return_pct'] > best_return:
            best_return = result['total_return_pct']
            best_strategy = name
    
    print(f"{'='*70}")
    print(f"🏆 Best Strategy: {best_strategy} (+{best_return:.2f}%)")
    print(f"{'='*70}\n")
    
    # Save results
    os.makedirs('results', exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"results/backtest_{symbol.replace('/', '_')}_{timeframe}_{timestamp}.json"
    
    # Convert to JSON-serializable format
    output = {
        'symbol': symbol,
        'timeframe': timeframe,
        'timestamp': timestamp,
        'strategies': {}
    }
    
    for name, result in results.items():
        output['strategies'][name] = {
            'total_return_pct': result['total_return_pct'],
            'final_capital': result['final_capital'],
            'total_trades': result['total_trades'],
            'win_rate': result['win_rate'],
            'profit_factor': result['profit_factor'],
            'max_drawdown_pct': result['max_drawdown_pct'],
        }
    
    with open(filename, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"💾 Results saved to: {filename}")
    
    return results

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Crypto Trading Bot')
    parser.add_argument('--symbol', default='BTC/USDT', help='Trading pair (e.g., BTC/USDT)')
    parser.add_argument('--timeframe', default='4h', help='Candle timeframe (1h, 4h, 1d)')
    parser.add_argument('--days', type=int, default=60, help='Days of historical data')
    parser.add_argument('--paper', action='store_true', help='Run paper trading mode')
    
    args = parser.parse_args()
    
    if args.paper:
        print("📝 Paper trading mode coming soon...")
        print("For now, run backtests to test strategies")
    else:
        run_backtest_analysis(args.symbol, args.timeframe, args.days)

if __name__ == "__main__":
    main()
