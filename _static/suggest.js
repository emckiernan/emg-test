// "Sugerir corrección": lets any reader of the Spanish pages propose a better translation of a
// paragraph. It opens a pre-filled GitHub issue; a maintainer accepts it with the comment
// /aceptar, and the workflow .github/workflows/translation-suggestions.yml applies it.
(function () {
  if (!(document.documentElement.lang || "").toLowerCase().startsWith("es")) return;

  var page = (location.pathname.split("/").pop() || "index.html").replace(/\.html$/, "");
  var host = location.hostname.match(/^([^.]+)\.github\.io$/);
  var owner = host ? host[1] : "emckiernan";
  var repo = host ? location.pathname.split("/")[1] : "emg-test";
  var MAX_URL = 7500; // GitHub refuses much longer "new issue" links
  // Google Form for people without a GitHub account (scripts/google-form-relay.gs logs this
  // value when its setup() runs). Leave empty to hide the option.
  var FORM_PREFILL = "https://docs.google.com/forms/d/e/1FAIpQLSdqy07K3QHIlHtdK7wFcKDyLieO4e3X3ypaLepzZ6jtOFgwQg/viewform?usp=pp_url&entry.1520499827=__PAGE__&entry.379010954=__ORIGINAL__&entry.1957415203=__FIXED__&entry.1213437414=__COMMENT__";  // TEST form (Juli's Google account, sends to thessaly/emg-test): replace with the real form before merging

  var entries = null;
  fetch(new URL("_translations/" + page + ".json", location.href))
    .then(function (r) { return r.ok ? r.json() : []; })
    .then(function (data) { entries = data; })
    .catch(function () { entries = []; });

  // ---------- styles ----------
  var css = document.createElement("style");
  css.textContent =
    "#sc-btn{position:fixed;right:1rem;bottom:1rem;z-index:10001;padding:.55rem .9rem;border-radius:2rem;" +
    "border:1px solid #888;background:#fff;color:#222;font:14px sans-serif;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.25)}" +
    "#sc-btn.on{background:#222;color:#fff}" +
    ".sc-pick .bd-article p:hover,.sc-pick .bd-article li:hover,.sc-pick .bd-article h1:hover,.sc-pick .bd-article h2:hover," +
    ".sc-pick .bd-article h3:hover,.sc-pick .bd-article h4:hover,.sc-pick .bd-article figcaption:hover," +
    ".sc-pick .bd-article td:hover{outline:2px dashed #d33;cursor:pointer}" +
    "#sc-box{position:fixed;inset:0;z-index:10002;background:rgba(0,0,0,.4);display:flex;align-items:center;justify-content:center}" +
    "#sc-box .sc-in{background:#fff;color:#222;max-width:46rem;width:94%;max-height:90vh;overflow:auto;padding:1rem 1.2rem;" +
    "border-radius:.5rem;font:15px/1.4 sans-serif}" +
    "#sc-box h3{margin:.2rem 0 .6rem;font-size:1.1rem}#sc-box label{display:block;font-weight:600;margin:.7rem 0 .2rem}" +
    "#sc-box .sc-ro{background:#f4f4f4;padding:.5rem;border-radius:.3rem;white-space:pre-wrap}" +
    "#sc-box textarea{width:100%;box-sizing:border-box;font:inherit;padding:.4rem}" +
    "#sc-box .sc-note{font-size:13px;color:#555}#sc-box .sc-row{margin-top:1rem;display:flex;flex-wrap:wrap;gap:.5rem;justify-content:flex-end}" +
    "#sc-box button{padding:.45rem .9rem;font:inherit;cursor:pointer}#sc-box select{max-width:100%}";
  document.head.appendChild(css);

  // ---------- button ----------
  var btn = document.createElement("button");
  btn.id = "sc-btn";
  btn.type = "button";
  btn.textContent = "✎ Sugerir corrección";
  document.body.appendChild(btn);

  function setPicking(on) {
    document.body.classList.toggle("sc-pick", on);
    btn.classList.toggle("on", on);
    btn.textContent = on ? "Haz clic en el párrafo (Esc para cancelar)" : "✎ Sugerir corrección";
  }
  btn.addEventListener("click", function () { setPicking(!document.body.classList.contains("sc-pick")); });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { setPicking(false); closeBox(); }
  });

  // ---------- matching a clicked element to a translation entry ----------
  function words(s) {
    return (s.toLowerCase().match(/[\p{L}\p{N}]{2,}/gu) || []);
  }
  function score(a, b) {
    if (!a.length || !b.length) return 0;
    var bag = {}, hit = 0;
    b.forEach(function (w) { bag[w] = (bag[w] || 0) + 1; });
    a.forEach(function (w) { if (bag[w]) { bag[w]--; hit++; } });
    return (2 * hit) / (a.length + b.length);
  }
  function candidates(text) {
    var t = words(text);
    return (entries || [])
      .map(function (e) { return { e: e, s: score(t, words(e.plain)) }; })
      .filter(function (c) { return c.s >= 0.35; })
      .sort(function (x, y) { return y.s - x.s; })
      .slice(0, 3);
  }

  var SELECTABLE = "p, li, h1, h2, h3, h4, h5, h6, figcaption, td, th, dt, dd";
  document.addEventListener("click", function (ev) {
    if (!document.body.classList.contains("sc-pick")) return;
    var el = ev.target.closest(SELECTABLE);
    if (!el || !el.closest(".bd-article") || el.closest("pre, .highlight, .cell_output")) return;
    ev.preventDefault();
    ev.stopPropagation();
    setPicking(false);
    openBox(candidates(el.innerText));
  }, true);

  // ---------- dialog ----------
  var box = null;
  function closeBox() { if (box) { box.remove(); box = null; } }
  function el(tag, props, text) {
    var n = document.createElement(tag);
    Object.assign(n, props || {});
    if (text) n.textContent = text;
    return n;
  }

  function openBox(cands) {
    closeBox();
    box = el("div", { id: "sc-box" });
    var inner = el("div", { className: "sc-in" });
    box.appendChild(inner);
    box.addEventListener("click", function (ev) { if (ev.target === box) closeBox(); });
    document.body.appendChild(box);

    inner.appendChild(el("h3", {}, "Sugerir una corrección de la traducción"));
    if (entries === null) {
      inner.appendChild(el("p", {}, "Todavía se están cargando los datos de la página. Inténtalo de nuevo en unos segundos."));
    } else if (!cands.length) {
      inner.appendChild(el("p", {}, "No se encontró la traducción de ese texto. Puede ser código, un resultado o un " +
        "texto que no se traduce. Prueba con otro párrafo."));
    }
    if (entries === null || !cands.length) {
      var ok = el("button", { type: "button" }, "Cerrar");
      ok.onclick = closeBox;
      var r0 = el("div", { className: "sc-row" }); r0.appendChild(ok); inner.appendChild(r0);
      return;
    }

    var pick = null;
    if (cands.length > 1) {
      inner.appendChild(el("label", {}, "Párrafo"));
      pick = el("select");
      cands.forEach(function (c, i) {
        pick.appendChild(el("option", { value: i }, c.e.es.slice(0, 90) + (c.e.es.length > 90 ? "…" : "")));
      });
      inner.appendChild(pick);
    }
    inner.appendChild(el("label", {}, "Original en inglés"));
    var en = el("div", { className: "sc-ro" });
    inner.appendChild(en);
    inner.appendChild(el("label", {}, "Traducción corregida"));
    var ta = el("textarea", { rows: 7 });
    inner.appendChild(ta);
    inner.appendChild(el("p", { className: "sc-note" },
      "Cambia solo las palabras. Deja igual lo que está entre comillas invertidas (`…`), entre llaves ({…}), " +
      "entre signos de dólar ($…$) y las direcciones de los enlaces (…)."));
    inner.appendChild(el("label", {}, "Comentario (opcional)"));
    var note = el("textarea", { rows: 2 });
    inner.appendChild(note);

    function show(i) { en.textContent = cands[i].e.en; ta.value = cands[i].e.es; }
    show(0);
    if (pick) pick.onchange = function () { show(+pick.value); };

    var cancel = el("button", { type: "button" }, "Cancelar");
    cancel.onclick = closeBox;
    var send = el("button", { type: "button" }, "Continuar en GitHub");
    send.onclick = function () {
      var c = cands[pick ? +pick.value : 0].e;
      var fixed = ta.value.trim();
      if (!fixed || fixed === c.es.trim()) { alert("Todavía no cambiaste la traducción."); return; }
      var short = fixed.length > 60 ? fixed.slice(0, 60) + "…" : fixed;
      var url = "https://github.com/" + owner + "/" + repo + "/issues/new?" + new URLSearchParams({
        template: "correccion-traduccion.yml",
        title: "[Traducción] " + page + ": " + short,
        pagina: page,
        original: c.en,
        correccion: fixed,
        comentario: note.value.trim()
      }).toString();
      if (url.length > MAX_URL) {
        alert("Este párrafo es demasiado largo para enviarlo desde aquí. Abre un issue en GitHub y pega el texto.");
        return;
      }
      window.open(url, "_blank", "noopener");
      closeBox();
    };
    var viaForm = null;
    if (FORM_PREFILL) {
      viaForm = el("button", { type: "button" }, "Sin cuenta de GitHub: enviar por formulario");
      viaForm.onclick = function () {
        var c = cands[pick ? +pick.value : 0].e;
        var fixed = ta.value.trim();
        if (!fixed || fixed === c.es.trim()) { alert("Todavía no cambiaste la traducción."); return; }
        var fill = { __PAGE__: page, __ORIGINAL__: c.en, __FIXED__: fixed, __COMMENT__: note.value.trim() };
        var url = FORM_PREFILL.replace(/__(PAGE|ORIGINAL|FIXED|COMMENT)__/g, function (m) {
          return encodeURIComponent(fill[m]);
        });
        window.open(url, "_blank", "noopener");
        closeBox();
      };
    }
    var r = el("div", { className: "sc-row" });
    r.appendChild(cancel); if (viaForm) r.appendChild(viaForm); r.appendChild(send);
    inner.appendChild(r);
    ta.focus();
  }
})();
