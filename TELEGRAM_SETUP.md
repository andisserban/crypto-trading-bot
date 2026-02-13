# 📱 Telegram Notifications for Paper Trading Bot

Receive instant alerts on your phone when the bot makes trades!

## 🚀 Quick Setup (2 minute)

### Step 1: Get Telegram Bot Token

1. **Open Telegram** on your phone
2. **Search for:** `@BotFather` (official Telegram bot)
3. **Start chat** and type: `/newbot`
4. **Follow instructions:**
   - Give it a name (e.g., "My Trading Bot")
   - Give it a username (e.g., `andrei_trading_bot` - must end in 'bot')
5. **Copy the TOKEN** (looks like: `123456789:ABCdefGHIjklMNOpqrSTUvwxyz`)

### Step 2: Get Your Chat ID

1. **Search for:** `@userinfobot` on Telegram
2. **Start chat**
3. **Copy your ID** (looks like: `123456789`)

### Step 3: Configure

Run this command:
```bash
cd /home/nova/.openclaw/workspace/crypto-trading-bot
python3 telegram_monitor.py --setup
```

Enter the **Token** and **Chat ID** when asked.

### Step 4: Start Monitor

```bash
./setup_telegram.sh
```

Or manually:
```bash
nohup python3 telegram_monitor.py > telegram_monitor.log 2>&1 &
```

---

## 📨 What You'll Receive

### Trade Entry Alert:
```
🚀 PAPER TRADE - ENTRY

📊 Symbol: BTC/USDT
📈 Entry Price: $97,500.00
📦 Size: 0.1025
🛑 Stop Loss: $95,550.00
🎯 Take Profit: $101,400.00
💰 Capital: $10,000.00

⏰ 2026-02-12 17:30:00
```

### Trade Exit Alert:
```
✅ PAPER TRADE - EXIT

📊 Symbol: BTC/USDT
📉 Entry: $97,500.00
📈 Exit: $101,400.00
🎯 Reason: Take Profit

💵 P&L: $380.00 (+4.00%)
💰 Capital: $10,380.00

⏰ 2026-02-12 18:45:00
```

---

## 🛠️ Manual Commands

**Check if monitor is running:**
```bash
ps aux | grep telegram_monitor
```

**View monitor logs:**
```bash
tail -f telegram_monitor.log
```

**Stop monitor:**
```bash
pkill -f telegram_monitor.py
```

**Restart everything:**
```bash
pkill -f telegram_monitor.py
pkill -f paper_bot.py
nohup python3 paper_bot.py > paper_trading.log 2>&1 &
nohup python3 telegram_monitor.py > telegram_monitor.log 2>&1 &
```

---

## ⚠️ Troubleshooting

**"Telegram not configured":**
- Run `python3 telegram_monitor.py --setup` again
- Check `~/.telegram_config.json` exists

**Not receiving messages:**
- Make sure you started the bot with `@BotFather` (/start)
- Check you entered correct Chat ID
- Try sending a test: `python3 telegram_notifier.py`

**Monitor not starting:**
- Check Python is installed: `python3 --version`
- Install requests: `pip3 install requests`

---

## 📝 Notes

- The monitor checks for new trades every 30 seconds
- You'll get alerts even if the bot restarts
- Works from anywhere in the world
- Free to use (no Telegram API costs)

---

**Ready to receive alerts? Run the setup now!** 🚀
