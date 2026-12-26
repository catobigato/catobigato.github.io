#!/usr/bin/env python3
"""Copy the app's UI strings this site uses into src/cbg/{en,zh,fr}.json, and
write the translated navbars (i18n/<locale>/docusaurus-theme-classic/navbar.json).

The homepage, navbar and footer are ports of catobigato.com, so their text comes
from the app's own i18n files (frontend/src/i18n/{en,zh,fr}.json) — the same
wording in every language, never re-translated here. Only the keys this site
already uses (the key set of src/cbg/en.json) are copied.

    python3 scripts/sync_app_strings.py [--app /path/to/catobigato.com]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CBG = REPO / "src" / "cbg"
DEFAULT_APP = Path("/home/whereq/git/catobigato.com")
LANGS = ("en", "zh", "fr")
LOCALES = {"zh-CN": "zh", "fr": "fr"}  # Docusaurus locale → language key


def pick(shape: object, source: object, path: str, lang: str, missing: list[str]) -> object:
    """Return `source` restricted to the keys present in `shape` (recursively)."""
    if isinstance(shape, dict):
        src = source if isinstance(source, dict) else {}
        return {k: pick(v, src.get(k), f"{path}.{k}" if path else k, lang, missing)
                for k, v in shape.items()}
    if source is None or isinstance(source, dict) != isinstance(shape, dict):
        missing.append(f"{lang}:{path}")
        return shape  # keep English rather than a hole
    return source


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", type=Path, default=DEFAULT_APP)
    args = ap.parse_args()

    shape = json.loads((CBG / "en.json").read_text(encoding="utf-8"))
    missing: list[str] = []
    for lang in LANGS:
        app = json.loads((args.app / "frontend/src/i18n" / f"{lang}.json").read_text(encoding="utf-8"))
        out = pick(shape, app, "", lang, missing)
        (CBG / f"{lang}.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {', '.join(f'src/cbg/{l}.json' for l in LANGS)}")
    if missing:
        print(f"{len(missing)} key(s) missing in the app, kept in English: {', '.join(missing[:20])}")
    write_navbars()


def lookup(tree: dict, key: str) -> object:
    node: object = tree
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def write_navbars() -> None:
    """The config's navbar labels are English (NAV_TREE + 'Books'). Docusaurus
    translates them per locale from navbar.json, keyed by the English label."""
    strings = {l: json.loads((CBG / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}
    site = json.loads((CBG / "site.json").read_text(encoding="utf-8"))
    keys = re.findall(r"nameKey: '([^']+)'", (CBG / "navTree.ts").read_text(encoding="utf-8"))
    for loc, lang in LOCALES.items():
        out = {"title": {"message": "CatoBigato", "description": "The title in the navbar"}}
        pairs = [(site["en"][k], site[lang][k]) for k in ("site.books", "site.blog")]
        pairs += [(lookup(strings["en"], k), lookup(strings[lang], k)) for k in keys]
        for en_label, label in pairs:
            if isinstance(en_label, str) and isinstance(label, str):
                out.setdefault(f"item.label.{en_label}", {
                    "message": label, "description": f"Navbar item with label {en_label}"})
        path = REPO / "i18n" / loc / "docusaurus-theme-classic" / "navbar.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(REPO)} ({len(out) - 1} labels)")


if __name__ == "__main__":
    main()
