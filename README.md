<div align="center">
  <img src="docs/assets/logo.png" alt="Viprasol Tech" width="140" />

  <h1>Freqtrade Strategy — ViprasolEmaStrategy</h1>

  <p><strong>A production-grade, fully hyperoptable Freqtrade <code>IStrategy</code>: EMA crossover confirmed by RSI, ADX, Bollinger Bands, a volume surge, and a higher-timeframe trend bias — with protections and an ATR-aware custom stoploss.</strong></p>

  <p><em>Built and maintained by Viprasol Tech.</em></p>

  <p>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy"><img src="https://img.shields.io/badge/freqtrade-stable-blue.svg" alt="Freqtrade" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy"><img src="https://img.shields.io/badge/python-3.10%2B-blue.svg" alt="Python 3.10+" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy"><img src="https://img.shields.io/badge/version-0.2.0-orange.svg" alt="Version 0.2.0" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy"><img src="https://img.shields.io/badge/interface-v3-blueviolet.svg" alt="IStrategy v3" /></a>
    <a href="https://github.com/Viprasol-Tech/freqtrade-strategy/stargazers"><img src="https://img.shields.io/github/stars/Viprasol-Tech/freqtrade-strategy?style=social" alt="Stars" /></a>
  </p>
</div>

---

## Overview

`ViprasolEmaStrategy` is a trend-following [Freqtrade](https://www.freqtrade.io/)
strategy that only takes a long when **multiple, independent filters agree**: a
fast EMA crosses above a slow EMA, RSI shows healthy (but not exhausted)
momentum, ADX confirms the trend is real, price sits below the upper Bollinger
Band (so we aren't chasing a top), there's a genuine volume surge, and the
higher-timeframe (4h) 200-EMA bias is bullish. It exits on trend reversal,
overbought momentum, or over-extension above the upper band.

Risk is managed with a staged `minimal_roi`, a hard `stoploss`, a native
trailing stop, **protections** (cooldown, drawdown, low-profit, stoploss guard),
and an **ATR-aware `custom_stoploss`** that ratchets tighter as a trade profits.

Everything that defines the edge is exposed as a **hyperopt parameter**, so the
whole strategy can be tuned with `freqtrade hyperopt`.

- Strategy: [`user_data/strategies/ViprasolEmaStrategy.py`](user_data/strategies/ViprasolEmaStrategy.py)
- Config (dry-run by default): [`config.json`](config.json)

## Features

- 📈 **Pure `IStrategy` (interface v3)** — drops straight into any Freqtrade install.
- 🧩 **Multi-filter entries** — EMA crossover + RSI band + ADX/DI + Bollinger + volume surge.
- 🕓 **Higher-timeframe bias** — 200-EMA on the 4h chart via the `@informative` decorator and an explicit `informative_pairs()`.
- 🛡️ **Protections** — `CooldownPeriod`, `MaxDrawdown`, `LowProfitPairs`, and a toggleable `StoplossGuard`.
- 🎯 **ATR-aware custom stoploss** — ratchets the stop tighter as profit grows, on top of the native trailing stop.
- 🔧 **Fully hyperoptable** — `IntParameter`, `DecimalParameter`, and `BooleanParameter` across `buy`, `sell`, and `protection` spaces.
- 📊 **`plot_config` included** — EMAs + Bollinger on the main plot; RSI, ADX, and volume-ratio subplots.
- ✅ **Confirmation hook** — `confirm_trade_entry` rejects flat/zero-volume candles.
- 🧪 **Dry-run safe defaults** — `config.json` ships with `dry_run: true` and empty API keys.
- 🧰 **Production config** — six pairlist filters, blacklist for leveraged/stable pairs, Telegram notifications, and an `edge` block (disabled).

## Requirements

- Python 3.10+
- [Freqtrade](https://www.freqtrade.io/en/stable/installation/) (stable) with TA-Lib installed

> Freqtrade is **not** bundled with this repo — it is a full trading framework.
> This repository ships only the strategy and config you drop into it.

## Install & run on Freqtrade

### 1. Install Freqtrade

```bash
git clone https://github.com/freqtrade/freqtrade.git
cd freqtrade
./setup.sh -i        # installs Freqtrade + TA-Lib into a virtualenv
source .venv/bin/activate
```

On Windows, the Docker install is recommended — see the
[Freqtrade Windows docs](https://www.freqtrade.io/en/stable/windows_installation/).

### 2. Add this strategy and config

```bash
cp /path/to/freqtrade-strategy/user_data/strategies/ViprasolEmaStrategy.py \
   user_data/strategies/
cp /path/to/freqtrade-strategy/config.json .
```

### 3. Download market data (the 4h informative needs its own timeframe)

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

### 5. Optimise with hyperopt (optional)

The strategy exposes `buy`, `sell`, and `protection` spaces:

```bash
freqtrade hyperopt \
  --config config.json \
  --strategy ViprasolEmaStrategy \
  --hyperopt-loss SharpeHyperOptLoss \
  --spaces buy sell protection \
  --epochs 200
```

### 6. Visualise

```bash
freqtrade plot-dataframe \
  --config config.json \
  --strategy ViprasolEmaStrategy \
  --pairs BTC/USDT
```

### 7. Dry-run (paper trading)

`config.json` ships with `dry_run: true`, so this trades with simulated money:

```bash
freqtrade trade --config config.json --strategy ViprasolEmaStrategy
```

### 8. Going live

Only after you are satisfied with backtests **and** an extended dry-run:

1. Add real exchange API keys under `exchange.key` / `exchange.secret`.
2. Set `dry_run` to `false` in `config.json`.
3. Change every `CHANGE_ME` placeholder in the `api_server` block.

## Inputs / parameters

| Parameter | Space | Type | Default | Meaning |
|-----------|-------|------|---------|---------|
| `fast_ema_period` | buy | Int | `12` | Fast EMA length |
| `slow_ema_period` | buy | Int | `26` | Slow EMA length |
| `buy_rsi_floor` | buy | Int | `30` | Minimum RSI to allow entries |
| `buy_rsi_ceiling` | buy | Int | `70` | Maximum RSI to allow entries |
| `buy_adx_min` | buy | Int | `25` | Minimum ADX (trend strength) to enter |
| `buy_volume_factor` | buy | Decimal | `1.2` | Volume must exceed this × rolling mean |
| `buy_use_htf_trend` | buy | Boolean | `true` | Require bullish 4h 200-EMA bias |
| `sell_rsi` | sell | Int | `78` | RSI level that forces an exit |
| `sell_on_bb_upper` | sell | Boolean | `true` | Exit when close > upper Bollinger Band |
| `csl_atr_multiplier` | sell | Decimal | `2.0` | ATR multiple for the custom stoploss |
| `cooldown_lookback` | protection | Int | `5` | Cooldown candles after a trade |
| `stop_duration` | protection | Int | `60` | Pause length (candles) when a guard triggers |
| `use_stoploss_guard` | protection | Boolean | `true` | Enable the `StoplossGuard` protection |
| `stoploss` | — | float | `-0.10` | Hard stop (-10%) |
| `minimal_roi` | — | dict | staged | Take-profit by trade age |
| `trailing_stop` | — | bool | `true` | Native trailing stop enabled |

## Roadmap

- [x] EMA crossover + RSI filter (v0.1.0)
- [x] ADX / DI trend-strength filter
- [x] Bollinger Bands (entry guard + exit)
- [x] Volume-surge confirmation
- [x] Protections (cooldown, drawdown, low-profit, stoploss guard)
- [x] ATR-aware custom stoploss
- [x] `plot_config` and explicit `informative_pairs()`
- [ ] Optional short side (`can_short`) for futures mode
- [ ] Position adjustment / DCA entries
- [ ] Sample hyperopt results and walk-forward notes
- [ ] CI workflow that runs `py_compile` and validates `config.json`

## FAQ

**Does this guarantee profit?** No. It is an educational template. Backtest and
dry-run it yourself; past performance does not predict the future.

**Which exchange does it use?** The config targets Binance spot by default, but
any ccxt-supported exchange Freqtrade lists will work — adjust the `exchange`
block and pairlist.

**Why is `startup_candle_count` 200?** The 4h 200-EMA informative indicator needs
200 prior 4h candles before it produces valid values.

**Can I disable the higher-timeframe filter?** Yes — set `buy_use_htf_trend` to
`false` (it's a hyperopt `BooleanParameter`).

**The volume surge filter blocks most entries — is that wrong?** Lower
`buy_volume_factor` toward `1.0`, or include it in your hyperopt `buy` space.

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
