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

class EMAcrossoverV2(Strategy):
    """
    EMA Crossover Strategy V2 with Risk Management
    - Trend filter: only trade when EMA50 > EMA200 (bull trend)
    - Stop loss: 2% from entry
    - Take profit: 4% from entry (1:2 risk/reward)
    - Position size: 2% risk per trade
    """
    
    def __init__(self, short_period=20, long_period=50, trend_period=200, 
                 stop_loss_pct=0.02, take_profit_pct=0.04):
        super().__init__(f"EMA_Crossover_V2_{short_period}_{long_period}")
        self.short_period = short_period
        self.long_period = long_period
        self.trend_period = trend_period
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
    
    def generate_signals(self, df):
        df = df.copy()
        
        # Calculate EMAs
        df['ema_short'] = df['close'].ewm(span=self.short_period, adjust=False).mean()
        df['ema_long'] = df['close'].ewm(span=self.long_period, adjust=False).mean()
        df['ema_trend'] = df['close'].ewm(span=self.trend_period, adjust=False).mean()
        
        # Trend filter: only trade in bull trend (price > ema_trend)
        df['trend_bull'] = df['close'] > df['ema_trend']
        
        # Generate raw signals
        df['signal_raw'] = 0
        df.loc[df['ema_short'] > df['ema_long'], 'signal_raw'] = 1  # Buy
        df.loc[df['ema_short'] < df['ema_long'], 'signal_raw'] = -1  # Sell
        
        # Apply trend filter: only buy in bull trend
        df['signal'] = 0
        df.loc[(df['signal_raw'] == 1) & (df['trend_bull']), 'signal'] = 1  # Buy only in bull
        df.loc[df['signal_raw'] == -1, 'signal'] = -1  # Sell always (risk management)
        
        # Detect crossovers
        df['position'] = df['signal'].diff()
        
        return df
    
    def get_indicators(self, df):
        """Return EMA lines for plotting"""
        df = self.generate_signals(df)
        return df[['close', 'ema_short', 'ema_long', 'ema_trend', 'trend_bull', 'signal']]

class RSIStrategyV2(Strategy):
    """
    RSI Strategy V2 with Risk Management
    - Only buy when oversold AND in bull trend
    - Stop loss: 2%
    - Take profit: 4%
    """
    
    def __init__(self, period=14, oversold=30, overbought=70, 
                 stop_loss_pct=0.02, take_profit_pct=0.04):
        super().__init__(f"RSI_V2_{period}_OS{oversold}_OB{overbought}")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
    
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
        
        # Trend filter (200 EMA)
        df['ema_trend'] = df['close'].ewm(span=200, adjust=False).mean()
        df['trend_bull'] = df['close'] > df['ema_trend']
        
        # Generate signals with trend filter
        df['signal'] = 0
        # Buy: oversold AND bull trend
        df.loc[(df['rsi'] < self.oversold) & (df['trend_bull']), 'signal'] = 1
        # Sell: overbought OR exit signal
        df.loc[df['rsi'] > self.overbought, 'signal'] = -1
        
        df['position'] = df['signal'].diff()
        
        return df
    
    def get_indicators(self, df):
        df = self.generate_signals(df)
        return df[['close', 'rsi', 'trend_bull', 'signal']]

class MACDStrategy(Strategy):
    """
    MACD Strategy with Risk Management
    - Trend following strategy
    - Stop loss: 2%
    - Take profit: 4%
    """
    
    def __init__(self, fast=12, slow=26, signal=9, 
                 stop_loss_pct=0.02, take_profit_pct=0.04):
        super().__init__(f"MACD_{fast}_{slow}_{signal}")
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
    
    def generate_signals(self, df):
        df = df.copy()
        
        # Calculate MACD
        ema_fast = df['close'].ewm(span=self.fast, adjust=False).mean()
        ema_slow = df['close'].ewm(span=self.slow, adjust=False).mean()
        df['macd'] = ema_fast - ema_slow
        df['macd_signal'] = df['macd'].ewm(span=self.signal, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        
        # Trend filter
        df['ema_trend'] = df['close'].ewm(span=200, adjust=False).mean()
        df['trend_bull'] = df['close'] > df['ema_trend']
        
        # Generate signals
        df['signal'] = 0
        # Buy: MACD crosses above signal AND bull trend
        macd_cross_up = (df['macd'] > df['macd_signal']) & (df['macd'].shift(1) <= df['macd_signal'].shift(1))
        df.loc[macd_cross_up & df['trend_bull'], 'signal'] = 1
        
        # Sell: MACD crosses below signal
        macd_cross_down = (df['macd'] < df['macd_signal']) & (df['macd'].shift(1) >= df['macd_signal'].shift(1))
        df.loc[macd_cross_down, 'signal'] = -1
        
        df['position'] = df['signal'].diff()
        
        return df
    
    def get_indicators(self, df):
        df = self.generate_signals(df)
        return df[['close', 'macd', 'macd_signal', 'trend_bull', 'signal']]
