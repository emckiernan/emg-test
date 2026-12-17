"""Publish info/README.md (the owner's guide) as a plain web page at <site>/info/.

Usage: python scripts/build_info_page.py _build/html/info
The guide is not part of the book: Sphinx skips the info/ folder (conf.py exclude_patterns).
"""

import os
import re
import shutil
import sys

import markdown

OUT = sys.argv[1] if len(sys.argv) > 1 else "_build/html/info"
SRC = "info"

text = open(os.path.join(SRC, "README.md"), encoding="utf-8").read()
# GitHub-style task boxes and bare links, which plain Markdown leaves as text
text = re.sub(r"^(\s*)- \[ \] ", r"\1- ☐ ", text, flags=re.M)
text = re.sub(r"(?<![(<\[])(https?://[^\s)<>]+[^\s)<>.,:;])", r"<\1>", text)

body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "toc"])
title = re.search(r"^# (.+)$", text, flags=re.M).group(1)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}</title>
<style>
body {{ font: 16px/1.6 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; color: #1f2328;
       max-width: 46rem; margin: 2rem auto; padding: 0 1.2rem; }}
h1 {{ font-size: 2rem; margin-bottom: .2rem; }} h2 {{ margin-top: 3rem; padding-top: 1.8rem; border-top: 2px solid #d1d9e0; }}  /* separator line between sections */
h3 {{ margin-top: 1.8rem; }} a {{ color: #0969da; }}
blockquote {{ margin: 1rem 0; padding: .6rem 1rem; border-left: 4px solid #d1d9e0; background: #f6f8fa; }}
code {{ background: #eff1f3; border-radius: 4px; padding: .1em .35em; font-size: 88%; }}
pre {{ background: #f6f8fa; padding: 1rem; overflow-x: auto; border-radius: 6px; line-height: 1.4; }}
pre code {{ background: none; padding: 0; }}
table {{ border-collapse: collapse; }} th, td {{ border: 1px solid #d1d9e0; padding: .4rem .7rem; text-align: left; }}
img {{ max-width: 100%; border: 1px solid #d1d9e0; border-radius: 6px; margin: .5rem 0; }}
li {{ margin: .2rem 0; }}
</style>
</head>
<body>
{body}
</body>
</html>
"""

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
for name in os.listdir(SRC):
    if name.lower().endswith((".png", ".jpg", ".jpeg", ".svg", ".gif")):
        shutil.copy(os.path.join(SRC, name), OUT)
print(f"Wrote {OUT}/index.html")
