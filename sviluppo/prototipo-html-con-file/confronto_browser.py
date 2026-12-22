"""Confronta il browser simulato (dom_finto.js) con Chromium: per ogni test di casi_dom.py ripete le azioni in tutti
e due e confronta la pagina che ne esce (testo, elementi nascosti, classi, colori, spunte di ogni elemento con id).

    python3 confronto_browser.py        serve Playwright con Chromium: non fa parte di prove.py

Va rilanciato dopo ogni modifica di dom_finto.js. Una riga «!!» è una differenza: ha ragione Chromium."""
import json
import os
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

import casi_dom
from test_dom import file_del_caso

QUI = os.path.dirname(os.path.abspath(__file__))
AZIONI = ("scrivi", "spunta", "clic", "tasto")
FOTO = """() => {
  const rgb = v => { const n = v.match(/[\\d.]+/g).map(Number); return n.length === 4 && n[3] === 1 ? n.slice(0, 3).join(",") : n.join(","); };
  const pulito = s => String(s).replace(/[\\s\\u00a0]+/g, " ").trim();
  return [...document.querySelectorAll("[id]")].filter(e => e.id).map(e => {
    const c = getComputedStyle(e);
    const t = /^(INPUT|TEXTAREA)$/.test(e.tagName) ? e.value : e.tagName === "SELECT" ? (e.selectedOptions[0] || {}).textContent || "" : e.innerText === undefined ? e.textContent : e.innerText;
    return [e.id, { testo: pulito(t), nascosto: !e.getClientRects().length && !/^(P|I|SPAN|UL|DIV)$/.test(e.tagName) || c.display === "none" || c.visibility === "hidden" || !!e.closest("[hidden]"),
      classe: e.className, colore: rgb(c.color), sfondo: rgb(c.backgroundColor), spuntato: e.checked === true }];
  });
}"""


def passi_del_test(codice):
    """I passi scritti dalle funzioni del template, senza eseguire la pagina."""
    testo = open(os.path.join(QUI, "template.py"), encoding="utf-8").read()
    i, j = testo.index("PASSI = []"), testo.index("TRADUZIONI_ESECUZIONE")
    spazio = {"PAGINA_SCELTA": "index.html"}
    exec(testo[i:j], spazio)
    exec(codice, spazio)
    return spazio["PASSI"]


def nel_finto(caso, passi):
    file = file_del_caso(caso)
    css = [{"selettore": s.strip(), "dichiarazioni": [[x.strip() for x in d.split(":", 1)] for d in corpo.split(";") if ":" in d]}
           for s, corpo in re.findall(r"([^{}]+)\{([^}]*)\}", file["css/stile.css"])]
    dati = {"html": file["index.html"], "nome": "index.html", "script": {"js/script.js": {"nome": "js/script.js", "riga": 1, "codice": file["js/script.js"]}},
            "entita": {"euro": "€", "copy": "©", "egrave": "è"}, "passi": passi, "risposte": [], "casuali": [], "css": css, "fotografia": True}
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "__pagina__.json"), "w", encoding="utf-8") as f:
            json.dump(dati, f)
        r = subprocess.run(["node", os.path.join(QUI, "dom_finto.js")], cwd=d, capture_output=True, text=True)
        if r.returncode:
            return r.stderr[-400:]
        return json.load(open(os.path.join(d, "__esito__.json"), encoding="utf-8"))["foto"]


def in_chromium(browser, caso, passi):
    file = file_del_caso(caso)
    p = browser.new_page()
    tipi = {"html": "text/html; charset=utf-8", "css": "text/css", "js": "text/javascript; charset=utf-8"}

    def servi(rotta):
        nome = rotta.request.url.split("prova.test/")[-1].split("?")[0]
        if nome in file:
            rotta.fulfill(body=file[nome], content_type=tipi[nome.rsplit(".", 1)[1]])
        else:
            rotta.fulfill(status=404, body="")
    p.route("**/*", servi)
    p.on("dialog", lambda d: d.accept())
    p.goto("http://prova.test/index.html")
    for nome, chi, *arg in passi:
        e = p.locator("[id=%s]" % chi)
        if nome == "scrivi":
            if e.evaluate("e => e.tagName") == "SELECT":
                e.select_option(label=arg[0])
            else:
                e.fill(arg[0])
                e.blur()
        elif nome == "spunta":
            e.set_checked(arg[0])
        elif nome == "tasto":
            e.press(arg[0])
        else:
            e.click()
    foto = p.evaluate(FOTO)
    p.close()
    return foto


def main():
    diverse = fatte = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for caso in casi_dom.CASI:
            if caso.get("solo_finto"):
                continue
            for codice, _ in caso["test"]:
                passi = [x for x in passi_del_test(codice) if x[0] in AZIONI]
                a, b = nel_finto(caso, passi), in_chromium(browser, caso, passi)
                fatte += 1
                if a == b:
                    continue
                diverse += 1
                print("!! %s | %s" % (caso["titolo"], codice.replace("\n", "; ")))
                if isinstance(a, str) or [x[0] for x in a] != [x[0] for x in b]:
                    print("   finto:", a if isinstance(a, str) else [x[0] for x in a], "\n   chromium:", [x[0] for x in b])
                    continue
                for (k, x), (_, y) in zip(a, b):
                    for c in x:
                        if x[c] != y[c]:
                            print("   %s, %s: finto %r, chromium %r" % (k, c, x[c], y[c]))
        browser.close()
    print("CONFRONTO CON CHROMIUM: %d prove, DIVERSE: %d" % (fatte, diverse))
    return 1 if diverse else 0


if __name__ == "__main__":
    sys.exit(main())
