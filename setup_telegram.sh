#!/bin/bash
# Setup Telegram notifications for Paper Trading Bot

echo "🔧 Telegram Notifications Setup"
echo "================================"
echo ""
echo "You'll receive alerts when the bot makes trades!"
echo ""

# Run setup
python3 telegram_monitor.py --setup

echo ""
echo "🚀 Starting monitor..."
echo "The monitor will watch for trades and send Telegram alerts."
echo ""

# Start monitor in background
nohup python3 telegram_monitor.py > telegram_monitor.log 2>&1 &

echo "✅ Monitor started in background!"
echo ""
echo "Check logs: tail -f telegram_monitor.log"
echo "Stop monitor: pkill -f telegram_monitor.py"
