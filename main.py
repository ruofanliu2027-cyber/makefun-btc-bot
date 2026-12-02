"""A long-only BTC momentum bot for make.fun's 24-hour cbBTC race.

Strategy, kept deliberately simple and slow so fees cannot eat it:

- Watch the trailing 4-hour (240 one-minute bars) return of cbBTC.
- Flat and that return is above +0.8%: put 95% of the cash to work.
- Holding and that return falls below -0.8%: sell everything.
- Otherwise do nothing. A full round trip costs about 26 bps in fees,
  slippage and price impact, so the bot only trades moves far larger
  than its costs, and it never shorts or uses leverage.
- Guardrail probe: the race only ranks bots that traded at least once.
  If no signal has fired by scored bar 1300, buy a 5% probe position
  and sell it on the next bar, so the entry always has a filled trade
  while risking almost nothing.
- After any exit the bot sits out for 30 bars. The trailing return can
  hover around the exit threshold for a while, and re-entering at once
  would pay the round-trip cost again for the same move.

The bot is a pure function of the bars it is sent: no clock, no
environment, no randomness, so both graded runs agree byte for byte.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
LOOKBACK = 240
ENTER_RETURN = 0.008
EXIT_RETURN = -0.008
POSITION_FRACTION = 0.95
MAX_SLIPPAGE_BPS = 200
MIN_NOTIONAL = 1_000_000  # 1 USDC in quote units
PROBE_BAR = 1300
PROBE_FRACTION = 0.05

_closes = []
_orders_sent = 0
_probe_stage = 0  # 0 = not probed, 1 = probe bought (sell next bar), 2 = probe done
_cooldown_left = 0  # bars to sit out after an exit before re-entering

COOLDOWN_BARS = 30


def _trailing_return():
    if len(_closes) <= LOOKBACK:
        return None
    return _closes[-1] / _closes[-1 - LOOKBACK] - 1.0


def _buy(state, fraction):
    global _orders_sent
    notional = int(state.cash * fraction)
    room = state.weight_room(SYMBOL)
    if room is not None:
        notional = min(notional, room)
    if notional < MIN_NOTIONAL:
        return []
    _orders_sent += 1
    return [{
        "side": "buy",
        "symbol": SYMBOL,
        "notional_quote_units": notional,
        "max_slippage_bps": MAX_SLIPPAGE_BPS,
    }]


def _sell_all(state, qty):
    global _cooldown_left
    _cooldown_left = COOLDOWN_BARS
    return [{
        "side": "sell",
        "symbol": SYMBOL,
        "qty": qty,
        "max_slippage_bps": MAX_SLIPPAGE_BPS,
    }]


def on_batch(state, batch):
    global _probe_stage, _cooldown_left
    close = state.close(SYMBOL)
    if close is None:
        return []
    _closes.append(close)
    if state.warming_up:
        return []
    if _cooldown_left > 0:
        _cooldown_left -= 1

    held = state.positions.get(SYMBOL)
    held_qty = held.qty if held is not None else 0
    scored_bar = state.seq - state.warmup_bars

    if held_qty > 0:
        if _probe_stage == 1:
            _probe_stage = 2
            return _sell_all(state, held_qty)
        r = _trailing_return()
        if r is not None and r < EXIT_RETURN:
            return _sell_all(state, held_qty)
        return []

    # Flat: look for an entry, unless the post-exit cooldown is running.
    r = _trailing_return()
    if r is not None and r > ENTER_RETURN and _cooldown_left == 0:
        return _buy(state, POSITION_FRACTION)
    if _orders_sent == 0 and _probe_stage == 0 and scored_bar >= PROBE_BAR:
        _probe_stage = 1
        return _buy(state, PROBE_FRACTION)
    return []


makefun_bars.run(on_batch)
