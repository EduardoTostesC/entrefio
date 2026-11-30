import argparse
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from package_source import ROOT, package


def commands(root, python, env, browser=False):
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm", path=env["PATH"])
    if not npm:
        raise SystemExit("Node.js e npm precisam estar no PATH.")
    for workdir, command in [
        (root, [python, "-m", "pip", "check"]),
        (root / "frontend", [npm, "ci"]),
        (root / "frontend", [npm, "run", "build"]),
        (root, [python, "-m", "pytest", "-q"]),
        (root, [python, "-m", "evaluation.run"]),
    ]:
        print(f"> {' '.join(map(str, command))}", flush=True)
        subprocess.run(command, check=True, cwd=workdir, env=env)
    if browser:
        browser_env = {**env, "ENTREFIO_VERIFY_PYTHON": str(python)}
        modules = ROOT / ".tools/node_modules"
        if modules.is_dir():
            browser_env["NODE_PATH"] = str(modules)
        subprocess.run([shutil.which("node", path=env["PATH"]), "scripts/browser-check.cjs"],
                       cwd=root, env=browser_env, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--isolated", action="store_true", help="Extrai o pacote e instala em uma pasta temporária.")
    parser.add_argument("--archive", type=Path, help="Valida este ZIP em instalação isolada.")
    parser.add_argument("--browser", action="store_true")
    args = parser.parse_args()
    env = {**os.environ, "ENTREFIO_OFFLINE": "1"}
    portable = ROOT / ".tools/node-v22.22.0-win-x64"
    if portable.is_dir():
        env["PATH"] = str(portable) + os.pathsep + env["PATH"]
    if not args.isolated and not args.archive:
        commands(ROOT, sys.executable, env, args.browser)
        return
    with TemporaryDirectory(prefix="entrefio-verify-") as directory:
        temp = Path(directory).resolve()
        archive = args.archive or temp / "source.zip"
        if not args.archive:
            package(archive)
        root = temp / "source"
        with ZipFile(archive) as bundle:
            bundle.extractall(root)
        env["ENTREFIO_DB"] = str(temp / "isolated.sqlite")
        environment = temp / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        python = str(environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
        subprocess.run([python, "-m", "pip", "install", "-r", "requirements.txt"], cwd=root, check=True, env=env)
        subprocess.run([python, "scripts/configure.py"], cwd=root, check=True, env=env)
        subprocess.run([python, "-c", """from fastapi.testclient import TestClient
from backend.api import app
with TestClient(app) as client:
    assert client.get('/api/dashboard').json()['metrics']['orders'] == 7
"""], cwd=root, check=True, env=env)
        commands(root, python, env, args.browser)
    print("Verificação isolada concluída. Os resultados do checkout principal foram preservados.")


if __name__ == "__main__":
    main()
