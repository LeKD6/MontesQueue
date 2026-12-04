#!/usr/bin/env python3
"""Validate the minimum structure of an annotation instrument specification."""

from __future__ import annotations

import json
import sys
from pathlib import Path


REQUIRED_TOP_LEVEL = {
    "schema_version",
    "project",
    "documents",
    "workflow",
    "fields",
    "evidence_rules",
    "validation_rules",
    "exports",
    "privacy",
    "acceptance",
    "open_questions",
}

REQUIRED_PROJECT = {"id", "name", "construct", "intended_use"}
REQUIRED_WORKFLOW = {
    "production_strategy",
    "coder_roles",
    "adjudication_rule",
    "assistance_modes",
}
ALLOWED_MODES = {"manual", "blind", "upfront", "commit_then_reveal"}


def unresolved(value: object) -> bool:
    return isinstance(value, str) and (not value.strip() or value == "TODO")


def validate(spec: dict[str, object]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_TOP_LEVEL - spec.keys()
    if missing:
        errors.append(f"Missing top-level keys: {', '.join(sorted(missing))}")

    project = spec.get("project")
    if not isinstance(project, dict):
        errors.append("project must be an object")
    else:
        missing_project = REQUIRED_PROJECT - project.keys()
        if missing_project:
            errors.append(
                f"Missing project keys: {', '.join(sorted(missing_project))}"
            )
        for key in REQUIRED_PROJECT:
            if key in project and unresolved(project[key]):
                errors.append(f"project.{key} remains unresolved")

    workflow = spec.get("workflow")
    if not isinstance(workflow, dict):
        errors.append("workflow must be an object")
    else:
        missing_workflow = REQUIRED_WORKFLOW - workflow.keys()
        if missing_workflow:
            errors.append(
                f"Missing workflow keys: {', '.join(sorted(missing_workflow))}"
            )
        modes = workflow.get("assistance_modes", [])
        if not isinstance(modes, list) or not modes:
            errors.append("workflow.assistance_modes must be a non-empty list")
        elif invalid := sorted(set(modes) - ALLOWED_MODES):
            errors.append(f"Unsupported assistance modes: {', '.join(invalid)}")

    fields = spec.get("fields")
    if not isinstance(fields, list) or not fields:
        errors.append("fields must contain at least one annotation field")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_spec.py path/to/instrument-spec.json", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"Specification not found: {path}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        return 2

    errors = validate(spec)
    if errors:
        print("Specification validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Specification valid: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
