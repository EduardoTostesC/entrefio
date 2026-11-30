import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def test_cli_runs_without_frontend_and_exports_mcp_evidence(tmp_path):
    source = Path(__file__).resolve().parents[1] / "backend"
    shutil.copytree(source, tmp_path / "backend", ignore=shutil.ignore_patterns("__pycache__"))
    for command in (["tools"], ["investigate", "PED-0001", "Compare transporte e acesso."]):
        path = tmp_path / (command[0] + ".json")
        result = subprocess.run([sys.executable, "-m", "backend.cli", "--db", "local.sqlite",
                                 "--output", str(path), *command], cwd=tmp_path, check=True, capture_output=True,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8")
        assert json.loads(result.stdout) == json.loads(path.read_text(encoding="utf-8"))
    assert len(json.loads((tmp_path / "tools.json").read_bytes())["tools"]) == 8
    report = json.loads(path.read_bytes())
    assert report["mode"] == "determinístico offline" and report["provider_calls"] == 0
    refs = {call["evidence_id"] for call in report["calls"] if call["ok"]}
    assert report["category"] == "recebido_sem_processamento"
    assert refs and all(set(fact["evidence_ids"]) <= refs for fact in report["facts"])
