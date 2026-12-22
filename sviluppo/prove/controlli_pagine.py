"""Apre le pagine del plugin in un browser vero, con un database finto (db_finto.js): le lancia prova_tutto.py.

Per ogni pagina: si apre senza errori JavaScript, mostra i dati di prova, passa per tutte le sue viste e salva
una modifica. Non controlla l'aspetto: per quello servono gli occhi.
"""
import html
import json
import re
import shutil

from controlli_skill import DATI, EXPORT, PROVE, SKILL, leggi

BROWSER = ("google-chrome", "chromium", "chromium-browser", "chrome")
CHE_FARE = "   CHE COSA FARE: leggi l'errore e correggi la pagina in assets/. La modifica più recente è la prima da guardare."


def seme_quiz():
    s = {}
    for q in ("prova", "verprova"):
        s["quiz/" + q] = leggi(EXPORT / "quiz" / (q + ".json"))
        for f in EXPORT.glob("quiz/%s/domande/*.json" % q):
            s["quiz/%s/domande/%s" % (q, f.stem)] = leggi(f)
    # una verifica con la sola variante a, come si fa di norma, e un esercizio con controllo senza «controllo:»
    s["quiz/solo-a"] = dict(s["quiz/verprova"], titolo="Verifica con la sola variante a")
    for k in [k for k in s if k.startswith("quiz/verprova/domande/")]:
        if not str(s[k].get("pos", "")).endswith("b"):
            s[k.replace("verprova", "solo-a")] = dict(s[k])
    s["quiz/solo-a/domande/r99"] = dict(s["quiz/prova/domande/r36"], pos="Z1", ordine=990, pag=90, parte=1, coderunner="\n".join(
        x for x in s["quiz/prova/domande/r36"]["coderunner"].split("\n") if not x.startswith("controllo:")))
    return s


def seme_verifica():
    caso, s = leggi(DATI / "correzione.json"), {}
    s["verifiche/v"] = {"titolo": "Verifica finta", "sottotitolo": "Classe inventata", "quiz": "prova", "studenti": len(caso["studenti"]),
                        "disclaimer": "", "creato": "2026-12-22", "archiviata": False, "avanzamento": {"righe": 0, "fatte": 0, "ins": 0, "insF": 0}}
    for n, rid in enumerate(caso["righe"], 1):
        r, d = leggi(EXPORT / "quiz" / "prova" / "domande" / (rid + ".json")), "D%02d" % n
        s["verifiche/v/domande/" + d] = {"n": n, "breve": r["pos"], "titolo": r["titolo"], "max": r["punti"], "tipologia": r["tipologia"],
                                         "tipo": "auto" if n > 1 else "manuale", "criteri": "criteri di prova", "testi": [r["traccia"]]}
        righe = {}
        for o, (k, risposte) in enumerate(caso["studenti"].items()):
            auto, esito = caso["esiti"].get(str(n), {}).get(k, [None, ""])
            righe[k] = {"s": k.replace("-", " "), "ord": o, "risposta": risposte[n - 1], "variante": 0, "esito": esito, "auto": auto,
                        "punti": auto if auto is not None else 2, "commento": "Commento con `codice`", "inserito": False}
        # uno studente PDP, con le risposte senza tag come le lascia l'Excel
        righe["FI-RO"] = {"s": "FI RO", "ord": 90, "risposta": SENZA_TAG.sub("", caso["studenti"]["AL-IU"][n - 1]), "variante": 0, "esito": "in attesa",
                          "auto": None, "punti": None, "commento": "", "inserito": False, "pdp": True, "esclusa": n == 2}
        s["verifiche/v/valutazioni/" + d] = {"righe": righe}
    return s


SENZA_TAG = re.compile(r"</?[a-zA-Z][^>]*>")


def tabella_pdp():
    """La tabella «Risposte» della copia PDP copiata dal browser: una domanda in più all'inizio e i tag al loro posto."""
    risposte = ["Dichiaro di aver usato la mappa."] + leggi(DATI / "correzione.json")["studenti"]["AL-IU"]
    cella = lambda t: "<td>%s</td>" % html.escape(re.sub(r"\s+", " ", t))
    return "<table><tr><th>Cognome Nome</th>%s</tr><tr><td>Fiume Rosa</td>%s</tr></table>" % (
        "".join("<th>Risposta data %d</th>" % (i + 1) for i in range(len(risposte))), "".join(map(cella, risposte)))


def prova_importazione(p):
    """La tabella della copia PDP incollata: ogni risposta va nella sua domanda, con i tag, e le escluse non si toccano."""
    p.click('#viste button[data-vista="importa"]')
    p.evaluate("""t => { const d = new DataTransfer(); d.setData("text/html", t);
        document.querySelector("#incolla").dispatchEvent(new ClipboardEvent("paste", {clipboardData: d, bubbles: true, cancelable: true})); }""", tabella_pdp())
    p.wait_for_timeout(200)
    p.click("#imp-salva")
    p.wait_for_timeout(400)
    giuste, manca = leggi(DATI / "correzione.json")["studenti"]["AL-IU"], []
    salvate = p.evaluate("Object.fromEntries(Object.entries(window.__db).filter(([k]) => k.includes('/valutazioni/')).map(([k, d]) => [k.slice(-2), d.righe['FI-RO']]))")
    nudo = lambda t: re.sub(r"\s+", "", t)
    for d, v in salvate.items():
        attesa = giuste[int(d) - 1]
        if v["esclusa"]:
            attesa = SENZA_TAG.sub("", attesa)
        if nudo(v["risposta"]) != nudo(attesa):
            manca.append("importando la tabella della copia PDP la risposta della D%s non è la sua: %s" % (d, v["risposta"][:60]))
    if "\\n    <ul>" not in salvate["06"]["risposta"]:
        manca.append("importando la tabella il codice del sito perde a capo e rientri")
    aperto = p.evaluate("fondi('\\n    Nome \\n    Ora\\n', '<p>Nome <input id=\"nome\" name=\"nome\"</p> <p>Ora</p>')")
    if '<input id="nome" name="nome"</p>' not in aperto:
        manca.append("fondi() mette gli spazi dell'export dentro un tag senza il > finale: %r" % aperto)
    if p.evaluate("indiceTraccia(['Il tag è {a; b; c}.'], 'Il tag è {c; a; b}.')") != 0:
        manca.append("due tracce con gli stessi menù mescolati contano come varianti diverse")
    return manca


def testo_visibile(p):
    """Il testo della pagina, compreso quello scritto nei campi."""
    return p.inner_text("body") + "\n" + "\n".join(p.eval_on_selector_all("input, textarea", "x => x.map(e => e.value)"))


# ------------------------------------------------------------------ un percorso per pagina: usa p (la pagina aperta) e dice che cosa manca
def percorso_bozze(p):
    manca = []
    for q, testo in (("verprova", "Assegnamento"), ("prova", "Le liste")):
        p.locator("#quizSel").select_option(q)
        for tab in ("#tab-scaletta", "#tab-dettaglio", "#tab-home"):
            p.click(tab)
            p.wait_for_timeout(200)
            if tab == "#tab-scaletta" and testo not in testo_visibile(p):
                manca.append("nella scaletta di «%s» non si vede «%s»" % (q, testo))
    p.locator("#quizSel").select_option("solo-a")
    p.click("#tab-scaletta")
    p.wait_for_timeout(200)
    t = p.text_content("#main")
    if "ha una sola variante" in t or "per ora c'è una sola variante" not in t:
        manca.append("con la sola variante a deve comparire una nota sola, non un avviso per ogni posizione")
    p.click("#tab-dettaglio")
    p.wait_for_timeout(200)
    p.locator("text=Z1").first.click()
    p.wait_for_timeout(200)
    if "Controllo nascosto" not in p.text_content("#main"):
        manca.append("in una verifica l'esercizio con controllo senza «controllo:» deve avere i controlli nascosti")
    p.click("#btnPers")
    p.wait_for_timeout(200)
    return manca


def percorso_correzioni(p):
    manca = []
    p.locator("text=Verifica finta").first.click()
    p.wait_for_timeout(300)
    for vista in p.eval_on_selector_all("#viste button", "b => b.map(x => x.dataset.vista)"):
        p.click('#viste button[data-vista="%s"]' % vista)
        p.wait_for_timeout(250)
        if len(p.inner_text("#vista").strip()) < 40:
            manca.append("la vista «%s» è vuota" % vista)
        if vista == "riep" and "9,52" not in p.inner_text("#vista"):
            manca.append("nel riepilogo manca il voto 9,52 di AL IU")
    return manca + prova_importazione(p)


def percorso_tracce(p):
    manca = []
    p.evaluate("location.hash = 't1'")
    p.wait_for_timeout(300)
    n = p.locator("[data-tab]").count()
    if not n:
        manca.append("la scheda della traccia non si apre")
    for i in range(n):
        p.locator("[data-tab]").nth(i).click()
        p.wait_for_timeout(150)
    if "piattaforma di streaming" not in p.inner_text("#main").lower():
        manca.append("nella scheda non si vede il titolo della traccia")
    p.evaluate("location.hash = 'nuova'")
    p.wait_for_timeout(200)
    return manca


def percorso_mappe(p):
    prima = leggi(SKILL / "mappe-prerequisiti" / "references" / "esempio-html.json")
    testo = p.content()
    titoli = [n.get("titolo") or n.get("t") or "" for n in prima["nodi"]]
    return [] if any(t and t in testo for t in titoli) else ["la mappa di esempio non viene disegnata"]


PAGINE = [
    ("Bozze dei quiz", "progettazione-quiz/assets/dashboard.html", seme_quiz, percorso_bozze),
    ("Correzione verifiche", "correzione-verifiche/assets/dashboard-correzioni.html", seme_verifica, percorso_correzioni),
    ("Tracce di progettazione", "tracce-progettazione/assets/dashboard-tracce.html",
     lambda: {"tracce/t1": dict(leggi(DATI / "traccia.json"), id="t1", stato="da-rivedere", creato="2026-12-22T10:00:00",
                                aggiornato="2026-12-22T10:00:00", archiviata=False)}, percorso_tracce),
    ("Mappe dei prerequisiti", "mappe-prerequisiti/assets/editor.html",
     lambda: {"gerarchie/html": dict(leggi(SKILL / "mappe-prerequisiti" / "references" / "esempio-html.json"),
                                     creato="2026-12-22T10:00:00", aggiornato="2026-12-22T10:00:00", archiviato=False)}, percorso_mappe),
]


def controllo_pagine():
    """Le quattro pagine si aprono nel browser senza errori e mostrano i dati di prova in tutte le viste."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ["Manca Playwright: installalo con «pip install playwright --break-system-packages» e rilancia. Non è un errore del plugin."]
    eseguibile = next((shutil.which(b) for b in BROWSER if shutil.which(b)), None)
    if not eseguibile:
        return ["Manca un browser (Chrome o Chromium): installalo e rilancia. Non è un errore del plugin."]
    finto, problemi = (PROVE / "db_finto.js").read_text(encoding="utf-8"), []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=eseguibile, args=["--no-sandbox"])
        for titolo, file, seme, percorso in PAGINE:
            contesto = b.new_context(viewport={"width": 1280, "height": 900})
            contesto.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "blob:")) else r.abort())
            p, errori = contesto.new_page(), []
            p.set_default_timeout(5000)
            p.on("pageerror", lambda e, l=errori: l.append(str(e)))
            p.on("console", lambda m, l=errori: l.append(m.text) if m.type == "error" and "ERR_FAILED" not in m.text else None)
            p.add_init_script("window.__seme = %s;\n%s" % (json.dumps(seme()), finto))
            try:
                p.goto((SKILL / file).as_uri())
                p.wait_for_timeout(500)
                errori += percorso(p)
            except Exception as e:
                errori.append(str(e).splitlines()[0])
            if errori:
                problemi.append("Pagina «%s»:\n      %s\n%s" % (titolo, "\n      ".join(dict.fromkeys(errori)), CHE_FARE))
            contesto.close()
        b.close()
    return problemi
