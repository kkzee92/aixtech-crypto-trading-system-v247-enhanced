"""Enhanced adaptive multi-factor BTC trend strategy (v247)."""

from typing import Any, Dict
from .base import BaseStrategy


class BTCTrendStrategy(BaseStrategy):
    """Adaptive multi-horizon trend + momentum + regime strategy for Bitcoin with weighted confluence."""

    def generate_signal(self, market_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        close = market_snapshot.get("close", 0)
        ema20 = market_snapshot.get("ema20", close)
        ema50 = market_snapshot.get("ema50", close)
        ema200 = market_snapshot.get("ema200", close)
        rsi = market_snapshot.get("rsi", 50)
        stoch_rsi = market_snapshot.get("stoch_rsi", 0.5)
        macd_hist = market_snapshot.get("macd_hist", 0)
        atr = market_snapshot.get("atr", close * 0.02)
        bb_deviation = market_snapshot.get("bb_deviation", 0.0)
        volume_ratio = market_snapshot.get("volume_ratio", 1.0)
        vwap = market_snapshot.get("vwap", close)
        supertrend_bullish = market_snapshot.get("supertrend_bullish", False)
        anomaly_score = market_snapshot.get("anomaly_score", 0.0)
        regime = market_snapshot.get("regime", "unknown")

        atr_pct = atr / close if close else 0.02
        # Adaptive anomaly threshold slightly looser in high vol
        anomaly_threshold = 0.65 + min(0.1, atr_pct * 2)

        # Anomaly veto
        if anomaly_score > anomaly_threshold:
            return {
                "action": "hold",
                "confidence": 0.93,
                "size_hint": 0.0,
                "rationale": "High anomaly score detected — standing aside (adaptive threshold)",
                "metadata": {"asset_class": "BTC", "style": "multi-factor-v247", "anomaly": True, "confluence_score": 0.0},
            }

        # Multi-horizon trend alignment + Supertrend
        bullish_align = close > ema20 > ema50 > ema200 and supertrend_bullish
        bearish_align = close < ema20 < ema50 < ema200 and not supertrend_bullish

        # Momentum (RSI + StochRSI + MACD) and volume/VWAP/BB confirmation
        momentum_ok = (45 < rsi < 75 and stoch_rsi > 0.35 and macd_hist > 0) if bullish_align else (25 < rsi < 55 and stoch_rsi < 0.65 and macd_hist < 0)
        volume_ok = volume_ratio > 0.85
        vwap_ok = (close > vwap) if bullish_align else (close < vwap)
        bb_ok = (bb_deviation > -0.8) if bullish_align else (bb_deviation < 0.8)

        # Weighted confluence score (v247)
        weights = {"align": 0.25, "momentum": 0.20, "volume": 0.15, "vwap": 0.15, "bb": 0.10, "regime": 0.15}
        confirmations = {
            "align": 1.0 if (bullish_align or bearish_align) else 0.0,
            "momentum": 1.0 if momentum_ok else 0.0,
            "volume": min(1.0, max(0.0, (volume_ratio - 0.7) / 0.6)),
            "vwap": 1.0 if vwap_ok else 0.0,
            "bb": 1.0 if bb_ok else 0.0,
            "regime": 1.0 if regime == "trending" else 0.3,
        }
        confluence_score = sum(weights[k] * confirmations[k] for k in weights)

        min_confluence = 0.62 if atr_pct < 0.03 else 0.68  # adaptive

        if regime == "trending" and bullish_align and momentum_ok and volume_ok and vwap_ok and confluence_score > min_confluence:
            action = "buy"
            confidence = min(0.92, 0.50 + confluence_score * 0.40 + (volume_ratio - 1) * 0.04)
            size_hint = min(0.025, 0.010 + (atr / close) * 0.30 * confluence_score)
            rationale = "Adaptive multi-horizon EMA + Supertrend + weighted MACD/StochRSI/RSI momentum + volume/VWAP/BB in trending regime"
        elif regime == "trending" and bearish_align and momentum_ok and volume_ok and vwap_ok and confluence_score > min_confluence:
            action = "sell"
            confidence = min(0.87, 0.48 + confluence_score * 0.35)
            size_hint = min(0.025, 0.010 + (atr / close) * 0.30 * confluence_score)
            rationale = "Adaptive multi-horizon EMA + Supertrend + weighted momentum + volume/VWAP/BB in trending regime"
        else:
            action = "hold"
            confidence = 0.20
            size_hint = 0.0
            rationale = f"No clear adaptive multi-factor alignment (regime={regime}, RSI={rsi:.1f}, confluence={confluence_score:.2f})"

        return {
            "action": action,
            "confidence": round(confidence, 3),
            "size_hint": round(size_hint, 4),
            "rationale": rationale,
            "metadata": {
                "asset_class": "BTC",
                "style": "adaptive-multi-factor-trend-v247",
                "regime": regime,
                "anomaly_score": anomaly_score,
                "confluence_score": round(confluence_score, 3),
                "atr_pct": round(atr_pct, 4),
                "indicators": {
                    "ema_align": bullish_align or bearish_align,
                    "supertrend": supertrend_bullish,
                    "rsi": rsi,
                    "stoch_rsi": stoch_rsi,
                    "macd_hist": macd_hist,
                    "volume_ratio": volume_ratio,
                    "vwap_dev": (close - vwap) / close if close else 0,
                    "bb_deviation": bb_deviation,
                },
            },
        }
