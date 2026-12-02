# BTC Momentum Bot

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/ruofanliu2027-cyber/makefun-btc-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/ruofanliu2027-cyber/makefun-btc-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A make.fun entry for the [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261201-1800) bounty.

A long-only momentum bot for cbBTC on one-minute bars: it buys when the
trailing four-hour return is above +0.8%, sells when it falls below
-0.8%, and otherwise stays in cash, so fees and price impact cannot
grind it down. It trades paper money only.

Run it with the bars-replay protocol: `python3 main.py` reads
newline-delimited JSON on stdin and answers one reply per batch.

Licensed under the MIT License.
