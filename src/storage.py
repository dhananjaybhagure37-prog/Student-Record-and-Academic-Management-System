"""JSON file handling and persistent data storage utilities."""

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


DEFAULT_METADATA = {
    "system_name": "Student Record and Academic Management System",
    "assignment": "6615",
    "academic_term": "Fall 2026",
    "subjects": [
        "Mathematics",
        "Programming",
        "Data Structures",
        "Database Systems",
        "Operating Systems",
    ],
}


def ensure_data_file(file_path: str | Path) -> Path:
    """Ensure the target JSON file and parent directory exist."""
    path = Path(file_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            initial_payload = {"metadata": DEFAULT_METADATA, "students": []}
            with path.open("w", encoding="utf-8") as handle:
                json.dump(initial_payload, handle, indent=2)
    except OSError as exc:
        raise RuntimeError(f"Unable to initialize data file '{path}': {exc}") from exc
    return path


def load_dataset(file_path: str | Path) -> dict[str, Any]:
    """Load the full JSON payload containing metadata and student records.

    Handles missing files, malformed JSON (creating a timestamped backup),
    and invalid schema structures safely.
    """
    path = ensure_data_file(file_path)
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        ensure_data_file(path)
        return {"metadata": dict(DEFAULT_METADATA), "students": []}
    except json.JSONDecodeError as exc:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        corrupt_backup = path.with_name(f"{path.stem}.corrupted_{timestamp}.bak")
        shutil.copy2(path, corrupt_backup)
        raise ValueError(
            f"Corrupted JSON in '{path}' (line {exc.lineno}, col {exc.colno}). "
            f"Backup saved to '{corrupt_backup.name}'."
        ) from exc
    except OSError as exc:
        raise RuntimeError(f"Error reading file '{path}': {exc}") from exc

    if not isinstance(data, dict) or "students" not in data or not isinstance(data["students"], list):
        raise ValueError(f"Invalid dataset schema in '{path}': expected JSON object with a 'students' list.")

    metadata = data.get("metadata", dict(DEFAULT_METADATA))
    return {"metadata": metadata, "students": data["students"]}


def load_students(file_path: str | Path) -> list[dict[str, Any]]:
    """Load and return only the list of student dictionaries from JSON."""
    return load_dataset(file_path)["students"]


def save_students(
    file_path: str | Path,
    students: list[dict[str, Any]],
    metadata: dict[str, Any] | None = None,
    create_backup: bool = True,
) -> Path:
    """Persist student records to JSON safely using atomic replacement."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    existing_metadata = dict(DEFAULT_METADATA)
    if metadata:
        existing_metadata.update(metadata)
    elif path.exists():
        try:
            with path.open("r", encoding="utf-8") as handle:
                current = json.load(handle)
            if isinstance(current, dict) and isinstance(current.get("metadata"), dict):
                existing_metadata = current["metadata"]
        except (json.JSONDecodeError, OSError):
            pass

    existing_metadata["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload = {
        "metadata": existing_metadata,
        "students": students,
    }

    temp_path = path.with_suffix(".json.tmp")
    try:
        if create_backup and path.exists():
            backup_path = path.with_suffix(".json.bak")
            shutil.copy2(path, backup_path)

        with temp_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)

        os.replace(temp_path, path)
    except OSError as exc:
        if temp_path.exists():
            temp_path.unlink(missing_ok=True)
        raise RuntimeError(f"Failed to save student records to '{path}': {exc}") from exc

    return path


def export_text_report(report_path: str | Path, content: str) -> Path:
    """Write a formatted text report to disk safely."""
    path = Path(report_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            handle.write(content)
    except OSError as exc:
        raise RuntimeError(f"Failed to export report to '{path}': {exc}") from exc
    return path
