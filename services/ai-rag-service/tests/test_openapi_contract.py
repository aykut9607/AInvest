"""contracts/openapi/ai-rag-service.yaml is the service's API as the code describes it (FastAPI), like Portfolio's.

An endpoint or a field that changes without the contract file failing here would change the contract silently.
After an intended change regenerate it and review the diff like any other change:

    $env:OPENAPI_WRITE = "1"; .\\venv\\Scripts\\python.exe -m pytest tests/test_openapi_contract.py; Remove-Item Env:OPENAPI_WRITE

The file is JSON (sorted keys) under two comment lines; JSON is valid YAML, so no YAML library is needed.
"""

import json
import os
from pathlib import Path

from main import app

CONTRACT = Path(__file__).resolve().parents[3] / "contracts" / "openapi" / "ai-rag-service.yaml"
HEADER = (
    "# Generated from the code (FastAPI) by tests/test_openapi_contract.py; do not edit by hand.\n"
    "# Regenerate: cd services/ai-rag-service; $env:OPENAPI_WRITE = \"1\"; .\\venv\\Scripts\\python.exe -m pytest "
    "tests/test_openapi_contract.py\n"
)


def _document() -> str:
    return HEADER + json.dumps(app.openapi(), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def test_the_contract_file_is_the_api_of_the_code():
    generated = _document()
    if os.getenv("OPENAPI_WRITE") == "1":
        CONTRACT.write_text(generated, encoding="utf-8", newline="\n")
        return
    saved = CONTRACT.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert saved == generated, (
        "contracts/openapi/ai-rag-service.yaml is not the API of the code. If the change is intended, "
        "regenerate it with OPENAPI_WRITE=1 (see this file's docstring)"
    )
