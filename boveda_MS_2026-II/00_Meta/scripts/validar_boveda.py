#!/usr/bin/env python3
"""Valida integridad de la bóveda Obsidian M&S 2026-II (wikilinks, huérfanas, frontmatter y grados)."""

import os
import re
import sys
from collections import defaultdict

VAULT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


def strip_code_and_math(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    return text


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    fm = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def main() -> int:
    notes = {}
    for root, dirs, files in os.walk(VAULT_DIR):
        dirs[:] = [d for d in dirs if d not in ("00_Meta", ".venv", ".obsidian", ".git")]
        for f in files:
            if f.endswith(".md"):
                stem = f[:-3]
                rel = os.path.relpath(os.path.join(root, f), VAULT_DIR)
                notes[stem] = {
                    "path": os.path.join(root, f),
                    "rel": rel,
                    "folder": rel.split(os.sep)[0] if os.sep in rel else "Raíz",
                }

    broken = []
    no_fm = []
    no_cat = []
    adj = defaultdict(set)
    out_links = defaultdict(list)

    for stem, info in sorted(notes.items()):
        with open(info["path"], "r", encoding="utf-8") as fh:
            text = fh.read()
        fm = parse_frontmatter(text)
        if stem != "🏠 Inicio":
            if not fm:
                no_fm.append(info["rel"])
            elif "categoria" not in fm:
                no_cat.append(info["rel"])

        clean = strip_code_and_math(text)
        for m in WIKILINK_RE.finditer(clean):
            raw = m.group(1)
            target = raw.split("|", 1)[0].split("#", 1)[0].strip()
            if not target or target.endswith(".png") or target.endswith(".svg") or target.endswith(".pdf"):
                continue
            if target not in notes:
                broken.append((info["rel"], target))
            elif target != stem:
                adj[stem].add(target)
                adj[target].add(stem)
                out_links[stem].append(target)

    orphans = [notes[s]["rel"] for s in sorted(notes) if len(adj[s]) == 0]
    edges_count = sum(len(v) for v in adj.values()) // 2

    print(f"Total notas (excluyendo 00_Meta): {len(notes)}")
    print(f"Total aristas no dirigidas únicas: {edges_count}")
    print(f"Enlaces rotos: {len(broken)}")
    for src, tgt in broken:
        print(f"  ROTO: {src} -> [[{tgt}]]")
    print(f"Notas huérfanas (grado 0): {len(orphans)}")
    for o in orphans:
        print(f"  HUERFANA: {o}")
    print(f"Sin frontmatter (excl. Inicio): {len(no_fm)}")
    for f in no_fm:
        print(f"  SIN FM: {f}")
    print(f"Sin categoria en frontmatter: {len(no_cat)}")
    for f in no_cat:
        print(f"  SIN CAT: {f}")

    by_cat = defaultdict(int)
    for info in notes.values():
        by_cat[info["folder"]] += 1
    print("\nNotas por carpeta:")
    for k in sorted(by_cat):
        print(f"  {k}: {by_cat[k]}")

    top_hubs = sorted(((len(adj[s]), s) for s in notes), reverse=True)[:15]
    print("\nTop 15 hubs (por grado):")
    for deg, s in top_hubs:
        print(f"  {deg:3d}  {s}")

    return 1 if (broken or orphans or no_fm or no_cat) else 0


if __name__ == "__main__":
    sys.exit(main())
