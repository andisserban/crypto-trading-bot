# 🤖 Crypto Trading Bot - MACD Strategy

Paper trading bot with risk management for BTC/USDT on Bybit.

## 🎯 Strategy: MACD + Risk Management

- **Entry**: MACD crosses above signal line in bull trend
- **Stop Loss**: 2% from entry price
- **Take Profit**: 4% from entry price (1:2 risk/reward)
- **Position Sizing**: 2% risk per trade
- **Trend Filter**: Only trade when price > EMA 200

## 📊 Backtest Results (last 60 days)

| Strategy | Return | Win Rate | Max Drawdown |
|----------|--------|----------|--------------|
| **MACD** | **+5.57%** 🎉 | **55.6%** | -8.37% |
| EMA V2 | -12.88% | 21.1% | -19.57% |
| RSI V2 | -2.59% | 37.5% | -4.31% |

**Winner: MACD Strategy** - Only profitable strategy in testing period.

## 🚀 How to Run Paper Trading

### Option 1: Run continuously (recommended)

```bash
./run_paper_bot.sh
```

Or manually:
```bash
python3 paper_bot.py --symbol BTC/USDT --timeframe 1h --capital 10000
```

This will:
- Check for signals every 60 minutes
- Simulate trades with $10,000 virtual capital
- Save state to `paper_trading_state_BTC_USDT.json`
- Print stats after each cycle

### Option 2: Run in background

```bash
nohup python3 paper_bot.py --symbol BTC/USDT --timeframe 1h > paper_trading.log 2>&1 &
```

Check logs:
```bash
tail -f paper_trading.log
```

### Option 3: Check stats only

```bash
python3 paper_bot.py --stats
```

## 📅 Paper Trading Plan (2 weeks)

**Start Date**: Today
**End Date**: 2 weeks from now
**Check Frequency**: Every 1 hour (can run 24/7 or just when laptop is on)

### Daily Routine:

1. **Morning**: Check overnight trades via Telegram or log file
2. **During day**: Bot runs automatically
3. **Evening**: Review daily P&L and equity curve

### Expected Results:

Based on backtest:
- **Expected trades**: ~10-15 in 2 weeks
- **Expected win rate**: 50-60%
- **Target**: +5-10% return (or stay flat if market is bad)

## 📈 Understanding the Output

Example output:
```
🔄 Paper Trading Cycle - 2026-02-12 10:30:00
==================================================
📊 BTC/USDT Price: $97,500.00
💰 Paper Capital: $10,556.81
📈 Position: NONE
⏳ No action needed
```

When a trade happens:
```
📈 OPEN LONG at $97,500.00 | Size: 0.1025 | SL: $95,550.00 | TP: $101,400.00
🎯 TAKE PROFIT at $101,400.00 | P&L: +$380.00 (+4.00%)
```

## 💾 Files

- `paper_trading_state_BTC_USDT.json` - Current state (position, capital, trades)
- `paper_trading.log` - Log of all activity (if running in background)
- `backtest_v2.py` - Backtesting script
- `paper_bot.py` - Live paper trading bot

## ⚠️ Important Notes

1. **This is paper trading** - No real money at risk
2. **Past performance** doesn't guarantee future results
3. **Markets change** - Strategy may stop working
4. **2 weeks is short** - Need longer testing for confidence

## 🎯 Next Steps (after 2 weeks)

If paper trading is profitable:
1. Run for 2 more weeks (total 1 month)
2. If still profitable → $10 real money on Bybit
3. If $10 grows to $15-20 → Increase to $50
4. Scale gradually only if consistently profitable

## 🛠️ Customization

Change parameters in `paper_bot.py`:
- Symbol: `symbol='ETH/USDT'` for Ethereum
- Timeframe: `timeframe='4h'` for 4-hour candles
- Capital: `initial_capital=50000` for $50k virtual
- Risk: `risk_per_trade=0.01` for 1% risk instead of 2%

## 📞 Support

Bot not working? Check:
1. Internet connection
2. `pip install ccxt pandas numpy` installed
3. Bybit API accessible (no VPN blocking)

## 📊 Backtest Your Own Strategies

```bash
python3 backtest_v2.py
```

Test different strategies before going live.

---

**Remember**: Trading is risky. Never risk money you can't afford to lose. This bot is for educational purposes.
