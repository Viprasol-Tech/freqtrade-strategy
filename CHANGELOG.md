# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2025-01-15

### Added

- **ADX trend-strength filter** (`adx`, `plus_di`, `minus_di`) so entries only
  fire in genuine trends, not chop, and only when directional movement agrees.
- **Bollinger Bands** (`bb_upperband`, `bb_middleband`, `bb_lowerband`,
  `bb_width`) used to avoid chasing blow-off tops on entry and to optionally exit
  on over-extension above the upper band.
- **Volume-surge filter** (`volume_mean`, `volume_ratio`) requiring real
  participation above the rolling mean before entering.
- **ATR indicator** feeding a new ATR-aware `custom_stoploss` that ratchets the
  stop tighter as a trade moves into profit (`use_custom_stoploss = True`).
- **More hyperopt parameters** across `buy`, `sell` and `protection` spaces:
  `buy_adx_min`, `buy_volume_factor`, `buy_use_htf_trend`, `sell_on_bb_upper`,
  `csl_atr_multiplier`, `cooldown_lookback`, `stop_duration`,
  `use_stoploss_guard` — using `IntParameter`, `DecimalParameter`, and
  `BooleanParameter`.
- **Protections** via a dynamic `protections` property: `CooldownPeriod`,
  `MaxDrawdown`, `LowProfitPairs`, and a toggleable `StoplossGuard`.
- **`plot_config`** for `freqtrade plot-dataframe` (EMAs + Bollinger on the main
  plot; RSI, ADX, and volume ratio as subplots).
- **Explicit `informative_pairs()`** declaration alongside the `@informative("4h")`
  decorator, plus an `htf_bull_4h` higher-timeframe bias column.
- **`confirm_trade_entry` hook** as a final liquidity guard before opening a trade.
- **Richer `config.json`**: `unlimited` stake with `available_capital`, six
  pairlist filters (Static, Age, Price, Spread, RangeStability, Volatility), an
  expanded whitelist/blacklist, an `edge` block (disabled by default), full
  Telegram notification settings, `feather` data format, and explicit
  strategy-level risk keys mirrored from the strategy.

### Changed

- `startup_candle_count` raised from 50 to 200 to satisfy the 4h 200-EMA
  informative indicator.
- Entry/exit conditions refactored to a composable list reduced with `&` for
  readability and easier extension.

## [0.1.0] - 2025-01-01

### Added

- Initial release: `ViprasolEmaStrategy`, an EMA-crossover + RSI trend-following
  Freqtrade `IStrategy` with staged `minimal_roi`, hard `stoploss`, trailing
  stop, a 4h 200-EMA informative filter, basic `IntParameter` hyperopt support,
  and a dry-run-by-default `config.json`.

[0.2.0]: https://github.com/Viprasol-Tech/freqtrade-strategy/releases/tag/v0.2.0
[0.1.0]: https://github.com/Viprasol-Tech/freqtrade-strategy/releases/tag/v0.1.0
