import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.domain.recon_service import ReconService

log = logging.getLogger("scheduler")

class ReconScheduler:
    def __init__(self):
        self.s = AsyncIOScheduler()
        self.recon = ReconService()

    def start(self):
        # run every minute in demo (creates periodic background edges)
        self.s.add_job(self._tick, "interval", seconds=60, id="recon_tick", replace_existing=True)
        self.s.start()
        log.info("scheduler.started")

    async def _tick(self):
        # demo uses fake payment ids; in real world we would query recent payments
        payment_ids = [f"PAY-{i:03d}" for i in range(1, 6)]
        await self.recon.run_reconciliation(payment_ids, triggered_by="SCHEDULER")
