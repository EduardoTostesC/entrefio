from pathlib import Path
from secrets import token_urlsafe


root = Path(__file__).resolve().parents[1]
destination = root / ".env"
if not destination.exists():
    template = (root / ".env.example").read_text(encoding="utf-8")
    destination.write_text(
        template.replace("ENTREFIO_OPERATOR_KEY=\n", f"ENTREFIO_OPERATOR_KEY={token_urlsafe(24)}\n"),
        encoding="utf-8",
    )
    print("Configuração local gerada em .env.")
