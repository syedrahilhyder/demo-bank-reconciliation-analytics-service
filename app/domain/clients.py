from app.core.config import settings
from app.infra.http_client import get_json, post_json

class AccountClient:
    async def get_account(self, account_id: str) -> dict:
        return await get_json(f"{settings.account_base_url}/accounts/{account_id}")

class LedgerClient:
    async def entries_for_payment(self, payment_id: str) -> list[dict]:
        # demo: ledger-service has query by paymentId in v2
        return await get_json(f"{settings.ledger_base_url}/ledger/entries", params={"paymentId": payment_id})

class PaymentsClient:
    async def get_payment_if_exists(self, payment_id: str) -> dict | None:
        # demo: payments-service might not expose GET; keep this stub for SenfoAI gap analysis
        return None

    async def force_finalize(self, payment_id: str) -> dict:
        return await post_json(f"{settings.payments_base_url}/payments/{payment_id}/force-finalize", {})

class ReportingClient:
    async def push_summary(self, summary: dict) -> dict:
        # demo endpoint might not exist; keep as external call edge
        return await post_json(f"{settings.reporting_base_url}/reports/recon-summary", summary)
