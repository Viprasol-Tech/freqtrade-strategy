<div align="center">
  <img src="docs/assets/logo.png" alt="Viprasol Tech" width="140" />

  <h1>Freqtrade Strategy — ViprasolEmaStrategy</h1>

  <p><strong>A ready-to-use Freqtrade <code>IStrategy</code> with EMA/RSI indicators and clear entry/exit rules.</strong></p>

  <p><em>Built and maintained by Viprasol Tech.</em></p>

  <p>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy"><img src="https://img.shields.io/badge/freqtrade-stable-blue.svg" alt="Freqtrade" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy"><img src="https://img.shields.io/badge/python-3.10%2B-blue.svg" alt="Python 3.10+" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy/stargazers"><img src="https://img.shields.io/github/stars/Viprasol-Tech/freqtrade-strategy?style=social" alt="Stars" /></a>
  </p>
</div>

---

## Overview

`ViprasolEmaStrategy` is a trend-following [Freqtrade](https://www.freqtrade.io/)
strategy. It enters long when a fast EMA crosses above a slow EMA while RSI
confirms healthy (but not exhausted) momentum, and exits on trend reversal or
overbought conditions. Risk is managed with a staged `minimal_roi`, a hard
`stoploss`, and a trailing stop.

The strategy file lives at
[`user_data/strategies/ViprasolEmaStrategy.py`](user_data/strategies/ViprasolEmaStrategy.py)
and a sane, dry-run-by-default [`config.json`](config.json) is included.

## Features

- **Pure `IStrategy` implementation** — drops straight into any Freqtrade
  installation (interface version 3).
- **EMA crossover + RSI filter** — `populate_indicators`, `populate_entry_trend`,
  and `populate_exit_trend` with readable, commented rules.
- **Higher-timeframe trend filter** — a 200 EMA on the 4h chart via the
  `@informative` decorator.
- **Built-in risk management** — staged `minimal_roi`, hard `stoploss`, and a
  trailing stop that only activates once a profit offset is reached.
- **Hyperoptable** — EMA periods and RSI thresholds are exposed as
  `IntParameter`s, ready for `freqtrade hyperopt`.
- **Dry-run safe defaults** — `config.json` ships with `dry_run: true` and empty
  API keys so you cannot accidentally trade live.

## Requirements

- Python 3.10+
- [Freqtrade](https://www.freqtrade.io/en/stable/installation/) (stable) with
  TA-Lib installed

> Freqtrade is **not** bundled with this repo — it is a full trading framework.
> This repository ships only the strategy and config you drop into it.

## Quickstart

### 1. Install Freqtrade

Follow the official install guide. The quickest path on Linux/macOS:

```bash
git clone https://github.com/freqtrade/freqtrade.git
cd freqtrade
./setup.sh -i        # installs Freqtrade + TA-Lib into a virtualenv
source .venv/bin/activate
```

On Windows, the Docker install is recommended — see the
[Freqtrade Windows docs](https://www.freqtrade.io/en/stable/windows_installation/).

### 2. Add this strategy and config

Copy the files from this repo into your Freqtrade `user_data` directory:

```bash
cp /path/to/freqtrade-strategy/user_data/strategies/ViprasolEmaStrategy.py \
   user_data/strategies/
cp /path/to/freqtrade-strategy/config.json .
```

### 3. Download market data for backtesting

```bash
freqtrade download-data \
  --config config.json \
  --timeframes 1h 4h \
  --timerange 20240101-20240601
```

### 4. Backtest

```bash
freqtrade backtesting \
  --config config.json \
  --strategy ViprasolEmaStrategy \
  --timeframe 1h \
  --timerange 20240101-20240601
```

### 5. Optimise (optional)

The strategy exposes EMA periods and RSI thresholds for hyperopt:

```bash
freqtrade hyperopt \
  --config config.json \
  --strategy ViprasolEmaStrategy \
  --hyperopt-loss SharpeHyperOptLoss \
  --spaces buy sell \
  --epochs 100
```

### 6. Dry-run (paper trading)

`config.json` ships with `dry_run: true`, so this trades with simulated money:

```bash
freqtrade trade --config config.json --strategy ViprasolEmaStrategy
```

### 7. Going live

Only after you are satisfied with backtests **and** an extended dry-run:

1. Add real exchange API keys under `exchange.key` / `exchange.secret`.
2. Set `dry_run` to `false` in `config.json`.
3. Change every `CHANGE_ME` placeholder in the `api_server` block.

## Strategy parameters

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `timeframe` | `1h` | Base candle timeframe |
| `fast_ema_period` | `12` | Fast EMA length |
| `slow_ema_period` | `26` | Slow EMA length |
| `buy_rsi_floor` | `30` | Minimum RSI to allow entries |
| `buy_rsi_ceiling` | `70` | Maximum RSI to allow entries |
| `sell_rsi` | `78` | RSI level that forces an exit |
| `stoploss` | `-0.10` | Hard stop (-10%) |
| `minimal_roi` | staged | Take-profit by trade age |
| `trailing_stop` | `true` | Trailing stop enabled |

## Contributing

Contributions are welcome. Please open an issue to discuss substantial changes
first, then submit a pull request. Keep strategy logic readable and documented,
and include backtest evidence for any rule changes.

## Disclaimer

This software is provided for **educational and research purposes only**. It is
**not financial advice**. Trading cryptocurrencies carries substantial risk and
you can lose money. Past performance does not guarantee future results. Always
backtest and dry-run before risking real capital. You are solely responsible for
any trades you place.

## Contact — Viprasol Tech Private Limited

- Website: [viprasol.com](https://viprasol.com)
- Email: [support@viprasol.com](mailto:support@viprasol.com)
- Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) | WhatsApp: +91 96336 52112
- GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) | [LinkedIn](https://www.linkedin.com/in/viprasol/) | X [@viprasol](https://twitter.com/viprasol)

## License

[MIT](LICENSE) (c) 2025 Viprasol Tech Private Limited
