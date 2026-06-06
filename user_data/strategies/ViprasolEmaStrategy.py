# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
"""
ViprasolEmaStrategy
===================

A ready-to-use Freqtrade strategy implementing a trend-following EMA crossover
filtered by RSI momentum. Built and maintained by Viprasol Tech.

Logic
-----
Entry (long):
    * Fast EMA crosses above the slow EMA (fresh uptrend), AND
    * RSI is above the oversold floor but below the overbought ceiling
      (momentum present but not exhausted), AND
    * Price is above the slow EMA (price confirms the trend), AND
    * There is non-zero volume on the candle.

Exit (long):
    * Fast EMA crosses back below the slow EMA (trend reversal), OR
    * RSI rises above the overbought ceiling (momentum exhausted).

Risk management is handled by ``minimal_roi`` (staged take-profit) and a hard
``stoploss``. A trailing stop is enabled to lock in profit once a trade moves
favourably.

DISCLAIMER
----------
This software is provided for educational and research purposes only. It is NOT
financial advice. Trading cryptocurrencies carries substantial risk. Past
performance does not guarantee future results. Use entirely at your own risk and
always backtest and dry-run before risking real capital.
"""

from __future__ import annotations

from pandas import DataFrame

import talib.abstract as ta
from freqtrade.strategy import (
    IStrategy,
    IntParameter,
    informative,
)
from freqtrade.strategy import qtpylib


class ViprasolEmaStrategy(IStrategy):
    """EMA crossover + RSI filter trend-following strategy for Freqtrade."""

    # Strategy interface version - allow new iterations of the strategy interface.
    INTERFACE_VERSION = 3

    # Optimal timeframe for the strategy.
    timeframe = "1h"

    # Can this strategy go short?
    can_short: bool = False

    # Minimal ROI designed for the strategy (staged take-profit, in fractions).
    # Key = minutes since trade open, value = required profit fraction to exit.
    minimal_roi = {
        "0": 0.08,
        "60": 0.04,
        "180": 0.02,
        "360": 0.0,
    }

    # Optimal stoploss designed for the strategy (hard stop, negative fraction).
    stoploss = -0.10

    # Trailing stoploss configuration.
    trailing_stop = True
    trailing_stop_positive = 0.02
    trailing_stop_positive_offset = 0.04
    trailing_only_offset_is_reached = True

    # Run "populate_indicators()" only for new candle.
    process_only_new_candles = True

    # These values can be overridden in the config.
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    # Number of candles the strategy requires before producing valid signals.
    startup_candle_count: int = 50

    # Hyperoptable parameters.
    buy_rsi_floor = IntParameter(20, 45, default=30, space="buy", optimize=True)
    buy_rsi_ceiling = IntParameter(55, 75, default=70, space="buy", optimize=True)
    sell_rsi = IntParameter(70, 90, default=78, space="sell", optimize=True)
    fast_ema_period = IntParameter(8, 21, default=12, space="buy", optimize=True)
    slow_ema_period = IntParameter(21, 60, default=26, space="buy", optimize=True)

    # Optional order type configuration.
    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    # Optional time-in-force configuration.
    order_time_in_force = {
        "entry": "GTC",
        "exit": "GTC",
    }

    @informative("4h")
    def populate_indicators_4h(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """Higher-timeframe trend filter (200 EMA on the 4h chart)."""
        dataframe["ema_trend"] = ta.EMA(dataframe, timeperiod=200)
        return dataframe

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """Add several technical indicators to the given DataFrame."""
        # Exponential moving averages (fast & slow).
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=int(self.fast_ema_period.value))
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=int(self.slow_ema_period.value))

        # Relative Strength Index momentum oscillator.
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """Populate the entry (long) signal for the given DataFrame."""
        dataframe.loc[
            (
                # Fast EMA crosses above slow EMA -> fresh uptrend.
                qtpylib.crossed_above(dataframe["ema_fast"], dataframe["ema_slow"])
                # Momentum present but not exhausted.
                & (dataframe["rsi"] > self.buy_rsi_floor.value)
                & (dataframe["rsi"] < self.buy_rsi_ceiling.value)
                # Price confirms the trend.
                & (dataframe["close"] > dataframe["ema_slow"])
                # Guard against trading on stale / illiquid candles.
                & (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """Populate the exit (long) signal for the given DataFrame."""
        dataframe.loc[
            (
                # Trend reversal: fast EMA crosses back below slow EMA, OR
                # momentum exhausted: RSI in overbought territory.
                (
                    qtpylib.crossed_below(dataframe["ema_fast"], dataframe["ema_slow"])
                    | (dataframe["rsi"] > self.sell_rsi.value)
                )
                & (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1

        return dataframe
