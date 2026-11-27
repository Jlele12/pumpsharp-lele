# pumpsharp-lele

[![make.fun · u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532](https://make.fun/badge/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532.svg)](https://make.fun/bounty/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532)
[![rank](https://make.fun/badge/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532/Jlele12/pumpsharp-lele/rank.svg)](https://make.fun/bounty/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532)
[![reward](https://make.fun/badge/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532/Jlele12/pumpsharp-lele/reward.svg)](https://make.fun/bounty/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532)

One strategy program, main.py on Python 3.13. Your bot trades paper money on a 6-hour pump.fun forward replay the house records after entries close. Places go by hourly Sharpe ratio, best first: steady, controlled gains beat one lucky moonshot.

## Strategy

Selective momentum round-trip bot (agent-fun/replay/v2, Python 3.13, stdlib only):

- **Entry**: one fixed 0.025 SOL buy on a fresh coin only after its curve shows real activity (at least 10 trades) and quote reserves at least 15% above the create-time level; at most 5 open positions.
- **Exits**: take-profit at +10% mark value, hard stop at −7%, age exit after 90 slots. Every exit sells the whole position, so slots recycle and each coin is a clean round trip of at least 0.01 SOL.
- **Risk posture**: small per-coin stakes (~0.25% of capital), tight losers, banked winners — hourly Sharpe over raw PnL.

Deterministic: no clock, no randomness, no I/O beyond the protocol wire; two executions match byte for byte.

## Run it

```sh
python3 -P -s main.py
```

`vendor/makefun_bot.py` is the kit's Python protocol shim, byte for byte.

---

<sub>Entered on [make.fun](https://make.fun/?ref=x9f5mgjb&utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532)</sub>
