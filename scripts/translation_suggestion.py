"""Handle translation suggestions sent from the "Sugerir corrección" button (GitHub issues).

Run by .github/workflows/translation-suggestions.yml:
  * issue opened or edited  -> check the suggestion and reply with a before/after preview
  * comment "/aceptar"       -> (maintainers only) write it into locale/es/..., commit, push,
                                start the deploy workflow, close the issue
  * comment "/rechazar"      -> (maintainers only) close the issue without changes

Everything in the issue is untrusted text: it is only ever written into a .po msgstr, and a
correction must keep exactly the same markup (links, citations, code, math, HTML) as the
current translation, so it cannot add links, scripts or directives to the site.
"""

import json
import os
import re
import subprocess
import sys
from collections import Counter

import polib

from auto_translate import MARK, PROTECT, RECHECK, REVIEWED

LANG = "es"
MAINTAINERS = {"OWNER", "MEMBER", "COLLABORATOR"}
HAND_MARK = "translated by hand: please review"
FIELDS = {
    "Página": "pagina",
    "Texto original (inglés)": "original",
    "Traducción corregida": "correccion",
    "Comentario": "comentario",
}


def gh(*args, stdin=None):
    subprocess.run(["gh", *args], input=stdin, text=True, check=True)


def comment(number, body):
    gh("issue", "comment", str(number), "--body-file", "-", stdin=body)


def quote(text):
    return "\n".join("> " + line for line in text.splitlines()) or "> "


def parse(body):
    """Issue-form bodies look like '### Label\\n\\nvalue\\n\\n### Label\\n\\nvalue'."""
    out, current, buf = {}, None, []
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^### (.+?)\s*$", line)
        if m and m.group(1) in FIELDS:
            if current:
                out[current] = "\n".join(buf).strip()
            current, buf = FIELDS[m.group(1)], []
        elif current:
            buf.append(line)
    if current:
        out[current] = "\n".join(buf).strip()
    if out.get("comentario") == "_No response_":
        out["comentario"] = ""
    return out


def find(fields):
    """Return (po, entry, corrected_text) or raise ValueError with a reader-facing message."""
    page = fields.get("pagina", "").strip()
    original = fields.get("original", "").strip()
    fixed = fields.get("correccion", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", page):
        raise ValueError("No reconozco la página indicada.")
    path = f"locale/{LANG}/LC_MESSAGES/{page}.po"
    if not os.path.exists(path):
        raise ValueError(f"No existe la página `{page}`.")
    if not original or not fixed:
        raise ValueError("Faltan el texto original o la traducción corregida.")
    if len(fixed) > 6000:
        raise ValueError("La corrección es demasiado larga.")
    po = polib.pofile(path, wrapwidth=0)
    entry = next((e for e in po if not e.obsolete and e.msgid.strip() == original), None)
    if entry is None:
        raise ValueError("No encontré ese texto original en la página. Puede que el texto en inglés "
                         "haya cambiado desde que se abrió la sugerencia.")
    current = entry.msgstr.strip()
    if fixed == current:
        raise ValueError("La corrección es igual a la traducción actual.")
    reference = current or entry.msgid
    if Counter(PROTECT.findall(fixed)) != Counter(PROTECT.findall(reference)):
        missing = Counter(PROTECT.findall(reference)) - Counter(PROTECT.findall(fixed))
        added = Counter(PROTECT.findall(fixed)) - Counter(PROTECT.findall(reference))
        msg = "La corrección cambia elementos que deben quedar iguales (enlaces, citas, código o fórmulas)."
        if missing:
            msg += "\n\nFaltan:\n" + "\n".join(f"- `{t}`" for t in missing)
        if added:
            msg += "\n\nSobran:\n" + "\n".join(f"- `{t}`" for t in added)
        raise ValueError(msg)
    return po, entry, fixed


def check(issue):
    try:
        _, entry, fixed = find(parse(issue["body"]))
    except ValueError as err:
        comment(issue["number"], f"⚠️ No se puede aplicar esta sugerencia todavía:\n\n{err}\n\n"
                                 "Puedes editar el issue para corregirlo; se volverá a comprobar.")
        return
    comment(issue["number"],
            "Sugerencia comprobada ✅\n\n**Traducción actual**\n\n" + quote(entry.msgstr.strip() or "(sin traducir)") +
            "\n\n**Propuesta**\n\n" + quote(fixed) +
            "\n\nPara aceptarla, una persona del equipo comenta `/aceptar`. Para descartarla, `/rechazar`.")


def accept(issue, actor):
    try:
        po, entry, fixed = find(parse(issue["body"]))
    except ValueError as err:
        comment(issue["number"], f"⚠️ No se pudo aplicar:\n\n{err}")
        return
    lead = entry.msgid[: len(entry.msgid) - len(entry.msgid.lstrip())]
    trail = entry.msgid[len(entry.msgid.rstrip()):]
    entry.msgstr = lead + fixed + trail
    if "fuzzy" in entry.flags:
        entry.flags.remove("fuzzy")
    entry.previous_msgid = None
    keep = [l for l in (entry.tcomment or "").splitlines() if l not in (MARK, HAND_MARK, RECHECK, REVIEWED)]
    entry.tcomment = "\n".join(keep + [REVIEWED])
    po.save()

    n = issue["number"]
    subprocess.run(["git", "config", "user.name", "github-actions[bot]"], check=True)
    subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], check=True)
    subprocess.run(["git", "commit", "-am", f"Accept translation suggestion #{n} (approved by {actor})"], check=True)
    for _ in range(3):
        if subprocess.run(["git", "pull", "--rebase", "-q", "origin", os.environ["BRANCH"]]).returncode == 0 and \
           subprocess.run(["git", "push", "-q", "origin", "HEAD:" + os.environ["BRANCH"]]).returncode == 0:
            break
    else:
        comment(n, "⚠️ No se pudo guardar el cambio (conflicto con otro cambio). Vuelve a comentar `/aceptar`.")
        sys.exit(1)
    gh("workflow", "run", "deploy-production.yml", "--ref", os.environ["BRANCH"])
    run_url = f"https://github.com/{os.environ['GH_REPO']}/actions/workflows/deploy-production.yml"
    comment(n, f"Aceptada por @{actor}. El sitio se está reconstruyendo; el cambio estará visible en unos minutos.\n\n"
               f"Si en 15 minutos no aparece, la publicación pudo fallar por un problema temporal de GitHub. "
               f"Abre {run_url}, pulsa **Run workflow** y luego el botón verde **Run workflow**. "
               f"(No uses \"Re-run failed jobs\" en la ejecución fallida: no funciona en este caso.)")
    gh("issue", "close", str(n), "--reason", "completed")


def main():
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    issue = event["issue"]
    if os.environ["GITHUB_EVENT_NAME"] == "issues":
        check(issue)
        return
    text = event["comment"]["body"].strip().lower()
    command = text.split()[0] if text else ""
    if command not in ("/aceptar", "/rechazar") or issue["state"] != "open":
        return
    actor = event["comment"]["user"]["login"]
    if event["comment"]["author_association"] not in MAINTAINERS:
        comment(issue["number"], "Solo las personas que mantienen el repositorio pueden aceptar o rechazar sugerencias.")
        return
    if command == "/aceptar":
        accept(issue, actor)
    else:
        comment(issue["number"], f"Descartada por @{actor}. Gracias por la sugerencia.")
        gh("issue", "close", str(issue["number"]), "--reason", "not planned")


if __name__ == "__main__":
    main()
