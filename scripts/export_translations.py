"""Write the Spanish translations of each page as JSON next to the built Spanish site.

The "Sugerir corrección" button (_static/suggest.js) loads _translations/<page>.json to find
which translation entry a clicked paragraph comes from, so a suggestion can name the exact
English original.

Usage: python scripts/export_translations.py es _build/html/es
"""

import glob
import json
import os
import re
import sys

import polib

LANG = sys.argv[1] if len(sys.argv) > 1 else "es"
OUT = os.path.join(sys.argv[2] if len(sys.argv) > 2 else f"_build/html/{LANG}", "_translations")


def plain(text):
    """Roughly what the reader sees once MyST markup is rendered (used only for matching)."""
    text = re.sub(r"\{[\w:.+-]+\}`[^`]*`", " ", text)          # roles: citations, refs
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)     # links / images -> their text
    text = re.sub(r"<[^>]+>", " ", text)                        # HTML tags
    text = re.sub(r"\$[^$]*\$", " ", text)                      # math
    return re.sub(r"[`*_#]", "", text)


os.makedirs(OUT, exist_ok=True)
for path in sorted(glob.glob(f"locale/{LANG}/LC_MESSAGES/*.po")):
    page = os.path.splitext(os.path.basename(path))[0]
    entries = [
        {"en": e.msgid, "es": e.msgstr, "plain": plain(e.msgstr)}
        for e in polib.pofile(path)
        if not e.obsolete and e.msgid and e.msgstr and "fuzzy" not in e.flags
    ]
    with open(os.path.join(OUT, page + ".json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False)
    print(f"{page}: {len(entries)} entries")
