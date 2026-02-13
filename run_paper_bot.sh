#!/bin/bash
# Paper Trading Bot Runner

echo "🚀 Starting Paper Trading Bot - MACD Strategy"
echo "================================================"
echo "Symbol: BTC/USDT"
echo "Timeframe: 1h"
echo "Strategy: MACD (12, 26, 9)"
echo "Risk per trade: 2%"
echo "Stop Loss: 2% | Take Profit: 4%"
echo "================================================"
echo ""

# Run the bot
cd "$(dirname "$0")"
python3 paper_bot.py --symbol BTC/USDT --timeframe 1h --capital 10000 --interval 60
