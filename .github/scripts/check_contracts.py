"""CI check of the shared contracts (contracts/schemas, contracts/events).

Every *.json file must parse, be a valid JSON Schema for the draft it names in "$schema", and every example it carries
("examples") must satisfy it. A broken schema or an example that no longer matches its schema fails the build, so the
contract both services read cannot drift unnoticed.

    python .github/scripts/check_contracts.py            (needs: pip install jsonschema)
"""

import json
import sys
from pathlib import Path

from jsonschema import validators

ROOT = Path(__file__).resolve().parents[2] / "contracts"


def check(path: Path) -> list[str]:
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"not JSON: {error}"]
    if not isinstance(schema, dict) or "$schema" not in schema:
        return ['no "$schema": say which JSON Schema draft the file follows']
    validator = validators.validator_for(schema)
    problems = [f"invalid schema: {e.message} at {'/'.join(map(str, e.absolute_path)) or 'root'}"
                for e in validator(validator.META_SCHEMA).iter_errors(schema)]
    if problems:
        return problems
    for i, example in enumerate(schema.get("examples", [])):
        problems += [f"examples[{i}]: {e.message} at {'/'.join(map(str, e.absolute_path)) or 'root'}"
                     for e in validator(schema).iter_errors(example)]
    return problems


def main() -> int:
    files = sorted(p for folder in ("schemas", "events") for p in (ROOT / folder).rglob("*.json"))
    failed = 0
    for path in files:
        problems = check(path)
        name = path.relative_to(ROOT.parent).as_posix()
        print(("FAIL " if problems else "ok   ") + name)
        for problem in problems:
            print("     " + problem)
        failed += bool(problems)
    print(f"{len(files)} contract file(s), {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
