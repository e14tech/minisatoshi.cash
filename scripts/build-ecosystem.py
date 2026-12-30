#!/usr/bin/env python3
"""Validate data/cards/*.json and compile data/ecosystem.json.

Cards are sorted alphabetically by name using a case-insensitive natural
sort. Card files do not contain ordering or grouping fields.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = ROOT / "data" / "cards"
OUTPUT_PATH = ROOT / "data" / "ecosystem.json"

REQUIRED_FIELDS = ("id", "name", "header", "tags", "logo")
FORBIDDEN_FIELDS = ("order", "group", "sort", "position")


def natural_key(name: str):
    parts = re.split(r"(\d+)", name.casefold())
    key = []
    for part in parts:
        if part.isdigit():
            key.append((0, int(part)))
        else:
            key.append((1, part))
    return key


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def validate_card(path: Path, card: dict, seen_ids: set[str]) -> None:
    if not isinstance(card, dict):
        fail(f"{path.name} must contain a JSON object")

    for field in FORBIDDEN_FIELDS:
        if field in card:
            fail(f"{path.name} must not include '{field}'; the build sorts cards by name")

    for field in REQUIRED_FIELDS:
        if field not in card:
            fail(f"{path.name} is missing required field '{field}'")

    card_id = card["id"]
    if not isinstance(card_id, str) or not card_id.strip():
        fail(f"{path.name} has an invalid id")
    if card_id != path.stem:
        fail(f"{path.name} id '{card_id}' must match the filename")
    if card_id in seen_ids:
        fail(f"duplicate card id '{card_id}'")
    seen_ids.add(card_id)

    if not isinstance(card["name"], str) or not card["name"].strip():
        fail(f"{path.name} has an invalid name")
    if not isinstance(card["header"], str) or not card["header"].strip():
        fail(f"{path.name} has an invalid header")
    if not isinstance(card["tags"], list) or not card["tags"] or not all(isinstance(tag, str) and tag.strip() for tag in card["tags"]):
        fail(f"{path.name} tags must be a non-empty list of strings")

    if "active" in card and not isinstance(card["active"], bool):
        fail(f"{path.name} active must be true or false")

    logo = card["logo"]
    if not isinstance(logo, dict):
        fail(f"{path.name} logo must be an object")
    src = logo.get("src") or logo.get("srcLight")
    if not src:
        fail(f"{path.name} logo needs src or srcLight")
    logo_path = ROOT / src.split("?")[0]
    if not logo_path.is_file():
        fail(f"{path.name} logo file not found: {src}")
    if logo.get("srcDark"):
        dark_path = ROOT / str(logo["srcDark"]).split("?")[0]
        if not dark_path.is_file():
            fail(f"{path.name} dark logo file not found: {logo['srcDark']}")
    for dim in ("width", "height"):
        if dim not in logo or not isinstance(logo[dim], int) or logo[dim] <= 0:
            fail(f"{path.name} logo.{dim} must be a positive integer")

    if "credit" in card and (not isinstance(card["credit"], str) or not card["credit"].strip()):
        fail(f"{path.name} credit must be a non-empty string")
    if "description" in card and not isinstance(card["description"], str):
        fail(f"{path.name} description must be a string")
    if "links" in card:
        if not isinstance(card["links"], list):
            fail(f"{path.name} links must be a list")
        for index, link in enumerate(card["links"]):
            if not isinstance(link, dict) or not link.get("href") or not link.get("icon"):
                fail(f"{path.name} links[{index}] needs href and icon")
    if "primary" in card:
        primary = card["primary"]
        if not isinstance(primary, dict) or not primary.get("href"):
            fail(f"{path.name} primary needs href")


def load_cards() -> list[dict]:
    if not CARDS_DIR.is_dir():
        fail(f"missing card directory: {CARDS_DIR}")
    paths = sorted(CARDS_DIR.glob("*.json"))
    if not paths:
        fail("no card JSON files found")

    cards = []
    seen_ids: set[str] = set()
    for path in paths:
        try:
            card = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"{path.name} is not valid JSON: {exc}")
        validate_card(path, card, seen_ids)
        cards.append(card)
    return cards


def compile_payload(cards: list[dict]) -> dict:
    ordered = sorted(cards, key=lambda card: (natural_key(card["name"]), card["id"]))
    return {"cards": ordered}


def main() -> int:
    check_only = "--check" in sys.argv
    cards = load_cards()
    payload = compile_payload(cards)
    rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"

    active_count = sum(1 for card in cards if card.get("active", True))
    inactive_count = len(cards) - active_count

    if check_only:
        if not OUTPUT_PATH.is_file():
            fail("data/ecosystem.json is missing; run python3 scripts/build-ecosystem.py")
        current = OUTPUT_PATH.read_text(encoding="utf-8")
        if current != rendered:
            fail("data/ecosystem.json is stale; run python3 scripts/build-ecosystem.py and commit the result")
        print(f"ecosystem.json is valid ({active_count} active, {inactive_count} inactive)")
        return 0

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(rendered, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH.relative_to(ROOT)} ({active_count} active, {inactive_count} inactive)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
