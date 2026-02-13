import ccxt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

class DataFetcher:
    """Fetch historical crypto data from exchanges"""
    
    def __init__(self, exchange_name='bybit'):
        self.exchange = getattr(ccxt, exchange_name)({
            'enableRateLimit': True,
        })
    
    def fetch_ohlcv(self, symbol, timeframe='1h', limit=500):
        """
        Fetch OHLCV data (Open, High, Low, Close, Volume)
        
        symbol: e.g., 'BTC/USDT'
        timeframe: '1h', '4h', '1d'
        limit: number of candles (max 1000 for most exchanges)
        """
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None
    
    def save_data(self, df, filename):
        """Save data to CSV"""
        filepath = os.path.join('data', filename)
        df.to_csv(filepath)
        print(f"Data saved to {filepath}")
    
    def load_data(self, filename):
        """Load data from CSV"""
        filepath = os.path.join('data', filename)
        if os.path.exists(filepath):
            df = pd.read_csv(filepath, index_col='timestamp', parse_dates=True)
            return df
        return None

if __name__ == "__main__":
    # Test fetching BTC data
    fetcher = DataFetcher('bybit')
    
    print("Fetching BTC/USDT data (1h timeframe, last 500 hours)...")
    df_btc = fetcher.fetch_ohlcv('BTC/USDT', '1h', 500)
    
    if df_btc is not None:
        print(f"✅ Fetched {len(df_btc)} candles")
        print(f"Date range: {df_btc.index[0]} to {df_btc.index[-1]}")
        print(f"Price range: ${df_btc['close'].min():.2f} - ${df_btc['close'].max():.2f}")
        fetcher.save_data(df_btc, 'BTC_USDT_1h.csv')
    
    print("\nFetching ETH/USDT data...")
    df_eth = fetcher.fetch_ohlcv('ETH/USDT', '1h', 500)
    
    if df_eth is not None:
        print(f"✅ Fetched {len(df_eth)} candles")
        print(f"Date range: {df_eth.index[0]} to {df_eth.index[-1]}")
        print(f"Price range: ${df_eth['close'].min():.2f} - ${df_eth['close'].max():.2f}")
        fetcher.save_data(df_eth, 'ETH_USDT_1h.csv')
