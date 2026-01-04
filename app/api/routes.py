from fastapi import APIRouter, BackgroundTasks, HTTPException
from app.api.schemas import RunRequest, ResolveRequest
from app.domain.recon_service import ReconService
from app.domain.repositories import ReconRunRepository, DiscrepancyRepository

router = APIRouter()
recon = ReconService()
runs = ReconRunRepository()
disc = DiscrepancyRepository()

@router.post("/recon/run")
async def run(req: RunRequest):
    return await recon.run_reconciliation(req.paymentIds, triggered_by=req.triggeredBy or "API")

@router.post("/recon/run-async")
async def run_async(req: RunRequest, bg: BackgroundTasks):
    async def _job():
        await recon.run_reconciliation(req.paymentIds, triggered_by=req.triggeredBy or "API-ASYNC")
    bg.add_task(_job)
    return {"accepted": True}

@router.get("/recon/runs")
async def list_runs():
    return await runs.list_recent()

@router.get("/recon/runs/{run_id}")
async def get_run(run_id: str):
    doc = await runs.get(run_id)
    if not doc:
        raise HTTPException(status_code=404, detail="run not found")
    return doc

@router.get("/recon/discrepancies")
async def list_discrepancies(runId: str | None = None, status: str | None = None):
    return await disc.list(run_id=runId, status=status)

@router.post("/recon/discrepancies/{disc_id}/resolve")
async def resolve(disc_id: str, req: ResolveRequest):
    doc = await disc.get(disc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="discrepancy not found")
    await disc.resolve(disc_id, resolved_by=req.resolvedBy, notes=req.notes)
    return {"id": disc_id, "status": "RESOLVED"}
