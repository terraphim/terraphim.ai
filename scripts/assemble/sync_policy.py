#!/usr/bin/env python3
"""Derive the RoleGraph corpus inside data/assemble/policy.json.

Authored keys (roles, *_map, weights, blocks, role_query, min_score,
max_blocks, default_*) are left untouched. This script refreshes the two
derived sections from content/roles/*.md:

- block_docs: block id -> {title, text, href, roles[]}. `text` is the
  union of that card's copy across every role page (distinct texts,
  first-seen order); `roles` lists the roles whose authored block list
  contains the id.
- role_meta: role slug -> {title, lead} — the role concept description
  indexed as a `role:<slug>` document.

Run after editing content/roles/*.md, then rebuild the WASM bundle and
re-copy the staged JSON:

    python3 scripts/assemble/sync_policy.py
    cp data/assemble/policy.json static/assemble/policy.json
"""
import json
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
POLICY = REPO / "data" / "assemble" / "policy.json"
ROLES_DIR = REPO / "content" / "roles"


def role_pages():
    """role slug -> parsed frontmatter, in file order (skips _index)."""
    pages = {}
    for md in sorted(ROLES_DIR.glob("*.md")):
        if md.name.startswith("_"):
            continue
        text = md.read_text(encoding="utf-8")
        if not text.startswith("+++"):
            raise SystemExit(f"{md}: missing TOML frontmatter")
        fm = tomllib.loads(text.split("+++", 2)[1])
        slug = fm["extra"]["role"]
        pages[slug] = fm
    return pages


def main():
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    pages = role_pages()

    missing = [r for r in policy["roles"] if r not in pages]
    if missing:
        raise SystemExit(f"policy roles without a content/roles page: {missing}")

    block_docs = {}
    role_meta = {}
    for slug in policy["roles"]:
        fm = pages[slug]
        role_meta[slug] = {"title": fm["title"], "lead": fm["extra"]["lead"]}
        for card in fm["extra"].get("cards", []):
            doc = block_docs.setdefault(
                card["id"],
                {"title": card["title"], "text": card["text"],
                 "href": card["href"], "roles": []},
            )
            # Union the per-role copy so the indexed document carries the
            # vocabulary of every variant it can appear in.
            if card["text"] not in doc["text"].split(" | "):
                doc["text"] += " | " + card["text"]
            doc["roles"].append(slug)

    orphan_blocks = [
        b for role, ids in policy["blocks"].items()
        for b in ids
        if b not in block_docs or role not in block_docs[b]["roles"]
    ]
    default_orphans = [b for b in policy["default_blocks"] if b not in block_docs]
    if orphan_blocks or default_orphans:
        raise SystemExit(
            f"policy blocks without cards: {orphan_blocks}; "
            f"default_blocks without cards: {default_orphans}"
        )

    policy["block_docs"] = {k: block_docs[k] for k in sorted(block_docs)}
    policy["role_meta"] = {r: role_meta[r] for r in policy["roles"]}
    POLICY.write_text(
        json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"policy: {len(block_docs)} block docs, {len(role_meta)} roles -> {POLICY}")
    print("now: cp data/assemble/policy.json static/assemble/policy.json")


if __name__ == "__main__":
    main()
