"""Contabilização local das requisições gratuitas, compartilhada entre processos."""
import sqlite3
from contextlib import closing
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from time import time

ENDPOINT = "https://openrouter.ai/api/v1"
PRIMARY = "baidu/ernie-5.5-flash-preview:free"
MODELS = {PRIMARY, "inclusionai/ling-3.2-flash:free", "openrouter/free"}
LEDGER = Path(__file__).resolve().parents[1] / "data/openrouter-budget.sqlite"


class RequestBudget:
    def __init__(self, path=LEDGER, limit=10):
        self.path = path
        self.limit = limit

    def reserve(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS attempts (at REAL, resume REAL DEFAULT 0)")
            used, resume = db.execute("SELECT count(*), coalesce(max(resume),0) FROM attempts").fetchone()
            if used >= self.limit:
                raise ValueError("Orçamento local de requisições esgotado.")
            if time() < resume:
                raise ValueError("Intervalo Retry-After do provedor ainda vigente.")
            db.execute("INSERT INTO attempts(at) VALUES (?)", (time(),))

    def defer(self, header):
        try:
            delay = max(0, int(header))
        except (TypeError, ValueError):
            try:
                delay = max(0, parsedate_to_datetime(header).astimezone(timezone.utc).timestamp() - time())
            except (TypeError, ValueError, OverflowError):
                delay = 60
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE attempts SET resume=max(resume,?) WHERE rowid=(SELECT max(rowid) FROM attempts)",
                       (time() + delay,))
