from app.infra.mongo import mongo_db

class ReconRunRepository:
    def __init__(self):
        self._col = mongo_db()["recon_runs"]

    async def insert(self, doc: dict):
        await self._col.insert_one(doc)

    async def update(self, run_id: str, patch: dict):
        await self._col.update_one({"run_id": run_id}, {"$set": patch})

    async def get(self, run_id: str) -> dict | None:
        return await self._col.find_one({"run_id": run_id}, {"_id": 0})

    async def list_recent(self, limit: int = 50) -> list[dict]:
        cur = self._col.find({}, {"_id": 0}).sort("started_at", -1).limit(limit)
        return [d async for d in cur]

class DiscrepancyRepository:
    def __init__(self):
        self._col = mongo_db()["discrepancies"]

    async def insert_many(self, docs: list[dict]):
        if docs:
            await self._col.insert_many(docs, ordered=False)

    async def list(self, run_id: str | None = None, status: str | None = None, limit: int = 100) -> list[dict]:
        q: dict = {}
        if run_id: q["run_id"] = run_id
        if status: q["status"] = status
        cur = self._col.find(q, {"_id": 0}).sort("created_at", -1).limit(limit)
        return [d async for d in cur]

    async def resolve(self, disc_id: str, resolved_by: str, notes: str | None):
        patch = {"status": "RESOLVED", "resolved_by": resolved_by, "resolved_at": __import__("datetime").datetime.utcnow(), "notes": notes}
        await self._col.update_one({"id": disc_id}, {"$set": patch})

    async def get(self, disc_id: str) -> dict | None:
        return await self._col.find_one({"id": disc_id}, {"_id": 0})
