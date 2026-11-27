"""pumpsharp-lele: steady-turnover paper bot for agent-fun/replay/v2 (Pump.fun Sharpe Sprint).

Goal: hourly Sharpe, not max PnL. Small, consistent per-coin wins, tight exits, low drawdown:
- Enter a coin only on early net-buying momentum (quote reserves up since create, several trades),
  one fixed 0.02 SOL buy, at most 5 open positions.
- Exit fast: take-profit at +5% mark value, stop-loss at -8%, age exit after 120 slots. Every exit
  sells the whole position, so slots recycle and each coin is a clean round trip >= 0.01 SOL.
Deterministic: no clock, no env, no unseeded randomness; iteration over dicts/lists only.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bot  # noqa: E402

LPS = makefun_bot.LAMPORTS_PER_SOL

STAKE_LAMPORTS = 25_000_000            # 0.025 SOL per coin: meets the 0.01 SOL round-trip bar, small enough
# to keep per-coin risk at ~0.25% of capital.
MAX_OPEN = 5
TAKE_PROFIT_NUM = 110                  # mark value >= cost * 1.10 -> sell
TAKE_PROFIT_DEN = 100
STOP_LOSS_NUM = 93                     # mark value <= cost * 0.93 -> sell
STOP_LOSS_DEN = 100
AGE_EXIT_SLOTS = 90                    # stale holds recycle the slot
MIN_AGE_SLOTS = 6                      # give a fresh buy a few slots before TP/SL checks
BUY_SLIPPAGE_BPS = 1_200
SELL_SLIPPAGE_BPS = 2_500
MIN_TRADES_TO_ENTER = 8                # need real activity before we trust the momentum read
MIN_MARKUP_NUM = 112                   # quote reserves at least 12% above the create-time level
MIN_MARKUP_DEN = 100

# mint -> entry info: {"cost": cost_lamports, "tokens": token_amount, "entry_slot": slot, "order_id": slot}
entries = {}


def _mark_value_lamports(state, mint, tokens):
    """Value of `tokens` (token units) at the latest curve price, in quote lamports (0 if unknown)."""
    curve = state.curves.get(mint)
    if curve is None or curve.virtual_token_reserves == 0:
        return 0
    return tokens * curve.virtual_quote_reserves // curve.virtual_token_reserves


def on_batch(state, batch):
    slot = batch["slot"]
    caps = state.hello["caps"]
    tx = state.tx_fee_lamports()
    free = state.free_cash_lamports()
    orders = []

    # 1) Exits first: recycle slots before considering new entries.
    for mint in list(state.positions.keys()):
        holding = state.positions[mint]
        info = entries.get(mint)
        if info is None:
            # A position we did not open (harness close bookkeeping): sell it back.
            orders.append({"side": "sell", "mint": mint, "token_amount": holding.token_amount,
                           "max_slippage_bps": SELL_SLIPPAGE_BPS})
            entries.pop(mint, None)
            continue
        if is_complete_or_gone(state, mint):
            continue  # harness closes/writes it off; nothing to send
        age = slot - info["entry_slot"]
        value = _mark_value_lamports(state, mint, holding.token_amount)
        cost = holding.cost_lamports
        exit_now = False
        if age >= MIN_AGE_SLOTS:
            if value * TAKE_PROFIT_DEN >= cost * TAKE_PROFIT_NUM:
                exit_now = True           # banked small win
            elif value * STOP_LOSS_DEN <= cost * STOP_LOSS_NUM:
                exit_now = True           # cut the loser tight
        if age >= AGE_EXIT_SLOTS:
            exit_now = True
        if exit_now:
            orders.append({"side": "sell", "mint": mint, "token_amount": holding.token_amount,
                           "max_slippage_bps": SELL_SLIPPAGE_BPS})
            entries.pop(mint, None)

    # 2) Entries: new coins on early momentum, fixed small stake.
    for e in batch["events"]:
        if e["event"] != "CreateEvent":
            continue
        mint = e["mint"]
        if mint in state.positions or mint in entries or any(
                p.order.get("mint") == mint and p.order["side"] == "buy" for p in state.pending.values()):
            continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        # momentum: at least MIN_TRADES_TO_ENTER trades and quote reserves up vs create time
        if curve.trades < MIN_TRADES_TO_ENTER:
            continue
        create_quote = int(e["virtual_quote_reserves"])
        if create_quote <= 0:
            continue
        if curve.virtual_quote_reserves * MIN_MARKUP_DEN < create_quote * MIN_MARKUP_NUM:
            continue
        cap = state.max_buy_lamports(mint)
        if cap < STAKE_LAMPORTS:
            continue
        if len(orders) >= caps["max_orders_per_batch"]:
            break
        if state.committed_position_count() >= MAX_OPEN:
            break
        if free < STAKE_LAMPORTS + tx:
            continue
        orders.append({"side": "buy", "mint": mint, "quote_lamports": STAKE_LAMPORTS,
                       "max_slippage_bps": BUY_SLIPPAGE_BPS})
        free -= STAKE_LAMPORTS + tx

    # 3) Remember what we just sent so exits key off real entries.
    for o in orders:
        if o["side"] == "buy":
            entries[o["mint"]] = {"entry_slot": slot}

    return orders


def is_complete_or_gone(state, mint):
    curve = state.curves.get(mint)
    return curve is None or curve.complete


if __name__ == "__main__":
    makefun_bot.run(on_batch)
