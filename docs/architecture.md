# Architecture Overview (v247)

Modular, educational framework for paper-only automated cryptocurrency trading information systems with enhanced adaptive strategies and zero-trust security.

## Layers

1. **Data Ingestion**: Normalized market snapshots with multi-horizon indicators, anomaly scores, regime flags, multi-source validation, and pre-filters.
2. **Multi-Agent Analysis**: Specialist agents operate exclusively on fully redacted snapshots (no secrets, limited/sanitized context). Incorporates AI coding-agent harness patterns for isolation and disclosure.
3. **Strategy Modules**: Per-asset-class multi-factor generators with adaptive/weighted confluence scoring producing structured signals.
4. **Deterministic Risk Gate**: Hard-coded, non-negotiable checks (size, heat, drawdown, anomaly, volatility, liquidity, confluence) before any paper action.
5. **Paper Execution**: Simulated fills only.
6. **Audit & Monitoring**: Immutable HMAC-chained logs with correlation IDs, kill switches, observability, and independent monitoring plane.

All components emphasize capital preservation, auditability, data minimization, and zero-trust principles by design.
