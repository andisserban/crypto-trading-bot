#!/usr/bin/env python3
"""
Paper Trading Bot with Telegram Notifications
Monitors trades and sends alerts
"""

import json
import os
import time
from datetime import datetime
from telegram_notifier import TelegramNotifier

class PaperBotMonitor:
    """Monitor paper trading bot and send Telegram alerts"""
    
    def __init__(self, state_file='paper_trading_state_BTC_USDT.json'):
        self.state_file = state_file
        self.notifier = TelegramNotifier()
        self.last_trade_count = 0
        self.notified_trades = set()
        
        # Load initial state
        self.load_state()
    
    def load_state(self):
        """Load current state"""
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r') as f:
                state = json.load(f)
                trades = state.get('trades', [])
                self.last_trade_count = len(trades)
                # Mark existing trades as notified
                for trade in trades:
                    trade_id = f"{trade.get('timestamp')}_{trade.get('type')}"
                    self.notified_trades.add(trade_id)
    
    def check_new_trades(self):
        """Check for new trades and notify"""
        if not os.path.exists(self.state_file):
            return
        
        with open(self.state_file, 'r') as f:
            state = json.load(f)
        
        trades = state.get('trades', [])
        capital = state.get('capital', 10000)
        
        for trade in trades:
            trade_id = f"{trade.get('timestamp')}_{trade.get('type')}"
            
            if trade_id not in self.notified_trades:
                self.notified_trades.add(trade_id)
                
                if trade['type'] == 'entry':
                    self.notifier.notify_trade_entry(
                        symbol='BTC/USDT',
                        price=trade.get('price', 0),
                        size=trade.get('size', 0),
                        stop_loss=trade.get('stop_loss', 0),
                        take_profit=trade.get('take_profit', 0),
                        capital=capital
                    )
                    print(f"📨 Telegram: Entry notification sent")
                
                elif trade['type'] == 'exit':
                    # Find entry trade for this exit
                    entry_price = 0
                    for t in trades:
                        if t['type'] == 'entry':
                            entry_price = t.get('price', 0)
                    
                    self.notifier.notify_trade_exit(
                        symbol='BTC/USDT',
                        entry_price=entry_price,
                        exit_price=trade.get('price', 0),
                        pnl=trade.get('pnl', 0),
                        pnl_pct=trade.get('pnl_pct', 0),
                        reason=trade.get('reason', 'unknown'),
                        capital=capital
                    )
                    print(f"📨 Telegram: Exit notification sent")
    
    def run(self, check_interval=30):
        """Run monitor loop"""
        print("📡 Paper Trading Monitor started")
        print("Watching for new trades...")
        print("Press Ctrl+C to stop\n")
        
        # Send startup notification
        self.notifier.send_message("🤖 Paper Trading Bot Monitor started!\n\nYou'll receive alerts for every trade.")
        
        try:
            while True:
                self.check_new_trades()
                time.sleep(check_interval)
        except KeyboardInterrupt:
            print("\n🛑 Monitor stopped")

def setup_telegram():
    """Setup Telegram configuration"""
    print("🔧 Telegram Setup for Paper Trading Bot")
    print("="*50)
    
    print("\n📱 Steps:")
    print("1. Open Telegram")
    print("2. Message @BotFather")
    print("3. Type: /newbot")
    print("4. Follow instructions and copy the TOKEN")
    print("5. Message @userinfobot to get your Chat ID")
    print()
    
    token = input("Bot Token: ").strip()
    chat_id = input("Chat ID: ").strip()
    
    # Save config
    config_file = os.path.expanduser('~/.telegram_config.json')
    with open(config_file, 'w') as f:
        json.dump({'token': token, 'chat_id': chat_id}, f, indent=2)
    
    print(f"\n✅ Config saved!")
    
    # Test
    notifier = TelegramNotifier(token, chat_id)
    notifier.send_message("🤖 Paper Trading Bot connected!\nMonitoring BTC/USDT trades...")
    print("📨 Test message sent! Check your Telegram.")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        setup_telegram()
    else:
        monitor = PaperBotMonitor()
        monitor.run()
