import logging
import uuid
from datetime import datetime
from app.core.metrics import RECON_RUNS, RECON_DURATION, DISCREPANCIES
from app.domain.repositories import ReconRunRepository, DiscrepancyRepository
from app.domain.clients import LedgerClient, PaymentsClient, ReportingClient
from app.domain.pipeline import FeaturePipeline, ReconContext
from app.infra.lock import DistributedLock
from app.messaging.kafka import publish

log = logging.getLogger("recon")

class ReconService:
    def __init__(self):
        self.runs = ReconRunRepository()
        self.disc = DiscrepancyRepository()
        self.ledger = LedgerClient()
        self.payments = PaymentsClient()
        self.reporting = ReportingClient()
        self.pipeline = FeaturePipeline()
        self.lock = DistributedLock()

    async def run_reconciliation(self, payment_ids: list[str], triggered_by: str = "API") -> dict:
        run_id = f"RECON-{uuid.uuid4()}"
        ctx = ReconContext(run_id=run_id, started_at=datetime.utcnow(), triggered_by=triggered_by)

        got = await self.lock.try_lock("recon-run", 60_000)
        if not got:
            return {"runId": run_id, "status": "SKIPPED", "reason": "another run is in progress"}

        await self.runs.insert({
            "run_id": ctx.run_id,
            "started_at": ctx.started_at,
            "status": "RUNNING",
            "triggered_by": ctx.triggered_by,
            "summary": {}
        })

        with RECON_DURATION.time():
            try:
                summary = await self._execute(ctx, payment_ids)
                await self.runs.update(ctx.run_id, {"status": "SUCCESS", "finished_at": datetime.utcnow(), "summary": summary})
                RECON_RUNS.labels("SUCCESS").inc()

                # publish summary to kafka
                await publish("demo-bank.reporting.events", key=ctx.run_id, payload={"type": "RECON_SUMMARY", "runId": ctx.run_id, **summary})
                return {"runId": ctx.run_id, "status": "SUCCESS", "summary": summary}
            except Exception as e:
                log.warning("recon.failed", extra={"err": str(e), "runId": ctx.run_id})
                await self.runs.update(ctx.run_id, {"status": "FAILED", "finished_at": datetime.utcnow(), "summary": {"error": str(e)}})
                RECON_RUNS.labels("FAILED").inc()
                return {"runId": ctx.run_id, "status": "FAILED", "error": str(e)}
            finally:
                await self.lock.unlock("recon-run")

    async def _execute(self, ctx: ReconContext, payment_ids: list[str]) -> dict:
        discrepancies: list[dict] = []
        processed = 0
        opened = 0

        for pid in payment_ids:
            processed += 1

            ledger_entries = await self.ledger.entries_for_payment(pid)
            ledger_total = sum(self.pipeline.normalize_amount(int(e.get("amountMinor", 0))) for e in ledger_entries)

            # demo payment fetch (can be None)
            p = await self.payments.get_payment_if_exists(pid)
            payment_amount = int(p.get("amountMinor")) if isinstance(p, dict) and p.get("amountMinor") else 0
            currency = (p.get("currency") if isinstance(p, dict) else None) or "AED"

            delta = self.pipeline.compute_delta(ledger_total, payment_amount)
            reason = self.pipeline.classify_reason(delta)

            if self.pipeline.should_open_discrepancy(reason):
                opened += 1
                DISCREPANCIES.labels(reason).inc()
                discrepancies.append({
                    "id": f"DISC-{uuid.uuid4()}",
                    "run_id": ctx.run_id,
                    "payment_id": pid,
                    "ledger_amount_minor": ledger_total,
                    "payment_amount_minor": payment_amount,
                    "currency": currency,
                    "delta_minor": delta,
                    "reason": reason,
                    "status": "OPEN",
                    "created_at": datetime.utcnow()
                })

        await self.disc.insert_many(discrepancies)

        summary = {"processed": processed, "openedDiscrepancies": opened, "runId": ctx.run_id}
        # external call edge (may fail if endpoint not present)
        try:
            await self.reporting.push_summary(summary)
        except Exception:
            pass
        return summary
