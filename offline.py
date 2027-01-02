"""What the installed app saves on the phone so the guide works without internet."""

import hashlib
from pathlib import Path
from typing import Any

from flask import url_for

from exercises import EXERCISES, plan_entries, searchable_names, workout_slug

ROOT = Path(__file__).parent
STATIC_FILES = (
    "gym.css",
    "gym.js",
    "workout.js",
    "visits.js",
    "install.js",
    "manifest.json",
    "fonts/dm-sans.woff2",
    "fonts/manrope.woff2",
    "icons/icon.svg",
    "icons/icon-180.png",
    "icons/icon-192.png",
    "icons/icon-512.png",
)


def app_version() -> str:
    """Changes whenever the app's files change, which tells phones to save a fresh copy."""
    files = [*ROOT.glob("*.py"), *(ROOT / "static").rglob("*"), *(ROOT / "templates").rglob("*")]
    digest = hashlib.sha256()
    for path in sorted(files):
        if path.is_file() and not path.name.startswith("test"):
            digest.update(path.relative_to(ROOT).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()[:12]


def saved_pages() -> dict[str, str]:
    """Page addresses by exercise id. An exercise in two workouts also has a page for the second."""
    pages = {}
    for exercise in EXERCISES:
        pages[exercise["id"]] = url_for("gym", exercise=exercise["name"])
        for entry in plan_entries(exercise["id"])[1:]:
            slug = workout_slug(entry["workout"])
            pages[f"{exercise['id']}/{slug}"] = url_for("gym", exercise=exercise["name"], workout=slug)
    return pages


def offline_settings() -> dict[str, Any]:
    return {
        "version": app_version(),
        "home": url_for("gym"),
        "fallback": url_for("offline_page"),
        "pages": saved_pages(),
        "files": [url_for("static", filename=name) for name in STATIC_FILES],
        # Lets a search work offline: every name and nickname, and the exercise it means.
        "names": {name: exercise["id"] for exercise in EXERCISES for name in sorted(searchable_names(exercise))},
    }
