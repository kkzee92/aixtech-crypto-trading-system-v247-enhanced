"""Context redaction utility for AI agents and multi-agent layers (v247)."""

from typing import Any, Dict, Set


class ContextRedactor:
    """Strips sensitive or unnecessary fields from market snapshots before agent handoff."""

    SENSITIVE_KEYS: Set[str] = {
        "api_key", "secret", "password", "token", "private_key",
        "raw_orderbook", "account_balance", "positions_raw",
    }

    ALLOWED_PREFIXES = ("ema", "rsi", "stoch", "macd", "atr", "bb_", "vwap", "volume", "supertrend", "anomaly", "regime", "funding", "relative", "liquidity", "close", "open", "high", "low")

    def redact(self, snapshot: Dict[str, Any]) -> Dict[str, Any]:
        """Return a redacted copy suitable for agent consumption."""
        redacted = {}
        for k, v in snapshot.items():
            key_lower = k.lower()
            if any(s in key_lower for s in self.SENSITIVE_KEYS):
                continue
            if any(key_lower.startswith(p) for p in self.ALLOWED_PREFIXES) or key_lower in {"close", "regime", "anomaly_score"}:
                redacted[k] = v
        # Always include a note
        redacted["_redacted"] = True
        redacted["_version"] = "v247"
        return redacted
