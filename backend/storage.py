import json
from pathlib import Path

from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError

from backend.config import get_settings
from backend.models import AnalysisResult


class AnalysisStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.file_path = self.settings.storage_dir / "analyses.json"
        self._collection = None
        try:
            client = MongoClient(self.settings.mongodb_uri, serverSelectionTimeoutMS=600)
            client.admin.command("ping")
            self._collection = client[self.settings.mongodb_db]["analyses"]
        except (PyMongoError, ServerSelectionTimeoutError):
            self._collection = None

    def save(self, result: AnalysisResult) -> None:
        payload = result.model_dump(mode="json")
        if self._collection is not None:
            self._collection.replace_one({"id": result.id}, payload, upsert=True)
            return
        records = self._read_file()
        records[result.id] = payload
        self.file_path.write_text(json.dumps(records, indent=2), encoding="utf-8")

    def get(self, analysis_id: str) -> AnalysisResult | None:
        if self._collection is not None:
            payload = self._collection.find_one({"id": analysis_id}, {"_id": 0})
            return AnalysisResult.model_validate(payload) if payload else None
        payload = self._read_file().get(analysis_id)
        return AnalysisResult.model_validate(payload) if payload else None

    def list(self) -> list[AnalysisResult]:
        if self._collection is not None:
            return [AnalysisResult.model_validate(item) for item in self._collection.find({}, {"_id": 0}).sort("created_at", -1)]
        return [AnalysisResult.model_validate(item) for item in self._read_file().values()]

    def _read_file(self) -> dict:
        if not self.file_path.exists():
            return {}
        return json.loads(self.file_path.read_text(encoding="utf-8"))
