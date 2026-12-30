"""Write the API's OpenAPI schema for the web app's generated TypeScript types (`make openapi`)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.api.main import app  # noqa: E402

out = Path(__file__).resolve().parents[1] / "web" / "src" / "api" / "openapi.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(app.openapi(), indent=1) + "\n")
print(f"wrote {out}")
