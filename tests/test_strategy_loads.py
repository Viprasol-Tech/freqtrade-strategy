"""The strategy file must import and compute its indicators on a Freqtrade install."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("freqtrade")
pytest.importorskip("talib")

STRATEGY_FILE = (
    Path(__file__).resolve().parents[1]
    / "user_data"
    / "strategies"
    / "ViprasolEmaStrategy.py"
)


def load_strategy_class():
    spec = importlib.util.spec_from_file_location("ViprasolEmaStrategy", STRATEGY_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ViprasolEmaStrategy


def test_strategy_imports_and_populates_bollinger_bands():
    from freqtrade.enums import CandleType
    from freqtrade.strategy import IStrategy

    strategy_class = load_strategy_class()
    assert issubclass(strategy_class, IStrategy)

    close = 100 + np.sin(np.arange(120) / 5.0) * 5
    candles = pd.DataFrame(
        {
            "open": close,
            "high": close + 1,
            "low": close - 1,
            "close": close,
            "volume": np.full(120, 1000.0),
        }
    )

    strategy = strategy_class({"candle_type_def": CandleType.SPOT})
    result = strategy.populate_indicators(candles, {"pair": "BTC/USDT"})

    last = result.iloc[-1]
    assert last["bb_lowerband"] < last["bb_middleband"] < last["bb_upperband"]
