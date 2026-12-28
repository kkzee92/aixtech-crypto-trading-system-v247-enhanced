"""Enhanced adaptive alts momentum strategy (v247) with liquidity and weighted confluence."""

from typing import Any, Dict
from .base import BaseStrategy


class AltsMomentumStrategy(BaseStrategy):
    def generate_signal(self, market_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        volume_ratio = market_snapshot.get("volume_ratio", 1)
        relative_strength = market_snapshot.get("relative_strength_btc", 1)
        rsi = market_snapshot.get("rsi", 50)
        anomaly = market_snapshot.get("anomaly_score", 0)
        liquidity = market_snapshot.get("liquidity_usd", 0)
        regime = market_snapshot.get("regime", "unknown")

        if anomaly > 0.58 or liquidity < 600000:
            return {"action": "hold", "confidence": 0.88, "size_hint": 0.0, "rationale": "Anomaly or low liquidity veto", "metadata": {"asset_class": "Alts", "confluence_score": 0.0}}

        vol_score = min(1.0, max(0.0, (volume_ratio - 1.1) / 0.5))
        rs_score = min(1.0, max(0.0, (relative_strength - 1.02) / 0.08))
        rsi_score = 1.0 if 52 < rsi < 73 else 0.0
        regime_score = 1.0 if regime == "trending" else 0.4

        conf = 0.35 * vol_score + 0.30 * rs_score + 0.20 * rsi_score + 0.15 * regime_score

        if conf > 0.62:
            return {
                "action": "buy",
                "confidence": round(min(0.80, 0.50 + conf * 0.35), 3),
                "size_hint": round(min(0.014, 0.008 + conf * 0.006), 4),
                "rationale": "Adaptive momentum breakout with relative strength, volume, and liquidity confirmation",
                "metadata": {"asset_class": "Alts", "style": "adaptive-momentum-v247", "confluence_score": round(conf, 3)},
            }
        return {
            "action": "hold",
            "confidence": 0.22,
            "size_hint": 0.0,
            "rationale": "Insufficient adaptive momentum confluence for alts",
            "metadata": {"asset_class": "Alts", "confluence_score": round(conf, 3)},
        }
