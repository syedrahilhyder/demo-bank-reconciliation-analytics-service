import logging
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from app.core.logging import configure_logging
from app.core.config import settings
from app.api.routes import router
from app.messaging.kafka import start_kafka, stop_kafka
from app.domain.recon_service import ReconService
from app.domain.scheduler import ReconScheduler

configure_logging()
log = logging.getLogger("main")

app = FastAPI(title=settings.app_name)

app.include_router(router)

@app.get("/health")
async def health():
    return {"ok": True, "service": settings.app_name}

@app.get("/metrics")
async def metrics():
    data = generate_latest()
    return PlainTextResponse(data.decode("utf-8"), media_type=CONTENT_TYPE_LATEST)

# services used by kafka callbacks
recon = ReconService()
scheduler = ReconScheduler()

async def on_kafka_message(topic: str, payload: dict):
    # Intentionally create branching logic and internal call edges.
    if topic == "demo-bank.payments.events":
        pid = payload.get("paymentId") or payload.get("id")
        if pid:
            # reconcile just this one payment id, triggered by kafka
            await recon.run_reconciliation([pid], triggered_by="KAFKA:payments")
    elif topic == "demo-bank.ledger.events":
        pid = payload.get("paymentId")
        if pid:
            await recon.run_reconciliation([pid], triggered_by="KAFKA:ledger")

@app.on_event("startup")
async def startup():
    log.info("startup", extra={"service": settings.app_name})
    scheduler.start()
    await start_kafka(on_kafka_message)

@app.on_event("shutdown")
async def shutdown():
    log.warning("shutdown")
    await stop_kafka()
