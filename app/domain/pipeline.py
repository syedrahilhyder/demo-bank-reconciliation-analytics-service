from dataclasses import dataclass
from datetime import datetime
from app.core.config import settings

@dataclass
class ReconContext:
    run_id: str
    started_at: datetime
    triggered_by: str

class FeaturePipeline:
    """Deliberately multi-step internal pipeline."""
    def normalize_amount(self, x: int) -> int:
        return int(x)

    def compute_delta(self, ledger_minor: int, payment_minor: int) -> int:
        return ledger_minor - payment_minor

    def classify_reason(self, delta: int) -> str:
        if delta == 0:
            return "MATCH"
        if abs(delta) <= settings.max_amount_diff_minor:
            return "ROUNDING"
        if abs(delta) <= 100:
            return "FEE_OR_TAX"
        return "UNKNOWN"

    def should_open_discrepancy(self, reason: str) -> bool:
        return reason != "MATCH"
