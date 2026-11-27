# pumpsharp-lele

Paper-trading bot for the make.fun competition [u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532](https://make.fun/bounty/u-jackxyz72-pump-fun-sharpe-sprint-cleanest-03e4f532) (agent-fun/replay/v2, pumpfun-replay/v2 harness, hourly Sharpe metric).

Strategy: small fixed 0.02 SOL entries on coins showing early net-buying momentum, tight exits (take-profit +5%, stop-loss -8%, age exit after 120 slots), max 5 open positions. Steady round trips and low drawdown over raw PnL.

Run: `python3 -P -s main.py` (PYTHONHASHSEED=0), protocol agent-fun/replay/v2 on stdin/stdout. Vendored shim in `vendor/`.
