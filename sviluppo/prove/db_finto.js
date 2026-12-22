/* Il database delle pagine, finto e in memoria: serve a controlli_pagine.py per aprire le pagine senza claude.ai.
   I dati iniziali stanno in window.__seme = {"collezione/documento": {…}}. Come quello vero dà documenti congelati, update unisce gli oggetti
   (non toglie chiavi) e fallisce con invalid_argument se il documento non c'è.
   Per provare i guasti: window.__guasto e window.__lento (millisecondi che impiega set); window.__fuori scrive come farebbe Claude. */
(function () {
  var dati = window.__seme || {}, ascolti = [], n = 0;
  window.__db = dati;
  var copia = function (x) { return JSON.parse(JSON.stringify(x)); };
  function congela(o) { if (o && typeof o === "object") { Object.values(o).forEach(congela); Object.freeze(o); } return o; }
  function fondi(a, b) {
    Object.keys(b).forEach(function (k) {
      var v = b[k];
      if (v && typeof v === "object" && !Array.isArray(v)) { if (!a[k] || typeof a[k] !== "object") a[k] = {}; fondi(a[k], v); } else a[k] = v;
    });
    return a;
  }
  function foto(p) {
    var c = p in dati ? congela(copia(dati[p])) : undefined;
    return { id: p.split("/").pop(), exists: c !== undefined, metadata: { hasPendingWrites: false }, data: function () { return c; } };
  }
  function avvisa(p) {
    var padre = p.split("/").slice(0, -1).join("/");
    ascolti.forEach(function (a) { if (a.p === p || a.p === padre) setTimeout(a.f, 0); });
  }
  function ascolta(p, f) { var a = { p: p, f: f }; ascolti.push(a); setTimeout(f, 0); return function () { ascolti = ascolti.filter(function (x) { return x !== a; }); }; }
  /* window.__guasto: un pezzo di percorso; le scritture lì falliscono */
  function guasto(p) { return window.__guasto && p.indexOf(window.__guasto) >= 0; }
  window.__fuori = function (p, d) { dati[p] = p in dati ? fondi(dati[p], copia(d)) : copia(d); avvisa(p); };
  function doc(p) {
    return {
      id: p.split("/").pop(), path: p,
      get: function () { return Promise.resolve(foto(p)); },
      set: function (d) { if (guasto(p)) return Promise.reject({ code: "unavailable" }); var x = copia(d), q = function () { dati[p] = x; avvisa(p); }; if (window.__lento) return new Promise(function (ok) { setTimeout(function () { q(); ok(); }, window.__lento); }); q(); return Promise.resolve(); },
      update: function (d) { if (guasto(p)) return Promise.reject({ code: "unavailable" }); if (!(p in dati)) return Promise.reject({ code: "invalid_argument" }); dati[p] = fondi(dati[p], copia(d)); avvisa(p); return Promise.resolve(); },
      delete: function () { delete dati[p]; avvisa(p); return Promise.resolve(); },
      onSnapshot: function (ok) { return ascolta(p, function () { ok(foto(p)); }); }
    };
  }
  function collezione(p) {
    function snap() {
      var docs = Object.keys(dati).filter(function (k) { return k.indexOf(p + "/") === 0 && k.slice(p.length + 1).indexOf("/") < 0; }).sort().map(foto);
      return { docs: docs, size: docs.length, empty: !docs.length, forEach: function (f) { docs.forEach(f); } };
    }
    function cambi(prima, dopo) {
      var m = {}, out = [];
      (prima ? prima.docs : []).forEach(function (d) { m[d.id] = d; });
      dopo.docs.forEach(function (d) {
        if (!m[d.id]) out.push({ type: "added", doc: d });
        else if (JSON.stringify(m[d.id].data()) !== JSON.stringify(d.data())) out.push({ type: "modified", doc: d });
        delete m[d.id];
      });
      Object.keys(m).forEach(function (k) { out.push({ type: "removed", doc: m[k] }); });
      return out;
    }
    var c = {
      doc: function (id) { return doc(p + "/" + (id || "nuovo" + (++n))); },
      add: function (d) { var r = c.doc(); return r.set(d).then(function () { return r; }); },
      get: function () { return Promise.resolve(snap()); },
      limit: function () { return c; }, orderBy: function () { return c; },
      onSnapshot: function (ok) {
        var prima = null;
        return ascolta(p, function () { var s = snap(), x = cambi(prima, s); prima = s; s.docChanges = function () { return x; }; ok(s); });
      }
    };
    return c;
  }
  var db = { doc: doc, collection: collezione };
  /* i file caricati nella pagina: come quelli veri, rifiutano gli .zip */
  var TIPI = /^(image\/(png|jpeg|gif|webp|svg\+xml)|application\/(pdf|json)|text\/(csv|markdown|plain|css|javascript))$/;
  var assets = {
    upload: function (b, o) { var t = (o && o.type) || b.type; return TIPI.test(t) ? Promise.resolve({ id: "assetfinto" + (++n), url: "", sizeBytes: b.size, contentType: t }) : Promise.reject({ code: "unsupported_type" }); },
    delete: function () { return Promise.resolve({ deleted: true }); }
  };
  window.claude = { use: function (nome) { return Promise.resolve(nome === "db" ? db : nome === "assets" ? assets : null); } };
})();
