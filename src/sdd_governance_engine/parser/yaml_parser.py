import json
from json import JSONDecodeError
from pathlib import Path
from typing import Any


class SpecParseError(ValueError):
    pass


def parse_spec(path: str | Path) -> dict[str, Any]:
    spec_path = Path(path)
    if not spec_path.exists():
        raise SpecParseError(
            f"Spec file not found: {spec_path}\n"
            "Check the path and run the command again with an existing .yaml, .yml or .json file."
        )

    text = spec_path.read_text(encoding="utf-8")
    suffix = spec_path.suffix.lower()

    if suffix == ".json":
        try:
            parsed = json.loads(text)
        except JSONDecodeError as exc:
            raise SpecParseError(
                f"Invalid JSON in {spec_path} at line {exc.lineno}, column {exc.colno}: {exc.msg}\n"
                "Fix the JSON syntax and run validation again."
            ) from exc
        return _ensure_mapping(parsed, spec_path)

    try:
        import yaml  # type: ignore
    except ModuleNotFoundError as exc:
        raise SpecParseError(
            "YAML support requires PyYAML. Install with: pip install -e ."
        ) from exc

    try:
        parsed = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        location = _yaml_error_location(exc)
        raise SpecParseError(
            f"Invalid YAML in {spec_path}{location}: {exc.__class__.__name__}\n"
            "Fix the YAML syntax and run validation again."
        ) from exc
    return _ensure_mapping(parsed, spec_path)


def _ensure_mapping(value: Any, path: Path) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise SpecParseError(
            f"Spec must be a mapping/object: {path}\n"
            "Use top-level key/value fields such as id, title, spec_type and contracts."
        )
    return value


def _yaml_error_location(exc: Exception) -> str:
    mark = getattr(exc, "problem_mark", None)
    if mark is None:
        return ""
    return f" at line {mark.line + 1}, column {mark.column + 1}"
