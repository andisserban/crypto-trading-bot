#!/usr/bin/env python3
"""
Telegram notifier for Paper Trading Bot
Sends alerts when trades happen
"""

import requests
import json
import os

class TelegramNotifier:
    def __init__(self, token=None, chat_id=None):
        """
        Initialize Telegram notifier
        Get token from @BotFather on Telegram
        Get chat_id from @userinfobot
        """
        # Try to load from env or file
        self.token = token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = chat_id or os.getenv('TELEGRAM_CHAT_ID')
        
        # Or load from config file
        config_file = os.path.expanduser('~/.telegram_config.json')
        if os.path.exists(config_file) and not self.token:
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.token = config.get('token')
                self.chat_id = config.get('chat_id')
    
    def send_message(self, message):
        """Send message to Telegram"""
        if not self.token or not self.chat_id:
            print("⚠️  Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
            return False
        
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                return True
            else:
                print(f"❌ Telegram error: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Failed to send Telegram: {e}")
            return False
    
    def notify_trade_entry(self, symbol, price, size, stop_loss, take_profit, capital):
        """Notify when entering a trade"""
        message = f"""
🚀 <b>PAPER TRADE - ENTRY</b>

📊 Symbol: {symbol}
📈 Entry Price: ${price:,.2f}
📦 Size: {size:.4f}
🛑 Stop Loss: ${stop_loss:,.2f}
🎯 Take Profit: ${take_profit:,.2f}
💰 Capital: ${capital:,.2f}

⏰ {self._get_time()}
"""
        return self.send_message(message)
    
    def notify_trade_exit(self, symbol, entry_price, exit_price, pnl, pnl_pct, reason, capital):
        """Notify when exiting a trade"""
        emoji = "✅" if pnl > 0 else "❌"
        reason_emoji = {
            'stop_loss': '🛑',
            'take_profit': '🎯',
            'signal': '📉',
            'end_of_test': '🔚'
        }.get(reason, '📉')
        
        message = f"""
{emoji} <b>PAPER TRADE - EXIT</b>

📊 Symbol: {symbol}
📉 Entry: ${entry_price:,.2f}
📈 Exit: ${exit_price:,.2f}
{reason_emoji} Reason: {reason.replace('_', ' ').title()}

💵 P&L: ${pnl:,.2f} ({pnl_pct:+.2f}%)
💰 Capital: ${capital:,.2f}

⏰ {self._get_time()}
"""
        return self.send_message(message)
    
    def notify_daily_summary(self, capital, initial_capital, total_trades, win_rate):
        """Send daily summary"""
        return_pct = (capital - initial_capital) / initial_capital * 100
        emoji = "📈" if return_pct >= 0 else "📉"
        
        message = f"""
{emoji} <b>DAILY PAPER TRADING SUMMARY</b>

💰 Current Capital: ${capital:,.2f}
📊 Initial Capital: ${initial_capital:,.2f}
📈 Total Return: {return_pct:+.2f}%

🎯 Total Trades: {total_trades}
🏆 Win Rate: {win_rate:.1f}%

⏰ {self._get_time()}
"""
        return self.send_message(message)
    
    def _get_time(self):
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def setup_config():
    """Interactive setup for Telegram config"""
    print("🔧 Telegram Notifier Setup")
    print("="*50)
    print("\n1. Go to Telegram and message @BotFather")
    print("2. Create a new bot: /newbot")
    print("3. Copy the token (looks like: 123456789:ABCdefGHIjklMNOpqrSTUvwxyz)")
    print("\n4. Message @userinfobot to get your Chat ID")
    print("5. Copy the ID (looks like: 123456789)")
    print()
    
    token = input("Enter Bot Token: ").strip()
    chat_id = input("Enter Chat ID: ").strip()
    
    config = {
        'token': token,
        'chat_id': chat_id
    }
    
    config_file = os.path.expanduser('~/.telegram_config.json')
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"\n✅ Config saved to {config_file}")
    
    # Test
    notifier = TelegramNotifier(token, chat_id)
    notifier.send_message("🤖 Paper Trading Bot connected!\n\nYou'll receive alerts for every trade.")
    print("📨 Test message sent!")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        setup_config()
    else:
        # Test
        notifier = TelegramNotifier()
        notifier.notify_trade_entry("BTC/USDT", 97500, 0.1025, 95550, 101400, 10000)
