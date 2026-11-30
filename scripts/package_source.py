import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = (".env.example", ".gitignore", "AGENTS.md", "PLANS.md", "README.md", "requirements.in", "requirements.txt")
INCLUDE = {
    "submission": {".md", ".png", ".json"},
    "backend": {".py", ".sql"}, "data": {".gitkeep"}, "docs": {".md", ".png"},
    "evaluation": {".py", ".json"}, "frontend/public": {".svg"}, "frontend/src": {".ts", ".tsx", ".css"},
    "results": {".json"}, "scripts": {".py", ".ps1", ".cjs"}, "tests": {".py"},
}
FRONTEND_FILES = ("index.html", "package.json", "package-lock.json", "tsconfig.json", "vite.config.ts")


def package(output: Path):
    files = [ROOT / name for name in ROOT_FILES]
    files.extend(ROOT / "frontend" / name for name in FRONTEND_FILES)
    for directory, suffixes in INCLUDE.items():
        files.extend(path for path in (ROOT / directory).rglob("*")
                     if path.is_file() and not path.is_symlink()
                     and (path.suffix in suffixes or path.name in suffixes)
                     and not any(part.startswith(".") for part in path.relative_to(ROOT / directory).parts[:-1]))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(files):
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError(f"Caminho fora da árvore de código: {path.relative_to(ROOT)}")
            archive.write(path, path.relative_to(ROOT).as_posix())
    return len(files)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / ".tools/entrefio-source.zip")
    options = parser.parse_args()
    count = package(options.output)
    print(f"{count} arquivos; {options.output.stat().st_size} bytes; {options.output}")


if __name__ == "__main__":
    main()
