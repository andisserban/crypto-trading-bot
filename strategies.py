import pandas as pd
import numpy as np

class Strategy:
    """Base class for trading strategies"""
    
    def __init__(self, name):
        self.name = name
        self.signals = []
    
    def generate_signals(self, df):
        """
        Generate buy/sell signals
        Returns: DataFrame with 'signal' column (1=buy, -1=sell, 0=hold)
        """
        raise NotImplementedError("Subclasses must implement generate_signals()")
    
    def get_indicators(self, df):
        """Get strategy indicators for visualization"""
        return df

class EMAcrossover(Strategy):
    """EMA Crossover Strategy - Buy when short EMA crosses above long EMA"""
    
    def __init__(self, short_period=20, long_period=50):
        super().__init__(f"EMA_Crossover_{short_period}_{long_period}")
        self.short_period = short_period
        self.long_period = long_period
    
    def generate_signals(self, df):
        df = df.copy()
        
        # Calculate EMAs
        df['ema_short'] = df['close'].ewm(span=self.short_period, adjust=False).mean()
        df['ema_long'] = df['close'].ewm(span=self.long_period, adjust=False).mean()
        
        # Generate signals
        df['signal'] = 0
        df.loc[df['ema_short'] > df['ema_long'], 'signal'] = 1  # Buy
        df.loc[df['ema_short'] < df['ema_long'], 'signal'] = -1  # Sell
        
        # Detect crossovers (signal changes)
        df['position'] = df['signal'].diff()
        
        return df
    
    def get_indicators(self, df):
        """Return EMA lines for plotting"""
        df = self.generate_signals(df)
        return df[['close', 'ema_short', 'ema_long', 'signal']]

class RSIStrategy(Strategy):
    """RSI Mean Reversion Strategy"""
    
    def __init__(self, period=14, oversold=30, overbought=70):
        super().__init__(f"RSI_{period}_OS{oversold}_OB{overbought}")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
    
    def calculate_rsi(self, prices, period):
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def generate_signals(self, df):
        df = df.copy()
        
        # Calculate RSI
        df['rsi'] = self.calculate_rsi(df['close'], self.period)
        
        # Generate signals
        df['signal'] = 0
        df.loc[df['rsi'] < self.oversold, 'signal'] = 1   # Buy when oversold
        df.loc[df['rsi'] > self.overbought, 'signal'] = -1  # Sell when overbought
        
        df['position'] = df['signal'].diff()
        
        return df
    
    def get_indicators(self, df):
        df = self.generate_signals(df)
        return df[['close', 'rsi', 'signal']]

class BreakoutStrategy(Strategy):
    """Breakout Strategy - Buy when price breaks above resistance"""
    
    def __init__(self, lookback_period=20):
        super().__init__(f"Breakout_{lookback_period}")
        self.lookback_period = lookback_period
    
    def generate_signals(self, df):
        df = df.copy()
        
        # Calculate rolling high/low (support/resistance)
        df['resistance'] = df['high'].rolling(window=self.lookback_period).max()
        df['support'] = df['low'].rolling(window=self.lookback_period).min()
        
        # Generate signals
        df['signal'] = 0
        
        # Buy when close breaks above resistance
        breakout_up = df['close'] > df['resistance'].shift(1)
        df.loc[breakout_up, 'signal'] = 1
        
        # Sell when close breaks below support
        breakout_down = df['close'] < df['support'].shift(1)
        df.loc[breakout_down, 'signal'] = -1
        
        df['position'] = df['signal'].diff()
        
        return df
    
    def get_indicators(self, df):
        df = self.generate_signals(df)
        return df[['close', 'resistance', 'support', 'signal']]

if __name__ == "__main__":
    # Test strategies
    from data_fetcher import DataFetcher
    
    fetcher = DataFetcher('bybit')
    df = fetcher.fetch_ohlcv('BTC/USDT', '1h', 200)
    
    if df is not None:
        print("\n=== Testing EMA Crossover ===")
        ema = EMArossover(20, 50)
        df_ema = ema.generate_signals(df)
        buy_signals = (df_ema['position'] == 2).sum()  # 0 to 1 = diff of 1, but we want 1 to -1 = -2
        sell_signals = (df_ema['position'] == -2).sum()
        print(f"EMA Strategy generated {buy_signals} buy signals and {sell_signals} sell signals")
        
        print("\n=== Testing RSI Strategy ===")
        rsi = RSIStrategy(14, 30, 70)
        df_rsi = rsi.generate_signals(df)
        print(f"RSI values range: {df_rsi['rsi'].min():.1f} - {df_rsi['rsi'].max():.1f}")
        
        print("\n=== Testing Breakout Strategy ===")
        breakout = BreakoutStrategy(20)
        df_breakout = breakout.generate_signals(df)
        buy_signals = (df_breakout['position'] == 1).sum()
        sell_signals = (df_breakout['position'] == -1).sum()
        print(f"Breakout Strategy generated {buy_signals} buy signals and {sell_signals} sell signals")
