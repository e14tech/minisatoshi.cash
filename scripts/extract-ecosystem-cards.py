#!/usr/bin/env python3
"""Extract ecosystem cards from ecosystem.html into data/cards/<slug>.json.

This is a one-time migration helper. Card files do not store page order;
the build step sorts cards alphabetically by name.
"""

from __future__ import annotations

import html as html_lib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "ecosystem.html"
CARDS_DIR = ROOT / "data" / "cards"

CARD_SPLIT = re.compile(r'(?=<div class="col mb-4">)')
COMMENT_RE = re.compile(r"<!--(.*?)-->", re.S)
ATTR_RE = re.compile(r'([:@\w-]+)(?:="([^"]*)")?')


def decode_text(value: str) -> str:
    return html_lib.unescape(value).replace("\xa0", " ").strip()


def strip_tags(value: str) -> str:
    return decode_text(re.sub(r"<[^>]+>", "", value))


def slugify(name: str) -> str:
    slug = strip_tags(name).lower()
    slug = slug.replace("&", " and ")
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    return slug or "card"


def parse_attrs(tag: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for match in ATTR_RE.finditer(tag):
        key = match.group(1)
        if key.lower() in {"img", "a", "div", "button", "i"}:
            continue
        attrs[key] = html_lib.unescape(match.group(2) or "")
    return attrs


def first_tag(block: str, tag: str) -> str | None:
    match = re.search(rf"<{tag}\b[^>]*>", block, re.I)
    return match.group(0) if match else None


def inner_html(block: str, pattern: str) -> str | None:
    match = re.search(pattern, block, re.S)
    return match.group(1) if match else None


def extract_card(block: str, active: bool, inactive_reason: str | None = None) -> dict:
    card_tag = first_tag(block, "div")
    # The first div is the column; the card is the next opening div with class card.
    card_open = re.search(r'<div class="card"([^>]*)>', block)
    if not card_open:
        raise ValueError("Card wrapper not found")
    card_attrs = parse_attrs(card_open.group(0))
    tags = [part.strip() for part in card_attrs.get("data-header", "").split(",") if part.strip()]

    header_label = ""
    header_flex = False
    credit = None
    header_match = re.search(
        r'<div class="card-header([^"]*)">(.*?)</div>\s*<div class="card-body',
        block,
        re.S,
    )
    if not header_match:
        raise ValueError("Card header not found")
    header_class = header_match.group(1)
    header_inner = header_match.group(2)
    header_flex = "d-flex" in header_class
    label_match = re.search(r'<div class="fs-6">(.*?)</div>', header_inner, re.S)
    if label_match:
        header_label = decode_text(label_match.group(1))
    else:
        header_label = decode_text(header_inner)
    credit_match = re.search(
        r'<button class="btn btn-sm btn-outline-primary fs-7" disabled>(.*?)</button>',
        header_inner,
        re.S,
    )
    if credit_match:
        credit = decode_text(credit_match.group(1))

    img_tag = first_tag(block, "img")
    if not img_tag:
        raise ValueError("Card image not found")
    img_attrs = parse_attrs(img_tag)
    logo = {
        "alt": img_attrs.get("alt", ""),
        "width": int(img_attrs["width"]) if img_attrs.get("width") else None,
        "height": int(img_attrs["height"]) if img_attrs.get("height") else None,
        "className": img_attrs.get("class", ""),
        "loading": "lazy",
    }
    if img_attrs.get("src"):
        logo["src"] = img_attrs["src"]
    if img_attrs.get("id"):
        logo["id"] = img_attrs["id"]
    if img_attrs.get("data-src-light"):
        logo["srcLight"] = img_attrs["data-src-light"]
    if img_attrs.get("data-src-dark"):
        logo["srcDark"] = img_attrs["data-src-dark"]

    name_html = inner_html(block, r'<h4 class="([^"]*)">(.*?)</h4>')
    h4_match = re.search(r'<h4 class="([^"]*)">(.*?)</h4>', block, re.S)
    if not h4_match:
        raise ValueError("Card title not found")
    title_class = h4_match.group(1)
    name_inner = h4_match.group(2).strip()
    name = strip_tags(name_inner)

    desc_match = re.search(r'<p class="mb-0 fs-6">(.*?)</p>', block, re.S)
    description = None
    description_html = None
    if desc_match:
        raw_desc = desc_match.group(1).strip()
        if "<" in raw_desc:
            description_html = raw_desc
            description = strip_tags(raw_desc)
        else:
            description = decode_text(raw_desc)

    extra_html = None
    extra_match = re.search(
        r'(<div class="alert\b.*?</div>)',
        block,
        re.S,
    )
    if extra_match:
        extra_html = extra_match.group(1).strip()

    text_wrap_match = re.search(r'<div class="(flex-grow-1[^"]*)"', block)
    text_wrap_class = text_wrap_match.group(1) if text_wrap_match else "flex-grow-1"

    row_match = re.search(r'<div class="(d-flex flex-sm-row[^"]*)"', block)
    row_class = row_match.group(1) if row_match else "d-flex flex-sm-row flex-column justify-content-between p-md-1"

    primary = None
    primary_match = re.search(
        r'<a href="([^"]*)" class="(btn btn-lg btn-primary[^"]*)"([^>]*)>(.*?)</a>',
        block,
        re.S,
    )
    if primary_match:
        primary_attrs = parse_attrs(primary_match.group(0))
        inner = primary_match.group(4).strip()
        icon_match = re.search(r'<i class="([^"]+)"></i>', inner)
        primary = {
            "href": html_lib.unescape(primary_match.group(1)),
            "ariaLabel": primary_attrs.get("aria-label", "Primary link"),
            "className": primary_match.group(2),
        }
        if icon_match:
            primary["icon"] = icon_match.group(1)
        else:
            primary["label"] = decode_text(inner)

    links = []
    footer_match = re.search(r'<div class="card-footer">(.*?)</div>', block, re.S)
    if footer_match:
        for anchor in re.finditer(r"<a\b([^>]*)>(.*?)</a>", footer_match.group(1), re.S):
            attrs = parse_attrs("<a " + anchor.group(1) + ">")
            icon_match = re.search(r'<i class="([^"]+)"></i>', anchor.group(2))
            link = {
                "href": attrs.get("href", ""),
                "className": attrs.get("class", "fs-5r text-secondary me-2"),
            }
            if attrs.get("aria-label"):
                link["ariaLabel"] = attrs["aria-label"]
            if icon_match:
                link["icon"] = icon_match.group(1)
            links.append(link)

    card = {
        "id": "",
        "active": active,
        "name": name,
        "header": header_label,
        "tags": tags,
        "logo": logo,
        "titleClass": title_class,
        "textWrapClass": text_wrap_class,
        "rowClass": row_class,
        "headerFlex": header_flex,
    }
    if name_inner != name:
        card["nameHtml"] = name_inner
    if description is not None:
        card["description"] = description
    if description_html is not None:
        card["descriptionHtml"] = description_html
    if extra_html:
        card["extraHtml"] = extra_html
    if credit:
        card["credit"] = credit
    if primary:
        card["primary"] = primary
    if links:
        card["links"] = links
    if inactive_reason:
        card["inactiveReason"] = inactive_reason
    return card


def unique_id(base: str, used: set[str]) -> str:
    slug = base
    n = 2
    while slug in used:
        slug = f"{base}-{n}"
        n += 1
    used.add(slug)
    return slug


def extract_inactive_cards(container_html: str) -> list[tuple[str, str]]:
    inactive = []
    for match in COMMENT_RE.finditer(container_html):
        comment = match.group(1)
        if '<div class="card"' not in comment:
            continue
        reason = None
        if "SHUT UNTIL SITE COMES BACK ONLINE" in comment:
            reason = "Shut until site comes back online"
        blocks = [part for part in CARD_SPLIT.split(comment) if 'class="card"' in part]
        if not blocks and 'class="col mb-4"' in comment:
            blocks = [comment]
        for block in blocks:
            inactive.append((block, reason))
    return inactive


def main() -> int:
    html = HTML_PATH.read_text(encoding="utf-8")
    start = html.find('id="cardContainer"')
    end = html.find("</main>")
    if start < 0 or end < 0:
        print("Could not find card container", file=sys.stderr)
        return 1
    container = html[start:end]

    inactive_blocks = extract_inactive_cards(container)
    live_container = COMMENT_RE.sub("", container)
    live_blocks = [part for part in CARD_SPLIT.split(live_container) if 'class="card"' in part]

    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    for old in CARDS_DIR.glob("*.json"):
        old.unlink()

    used_ids: set[str] = set()
    written = 0

    def write_card(block: str, active: bool, reason: str | None = None) -> None:
        nonlocal written
        card = extract_card(block, active=active, inactive_reason=reason)
        card["id"] = unique_id(slugify(card["name"]), used_ids)
        path = CARDS_DIR / f"{card['id']}.json"
        path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written += 1

    for block in live_blocks:
        write_card(block, True)
    for block, reason in inactive_blocks:
        write_card(block, False, reason)

    print(f"Wrote {written} card files ({len(live_blocks)} active, {len(inactive_blocks)} inactive)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
