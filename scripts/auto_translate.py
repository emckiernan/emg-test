"""Fill missing Spanish translations in locale/<lang>/LC_MESSAGES/*.po with machine translation.

Run after:
    sphinx-build -b gettext . _build/gettext
    sphinx-intl update -p _build/gettext -l es

What it touches:
  * entries with an empty msgstr (new paragraphs)
  * entries marked "fuzzy" (the English paragraph changed since it was translated)

What it never touches:
  * entries that already have a non-fuzzy translation (human edits are kept)
  * entries marked "reviewed" (accepted corrections): if their English changes, the reviewed
    Spanish is kept and a "please re-check" comment is added instead of re-translating
  * entries that look like code, notebook output or metadata (left in English)

Every machine-translated entry gets the translator comment "auto-translated: please review".
Delete that comment line once a person has checked the translation.

MyST markup ({cite}`...`, {numref}`...`, `code`, $math$, link URLs, HTML tags) is replaced by
placeholders before translation and restored afterwards. If any placeholder is lost, the entry
is left untranslated (the English text shows) rather than publishing broken markup.

Translator: DeepL if the DEEPL_API_KEY environment variable is set, otherwise Google Translate
(free endpoint, via deep-translator).
"""

import glob
import os
import re
import sys
import time

import polib

LANG = sys.argv[1] if len(sys.argv) > 1 else "es"
PO_GLOB = f"locale/{LANG}/LC_MESSAGES/*.po"
MARK = "auto-translated: please review"
REVIEWED = "reviewed"  # translator comment written when a suggested correction is accepted
RECHECK = "English changed since review: please re-check"
MAX_FAILURE_STREAK = 10  # give up early if the translation service is refusing us

# --- what to protect from the translator -------------------------------------------------
PROTECT = re.compile(
    "|".join(
        [
            r"\{[\w:.+-]+\}`[^`]*`",          # MyST roles: {cite:p}`a, b`, {numref}`Figure %s <x>`, {sup}`o`
            r"``[^`]+``|`[^`]+`",             # inline code
            r"\$\$.+?\$\$|\$[^$\n]+?\$",      # math
            r"<https?://[^>\s]+>",            # autolinks
            r"\]\([^)\s]*(?:\s+\"[^\"]*\")?\)",  # markdown link target  ](url "title")
            r"https?://[^\s)>\]]+",           # bare URLs
            r"</?[a-zA-Z][^<>]*>",            # HTML tags
            r"\{\{[^}]*\}\}",                 # substitutions
            r"%s|%\([a-z_]+\)s",              # format specifiers
        ]
    ),
    re.S,
)
TOKEN = "XQX{}XQX"
TOKEN_RE = re.compile(r"XQX\s*(\d+)\s*XQX", re.I)


def mask(text):
    saved = []

    def repl(m):
        saved.append(m.group(0))
        return TOKEN.format(len(saved) - 1)

    return PROTECT.sub(repl, text), saved


def unmask(text, saved):
    found = [int(i) for i in TOKEN_RE.findall(text)]
    if sorted(found) != list(range(len(saved))):
        return None  # a placeholder was lost or duplicated
    return TOKEN_RE.sub(lambda m: saved[int(m.group(1))], text)


# --- what not to translate at all ---------------------------------------------------------
CODE_START = re.compile(
    r"^\s*(import |from \S+ import |#|%|def |class |for |if |print\(|plt\.|np\.|<Figure |"
    r"Requirement already satisfied|\w+\s*=[^=])"
)


def should_skip(msgid):
    s = msgid.strip()
    if not s:
        return True
    if "\n" in s:                                    # code cells and outputs keep line breaks; prose does not
        return True
    if CODE_START.match(s):
        return True
    if re.match(r"[a-z][A-Za-z_]*: ", s) and len(re.findall(r"(?:^|\s)[a-z][A-Za-z_]*: ", s)) >= 3:
        return True                                  # YAML / metadata blocks (title: ..., userId: ...)
    if "=" in s and not re.search(r"[A-Za-z]{3,} [a-z]{3,} [a-z]{3,}", PROTECT.sub(" ", s)):
        return True                                  # one-line code or LaTeX equation
    words = re.findall(r"[A-Za-zÀ-ÿ]{3,}", PROTECT.sub(" ", s))
    return len(words) == 0                           # nothing translatable left


# --- translator ---------------------------------------------------------------------------
def make_translator():
    from deep_translator import GoogleTranslator

    key = os.environ.get("DEEPL_API_KEY", "").strip()
    if key:
        # Official client: sends the key in the Authorization header (DeepL no longer accepts
        # deep-translator's auth_key query parameter) and picks the Free/Pro endpoint from the key.
        import deepl

        client = deepl.DeepLClient(key)

        class DeepL:
            def translate(self, text):
                return client.translate_text(text, source_lang="EN", target_lang=LANG.upper()).text

        print("Using DeepL")
        return DeepL()
    print("Using Google Translate")
    return GoogleTranslator(source="en", target=LANG)


def translate_one(tr, text, retries=3):
    for attempt in range(retries):
        try:
            out = tr.translate(text)
            if out:
                return out
        except Exception as e:  # network hiccups, rate limits
            print(f"    retry {attempt + 1}: {e}")
            time.sleep(2 * (attempt + 1))
    return None


def main():
    tr = None
    streak = 0
    totals = {"done": 0, "failed": 0, "skipped": 0, "kept": 0}
    for path in sorted(glob.glob(PO_GLOB)):
        po = polib.pofile(path, wrapwidth=0)
        todo = [e for e in po if not e.obsolete and e.msgid and (not e.msgstr or "fuzzy" in e.flags)]
        if not todo:
            continue
        print(f"{path}: {len(todo)} entries to translate")
        changed = False
        for e in todo:
            if e.msgstr and REVIEWED in (e.tcomment or "").splitlines():
                if "fuzzy" in e.flags:
                    e.flags.remove("fuzzy")
                if RECHECK not in e.tcomment:
                    e.tcomment = e.tcomment + "\n" + RECHECK
                print(f"    kept reviewed Spanish, English changed: {e.msgid[:60]!r}")
                totals["kept"] += 1
                changed = True
                continue
            if should_skip(e.msgid):
                totals["skipped"] += 1
                continue
            if tr is None:
                tr = make_translator()
            lead = e.msgid[: len(e.msgid) - len(e.msgid.lstrip())]
            trail = e.msgid[len(e.msgid.rstrip()):]
            masked, saved = mask(e.msgid.strip())
            out = translate_one(tr, masked)
            result = unmask(out, saved) if out else None
            if result is None:
                totals["failed"] += 1
                streak += 1
                print(f"    kept English: {e.msgid[:70]!r}")
                if streak >= MAX_FAILURE_STREAK:
                    print(f"::warning::{streak} translations failed in a row; stopping. "
                          "Untranslated text stays in English and is retried on the next run.")
                    break
                continue
            streak = 0
            e.msgstr = lead + result.strip() + trail
            if "fuzzy" in e.flags:
                e.flags.remove("fuzzy")
            e.previous_msgid = None
            e.previous_msgctxt = None
            if MARK not in (e.tcomment or ""):
                e.tcomment = (e.tcomment + "\n" + MARK).strip() if e.tcomment else MARK
            totals["done"] += 1
            changed = True
            time.sleep(0.2)
        if changed:
            po.save(path)
        if streak >= MAX_FAILURE_STREAK:
            break
    print(f"Translated {totals['done']}, kept in English {totals['skipped']} (code/metadata), "
          f"failed {totals['failed']}, reviewed kept {totals['kept']}")


if __name__ == "__main__":
    main()
