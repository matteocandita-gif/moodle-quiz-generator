"""Apre le pagine del plugin in un browser vero, con un database finto (db_finto.js): le lancia prova_tutto.py.

Per ogni pagina: si apre senza errori JavaScript, mostra i dati di prova, passa per tutte le sue viste e salva
una modifica. Non controlla l'aspetto: per quello servono gli occhi.
"""
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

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
    casi = leggi(DATI / "casi-produzione.json")
    s["quiz/casi"] = casi["quiz"]
    s.update({"quiz/casi/domande/r%02d" % i: r for i, r in enumerate(casi["righe"], 1)})
    # un file da scaricare e un debug fatto con l'editor del sito
    s["quiz/con-zip"] = dict(s["quiz/prova"], titolo="Quiz con uno zip")
    s["quiz/con-zip/domande/r01"] = dict(s["quiz/prova/domande/r15"], pos="A1", ordine=10, pag=1, traccia="Scaricare [la cartella](sito-prova.zip).\n\nIl tag è {1:SHORTANSWER:=li}.")
    s["quiz/con-zip/domande/r02"] = dict(s["quiz/prova/domande/r36"], pos="A2", ordine=20, pag=2, tipologia="sito_html", parte=5, sostegno="nulla")
    # un quiz appena avviato con «Ho dei file da allegare»: la sessione è ferma finché non li riceve
    s["quiz/coi-file"] = {"titolo": "Quiz con i file", "tipoQuiz": "ED", "lezione": "X1", "classe": "quarta", "area": "Prova", "argomento": "Prova",
                          "tempo": 105, "richiesta": "Richiesta inventata", "materiale": True, "fase": "richiesta", "note": "", "creato": "2026-12-22T17:00:00Z",
                          "chat": [{"url": "https://claude.ai/code/session_prova", "quando": "2026-12-22T17:01:00Z", "cosa": "in attesa dei file"}]}
    return s


def seme_verifica():
    caso, s = leggi(DATI / "correzione.json"), {}
    s["verifiche/v"] = {"titolo": "Verifica finta", "sottotitolo": "Classe inventata", "quiz": "prova", "studenti": len(caso["studenti"]),
                        "disclaimer": "", "creato": "2026-12-22", "chat": [{"url": "https://claude.ai/code/session_prova", "quando": "2026-12-22T10:00:00Z", "cosa": "prova"}], "archiviata": False, "avanzamento": {"righe": 0, "fatte": 0, "ins": 0, "insF": 0}}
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


DB = "window.__db[%s]"


def nel_db(p, percorso):
    return p.evaluate(DB % json.dumps(percorso))


def da_fuori(p, percorso, dati):
    """Una scrittura fatta da Claude mentre il docente usa la pagina."""
    p.evaluate("([k, d]) => window.__fuori(k, d)", [percorso, dati])
    p.wait_for_timeout(250)


def guasto(p, dove):
    p.evaluate("d => { window.__guasto = d; }", dove)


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
    # l'anteprima deve essere come in Moodle: elenco che riprende dal suo numero, celle con `a || b`
    p.locator("#quizSel").select_option("casi")
    p.click("#tab-dettaglio")
    p.wait_for_timeout(200)
    if not p.locator('ol[start="3"]').count() or "a || b" not in p.locator("td code").all_inner_texts():
        manca.append("nell'anteprima un elenco interrotto deve riprendere dal suo numero, e `a || b` restare in una cella")
    manca += attesa_file(p) + file_da_scaricare(p)
    p.click("#btnPers")
    p.wait_for_timeout(200)
    return manca + salvataggi_bozze(p)


def attesa_file(p):
    """Con dei file da allegare la pagina deve dire che Claude aspetta il docente, dare il link alla chat e lasciare procedere senza."""
    manca, Q = [], "quiz/coi-file"
    p.locator("#quizSel").select_option("coi-file")
    p.click("#tab-scaletta")
    p.wait_for_timeout(200)
    if "Claude aspetta i tuoi file" not in testo_visibile(p) or not p.locator('.actrow a[href="https://claude.ai/code/session_prova"]').count():
        manca.append("un quiz che aspetta i file deve dirlo e dare il link alla chat")
        return manca
    p.click("[data-act=senza-file]")
    p.wait_for_timeout(300)
    if nel_db(p, Q)["materiale"] is not False or "Claude aspetta i tuoi file" in testo_visibile(p):
        manca.append("«Procedi senza file» non toglie l'attesa dei file")
    return manca


def file_da_scaricare(p):
    """Uno .zip citato in una traccia si carica nella pagina, si sostituisce e lo script lo riprende identico."""
    manca, I = [], "immagini/con-zip--sito-prova_zip"
    p.locator("#quizSel").select_option("con-zip")
    p.click("#tab-scaletta")
    p.wait_for_timeout(200)
    if "non è una domanda di debugging" in p.text_content("#main"):
        manca.append("un debug fatto con il «Sito con l'editor» non va segnalato")
    p.click("#tab-dettaglio")
    p.wait_for_timeout(200)
    if "non caricato" not in testo_visibile(p) or "0 di 1" not in testo_visibile(p):
        manca.append("un file da scaricare che non è nella dashboard va segnalato")
    d, vecchi = pathlib.Path(tempfile.mkdtemp()), []
    for giro, byte in enumerate((400000, 200000)):                    # tre pezzi, poi due
        contenuto = b"PK" + os.urandom(byte)
        (d / "sito-prova.zip").write_bytes(contenuto)
        p.locator("#fileImg").evaluate("e => { e.value = ''; e.dataset.nome = 'sito-prova.zip'; }")
        p.locator("#fileImg").set_input_files(str(d / "sito-prova.zip"))
        p.wait_for_timeout(700)
        db = p.evaluate("() => window.__db")
        pezzi = [k for k in db if k.startswith("allegati/con-zip--")]
        if I not in db or len(pezzi) != 3 - giro or set(pezzi) & set(vecchi):
            manca.append("caricando uno .zip i pezzi nel database non tornano: %s" % pezzi)
            return manca
        vecchi = pezzi
        for k in [I, "quiz/con-zip/domande/r01"] + pezzi:
            f = d / ("export%d" % giro) / (k + ".json")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(db[k]), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SKILL / "materiali-moodle" / "scripts" / "immagini_dashboard.py"), str(d / ("export%d" % giro)),
                            "con-zip", str(d / ("cartella%d" % giro)), "--prendi"], capture_output=True, text=True)
        preso = d / ("cartella%d" % giro) / "sito-prova.zip"
        if r.returncode or not preso.is_file() or preso.read_bytes() != contenuto:
            manca.append("lo .zip caricato nella pagina non si riprende identico: %s" % (r.stdout + r.stderr).strip()[-300:])
    if "non caricato" in testo_visibile(p) or "1 di 1" not in testo_visibile(p):
        manca.append("dopo il caricamento il file risulta ancora mancante")
    shutil.rmtree(d, ignore_errors=True)
    return manca


def griglia_bozze(p):
    """La griglia copiata da Claude, con tre livelli e un nome suo; un livello in più; il ritorno a quella automatica."""
    manca, Q = [], "quiz/verprova"
    p.locator("#quizSel").select_option("verprova")
    p.click("#tab-scaletta")
    p.wait_for_timeout(200)
    da_fuori(p, Q, {"griglia": {"nome": "Verifica di lingua", "livelli": [{"nome": "Basso", "fino": 50}, {"nome": "Medio", "fino": 80}, {"nome": "Alto", "fino": 100}],
                                "righe": [{"area": "Lessico", "tipo": "personale", "descrittori": ["x", "y", "z"], "pos": ["E1"]}]}})
    p.wait_for_timeout(200)
    t = p.text_content(".griglia-v")
    if "«Verifica di lingua»" not in t or "Medio" not in t or "Insufficiente" in t:
        manca.append("la griglia del docente copiata nel quiz non si vede con i suoi livelli")
    p.evaluate("document.querySelectorAll('.griglia-v, .griglia-v details').forEach(d => { d.open = true; })")
    p.click("[data-gl-atto=aggiungi]")
    p.wait_for_timeout(300)
    g = nel_db(p, Q)["griglia"]
    if len(g["livelli"]) != 4 or g["righe"][0]["descrittori"] != ["x", "y", "z", ""] or g["nome"] != "Verifica di lingua":
        manca.append("aggiungere un livello alla griglia del quiz non funziona: %s" % g)
    p.click("[data-act=gv-auto]")
    p.wait_for_timeout(300)
    if "Insufficiente" not in p.text_content(".griglia-v") or nel_db(p, Q).get("griglia"):
        manca.append("«Torna alla griglia automatica» lascia i livelli del docente")
    return manca


def salvataggi_bozze(p):
    """Mentre il docente modifica una domanda Claude ne cambia un'altra parte, poi il salvataggio non riesce: non si perde niente."""
    manca = griglia_bozze(p)
    p.locator("#quizSel").select_option("prova")
    p.click("#tab-dettaglio")
    p.wait_for_timeout(200)
    p.locator("[data-act=edit]").first.click()
    testo = p.input_value("[data-draft=traccia]")
    riga = next(k for k in p.evaluate("Object.keys(window.__db)") if k.startswith("quiz/prova/domande/") and nel_db(p, k).get("traccia") == testo)
    p.fill("[data-draft=traccia]", testo + " Aggiunta.")
    da_fuori(p, riga, {"correzione": "Correzione nuova di Claude"})
    p.locator("[data-act=save-edit]").first.click()
    p.wait_for_timeout(300)
    r = nel_db(p, riga)
    if r["correzione"] != "Correzione nuova di Claude" or not r["traccia"].endswith("Aggiunta."):
        manca.append("salvando la traccia si perde la correzione che Claude ha scritto nel frattempo (o la traccia)")
    p.locator("[data-act=edit]").first.click()
    p.fill("[data-draft=traccia]", "Testo da non perdere")
    guasto(p, "domande")
    p.locator("[data-act=save-edit]").first.click()
    p.wait_for_timeout(4600)
    if not p.locator("[data-draft=traccia]").count() or p.input_value("[data-draft=traccia]") != "Testo da non perdere":
        manca.append("se il salvataggio di una domanda non riesce il testo scritto si perde")
    guasto(p, None)
    return manca


def link_visibili(p):
    return set(p.eval_on_selector_all("a[href]", "l => l.map(a => a.href)"))


def percorso_correzioni(p):
    manca, visti = [], set()
    p.locator("text=Verifica finta").first.click()
    p.wait_for_timeout(300)
    for vista in p.eval_on_selector_all("#viste button", "b => b.map(x => x.dataset.vista)"):
        p.click('#viste button[data-vista="%s"]' % vista)
        p.wait_for_timeout(250)
        visti |= link_visibili(p)
        if len(p.inner_text("#vista").strip()) < 40:
            manca.append("la vista «%s» è vuota" % vista)
        if vista == "riep" and p.eval_on_selector("tr[data-apri='AL-IU'] td.voto10", "x => x.textContent") != "9,59,52":
            manca.append("nel riepilogo il voto di AL IU non è 9,5 con accanto quello esatto, 9,52")
    if "https://claude.ai/code/session_prova" not in visti:
        manca.append("il link alla chat della correzione deve essere quello salvato: l'app non apre claude.ai/cowork da una pagina")
    return manca + prova_importazione(p) + regole_correzioni(p) + salvataggi_correzioni(p)


def regole_correzioni(p):
    """«Personalizza» e il metro della verifica: si salvano solo le differenze, i valori si usano nella pagina, niente si perde."""
    manca, P = [], "impostazioni/preferenze"
    atto = lambda a, cod=None: (p.click('[data-pz="%s"]%s' % (a, '[data-cod="%s"]' % cod if cod else "")), p.wait_for_timeout(200))
    voci = lambda: {v["codice"]: v for v in (nel_db(p, P) or {}).get("voci", [])}
    da_fuori(p, P, {"voci": [{"id": "p4", "codice": "K05", "testo": "Regola dettata in chat", "valore": {"x": 1}}], "ultimo": 4, "campoNuovo": 7})
    p.click("#apriPers")
    p.wait_for_timeout(200)
    if p.locator(".reg").count() != 9 or "Regola dettata in chat" not in p.inner_text("#vista"):
        manca.append("«Personalizza» non mostra le nove regole principali e quelle dettate in chat")
    atto("apri", "K12")
    p.fill("#rv-soglia", "60")
    da_fuori(p, "verifiche/v/valutazioni/D03", {"toccato": 5})      # Claude scrive mentre si modifica una regola
    if p.input_value("#rv-soglia") != "60":
        manca.append("la regola che si sta modificando si perde quando Claude scrive")
    guasto(p, "impostazioni")
    atto("salva", "K12")
    guasto(p, None)
    if not p.locator("#rv-soglia").count() or p.input_value("#rv-soglia") != "60":
        manca.append("una regola non salvata per un errore si perde")
    atto("salva", "K12")
    k = voci().get("K12", {})
    if k.get("valore") != {"punti": 2, "su": 15, "soglia": 60} or "al 60%" not in k.get("testo", "") or k.get("id") != "p5" or "K05" not in voci() or nel_db(p, P).get("campoNuovo") != 7:
        manca.append("la regola della formattazione non si salva bene, o si perdono le altre: %s" % nel_db(p, P))
    atto("no", "K12")
    if voci().get("K12", {}).get("valore") != {"punti": 0}:
        manca.append("«Non la valuto» non si salva")
    atto("togli", "K12")
    atto("apri", "K16")
    atto("salva", "K16")
    if "K12" in voci() or "K16" in voci():
        manca.append("tra le preferenze resta una regola uguale a quella del plugin")
    atto("apri", "C08")
    for frase in ("", "Commento del docente."):                      # la frase si cambia, ma deve parlare dell'IA
        p.fill("#rv-frase", frase)
        atto("salva", "C08")
        if "C08" in voci():
            manca.append("la frase sull'IA si può togliere: %r" % frase)
    p.fill("#rv-frase", "Commento scritto con l'IA e rivisto da me.")
    atto("salva", "C08")
    p.uncheck("#pf-codice")
    p.wait_for_timeout(200)
    if p.locator(".reg").count() != 5:
        manca.append("senza domande di programmazione restano le regole sul codice")
    p.check("#pf-codice")
    p.click("#indietro")
    p.wait_for_timeout(200)
    if not p.evaluate("htmlCommento({commento: 'x'})").startswith("<p><em>Commento scritto con l'IA"):
        manca.append("il commento copiato non ha la frase scelta dal docente")
    da_fuori(p, P, {"voci": [{"id": "p9", "codice": "K03", "testo": "Voto esatto", "valore": {"voto": "esatto"}}]})
    if p.evaluate("votoDi('AL-IU').voto") != p.evaluate("votoDi('AL-IU').esatto"):
        manca.append("l'arrotondamento del voto scelto dal docente non si applica")
    da_fuori(p, P, {"voci": []})
    manca += griglie_correzioni(p)
    # il metro della verifica
    p.click('#viste button[data-vista="domanda"]')
    p.click("#metro summary")
    p.check("#m-rec")
    p.wait_for_timeout(200)
    p.fill("#m-testo", "Le date senza apici non tolgono punti")
    guasto(p, "verifiche/v")
    p.click("#m-agg")
    p.wait_for_timeout(200)
    guasto(p, None)
    if p.input_value("#m-testo") != "Le date senza apici non tolgono punti":
        manca.append("un criterio non salvato per un errore si perde")
    p.click("#m-agg")
    p.wait_for_timeout(200)
    m = nel_db(p, "verifiche/v").get("metro", {})
    if not m.get("recupero") or [v["testo"] for v in m.get("voci", [])] != ["Le date senza apici non tolgono punti"] or not m.get("daRiapplicare"):
        manca.append("il metro della verifica non si salva: %s" % m)
    da_fuori(p, "verifiche/v", {"metro": {"daRiapplicare": False, "voci": m["voci"] + [{"codice": "K12", "testo": "Soglia al 50%", "valore": {"soglia": 50}}]}})
    if "Soglia al 50%" not in p.inner_text("#metro") or p.evaluate("valori('K12').soglia") != 50 or p.evaluate("valori('K12', true).soglia") != 80:
        manca.append("il metro scritto da Claude non compare, o non vince sulle regole generali")
    p.click('[data-m-togli="0"]')
    p.wait_for_timeout(200)
    if [v["testo"] for v in nel_db(p, "verifiche/v")["metro"]["voci"]] != ["Soglia al 50%"]:
        manca.append("«Togli» nel metro toglie il criterio sbagliato")
    return manca


def griglie_correzioni(p):
    """Le griglie del docente: si creano, si usano su una verifica, e la griglia compilata ha i loro livelli."""
    manca, G = [], "impostazioni/griglie"
    fai = lambda s: (p.click(s), p.wait_for_timeout(200))
    fai("#apriPers")
    fai("[data-gm=vedi][data-id=plugin]")
    if p.locator(".gr-vedi td").count() < 24 or "Scrittura di codice" not in p.inner_text(".gr-vedi") or "Esercizi:" in p.inner_text(".gr-vedi"):
        manca.append("«Vedi» non mostra la griglia del plugin")
    fai("[data-gm=vedi][data-id=plugin]")
    if p.locator(".gr-vedi").count():
        manca.append("«Chiudi» non chiude la griglia")
    fai("[data-gm=nuova]")
    fai("#ge-salva")
    if "nome alla griglia" not in p.inner_text("#vista") or nel_db(p, G):
        manca.append("si può salvare una griglia senza nome")
    p.fill("#ge-nome", "Verifica di lingua")
    p.fill("#ge-usa", "le verifiche di lettura")
    p.fill("#ge-area-0", "Comprensione")
    p.fill("#ge-d-0-4", "Capisce tutto")
    fai("[data-gl-atto=togli][data-gk='1']")
    fai("[data-gl-atto=togli][data-gk='1']")
    p.fill("#gl-nome-0", "Iniziale")
    p.fill("#gl-fino-0", "59")
    fai("#ge-agg")
    p.fill("#ge-area-1", "Lessico")
    da_fuori(p, "verifiche/v/valutazioni/D03", {"toccato": 8})
    if p.input_value("#ge-area-1") != "Lessico" or p.input_value("#gl-fino-0") != "59":
        manca.append("la griglia in scrittura si perde quando Claude scrive")
    fai("#indietro")
    if not p.locator("#ge-nome").count():
        manca.append("si esce dalla griglia non salvata senza avviso")
    guasto(p, "impostazioni")
    fai("#ge-salva")
    guasto(p, None)
    if not p.locator("#ge-nome").count():
        manca.append("una griglia non salvata per un errore si perde")
    fai("#ge-salva")
    g = ((nel_db(p, G) or {}).get("griglie") or [{}])[0]
    if g.get("usaPer") != "le verifiche di lettura" or "Per: le verifiche di lettura" not in p.inner_text("#vista"):
        manca.append("non si salva o non si vede per quali verifiche è la griglia")
    if g.get("id") != "g1" or [r["area"] for r in g.get("righe", [])] != ["Comprensione", "Lessico"] or g["righe"][0]["descrittori"] != ["", "", "Capisce tutto"] \
            or [g["livelli"][0]["nome"], g["livelli"][0]["fino"], len(g["livelli"])] != ["Iniziale", 59, 3]:
        manca.append("la griglia del docente non si salva bene: %s" % g)
    fai("[data-gm=vedi][data-id=g1]")
    if "Capisce tutto" not in p.inner_text(".gr-vedi") or "Iniziale" not in p.inner_text(".gr-vedi"):
        manca.append("«Vedi» non mostra descrittori e livelli della griglia del docente")
    fai("[data-gm=pre]")
    fai("[data-gm=plugin]")
    p.fill("#ge-nome", "Programmazione mia")
    fai("#ge-salva")
    d = nel_db(p, G)
    if d.get("predefinita") != "g1" or [x["id"] for x in d["griglie"]] != ["g1", "g2"] or len(d["griglie"][1]["righe"]) != 4 or d["griglie"][1]["livelli"]:
        manca.append("griglia predefinita o copia della griglia del plugin non salvate bene")
    fai("#indietro")
    fai('#viste button[data-vista="feedback"]')
    p.evaluate("document.querySelector('#gr-pan').open = true")
    p.select_option("#gr-mia", "g2")                  # nata da quella del plugin: le domande vanno da sole al loro posto
    p.wait_for_timeout(300)
    if p.evaluate("grigliaDi(null).senzaRiga.length") or p.evaluate("grigliaDi(null).totale") != p.evaluate("massimo()"):
        manca.append("la griglia nata da quella del plugin lascia domande senza competenza")
    p.select_option("#gr-mia", "g1")
    p.wait_for_timeout(300)
    if not p.evaluate("grigliaDi(null).senzaRiga.length"):
        manca.append("le domande senza competenza non sono segnalate")
    primo = p.locator("[data-gr-pos]").first
    primo.select_option("0")
    p.wait_for_timeout(300)
    v = nel_db(p, "verifiche/v")["griglia"]
    testo = p.evaluate("feedbackDi('AL-IU').testo")
    if len(v["livelli"]) != 3 or v["nome"] != "Verifica di lingua" or len(v["righe"][0]["pos"]) != 1 or "Insufficiente" in p.evaluate("feedbackDi('AL-IU').html") or "Iniziale" not in testo:
        manca.append("la griglia compilata non usa i livelli del docente: %s" % testo[-300:])
    p.evaluate("document.querySelector('#gr-auto').click()")
    p.wait_for_timeout(200)
    if "Buono (4)" not in p.evaluate("feedbackDi('AL-IU').html"):
        manca.append("tornando alla proposta automatica restano i livelli del docente")
    return manca


def salvataggi_correzioni(p):
    manca, R = [], "verifiche/v/resoconti/"
    vista = lambda v: (p.click('#viste button[data-vista="%s"]' % v), p.wait_for_timeout(200))
    for doc in ("studenti", "feedback"):
        da_fuori(p, R + doc, {"righe": {"AL-IU": {"testo": "Testo di Claude"}, "FI-RO": {"testo": "Altro testo"}}})
    # un resoconto in scrittura resta aperto se Claude scrive altre righe, e salvarlo non tocca gli altri
    vista("studente")
    p.click("[data-res=stud]")
    p.fill("#rt-stud", "Bozza mia")
    da_fuori(p, "verifiche/v/valutazioni/D03", {"toccato": 1})
    if not p.locator("#rt-stud").is_visible() or p.input_value("#rt-stud") != "Bozza mia":
        manca.append("il resoconto che si sta scrivendo si perde quando Claude scrive altre righe")
    guasto(p, "resoconti")
    p.click("[data-res=stud]")
    p.wait_for_timeout(200)
    guasto(p, None)
    if len(nel_db(p, R + "studenti")["righe"]) != 2 or p.input_value("#rt-stud") != "Bozza mia":
        manca.append("un salvataggio non riuscito del resoconto cancella gli altri o perde il testo")
    p.click("[data-res=stud]")
    p.wait_for_timeout(300)
    if not any(r["testo"] == "Bozza mia" for r in nel_db(p, R + "studenti")["righe"].values()):
        manca.append("il resoconto non si salva")
    # un commento che non si salva resta nella casella e si riprova da solo
    vista("domanda")
    casella = p.locator(".in-comm").first
    ident = casella.get_attribute("data-id")
    doc, chi = ident.split("__")
    guasto(p, "valutazioni")
    casella.fill("Commento da non perdere")
    p.wait_for_timeout(800)
    guasto(p, None)
    da_fuori(p, "verifiche/v/valutazioni/" + doc, {"toccato": 2})
    if p.input_value('[id="c-%s"]' % ident) != "Commento da non perdere":
        manca.append("un commento non salvato per un errore si perde")
    p.wait_for_timeout(5200)
    if nel_db(p, "verifiche/v/valutazioni/" + doc)["righe"][chi]["commento"] != "Commento da non perdere":
        manca.append("un commento non salvato per un errore non viene salvato di nuovo")
    # la griglia torna a quella automatica
    vista("feedback")
    p.evaluate("salvaGrigliaVerifica(grBase())")
    p.wait_for_timeout(200)
    p.evaluate("document.querySelector('#gr-auto').click()")
    p.wait_for_timeout(200)
    if (nel_db(p, "verifiche/v").get("griglia") or {}).get("righe"):
        manca.append("«Torna alla proposta automatica» non toglie la griglia salvata")
    if p.evaluate("quanteVarianti({testi: ['Il tag è {a; b}.', 'Il tag è {b; a}.']})") != 1:
        manca.append("i menù mescolati contano come varianti")
    # eliminando la verifica non resta niente degli studenti
    vista("riep")
    p.click("#elimina")
    p.click("#elimina-ok")
    p.wait_for_timeout(500)
    resti = [k for k in p.evaluate("Object.keys(window.__db)") if k.startswith("verifiche/v")]
    if resti:
        manca.append("eliminando la verifica restano: " + ", ".join(resti))
    return manca


def percorso_tracce(p):
    manca, visti = [], set()
    p.evaluate("location.hash = 't1'")
    p.wait_for_timeout(300)
    n = p.locator("[data-tab]").count()
    if not n:
        manca.append("la scheda della traccia non si apre")
    for i in range(n):
        p.locator("[data-tab]").nth(i).click()
        p.wait_for_timeout(150)
        visti |= link_visibili(p)
    if "https://claude.ai/code/session_prova" not in visti:
        manca.append("il link alla chat della traccia deve essere quello salvato: l'app non apre claude.ai/cowork da una pagina")
    if "piattaforma di streaming" not in p.inner_text("#main").lower():
        manca.append("nella scheda non si vede il titolo della traccia")
    manca += ipotesi_soluzione(p)
    manca += salvataggi_tracce(p)
    p.evaluate("location.hash = 'nuova'")
    p.wait_for_timeout(200)
    return manca


def ipotesi_soluzione(p):
    """Le ipotesi stanno sia nel campo sia in testa alla documentazione: nella vista «Soluzione» si vedono una volta."""
    da_fuori(p, "tracce/t1", {"soluzione": {
        "generata": "2026-12-22T10:00:00Z", "ipotesi": ["Un film ha una sola lingua."], "schema": "Film(**codice**, titolo)", "query": [],
        "documentazione": "## Ipotesi aggiuntive\n\n- Un film ha una sola lingua.\n- Un abbonamento ha una sola carta.\n\n"
                          "## Entità\n\n| Entità | Descrizione |\n|---|---|\n| Film | Un film del catalogo |\n"}})
    p.click("[data-tab=soluzione]")
    p.wait_for_timeout(200)
    testo, manca = p.inner_text("#main"), []
    if [testo.count(x) for x in ("Un film ha una sola lingua", "Un abbonamento ha una sola carta", "Un film del catalogo")] != [1, 1, 1]:
        manca.append("nella vista «Soluzione» le ipotesi si ripetono, o manca una parte della documentazione")
    return manca


def salvataggi_tracce(p):
    manca, T = [], "tracce/t1"
    salva = lambda attesa=300: (p.locator("[data-act=salva]").first.click(), p.wait_for_timeout(attesa))
    scheda = lambda x: (p.click("[data-tab=%s]" % x), p.wait_for_timeout(150))
    seconda = nel_db(p, T)["testo"]["query"][1]["testo"]
    # riduzioni PDP: seguono la query spostata, e una riduzione tolta resta tolta
    scheda("uscite")
    p.fill('[data-rid="query.2"]', "Riduzione della seconda")
    p.fill('[data-rid="query.1"]', "Riduzione da togliere")
    salva()
    p.fill('[data-rid="query.1"]', "")
    salva()
    if nel_db(p, T)["pdp"]["riduzioni"].get("query.1"):
        manca.append("una riduzione PDP tolta torna dopo il salvataggio")
    scheda("traccia")
    p.click('[data-qsu="1"]')
    salva()
    d = nel_db(p, T)
    if d["testo"]["query"][0]["testo"] != seconda or d["pdp"]["riduzioni"].get("query.1") != "Riduzione della seconda" or d["pdp"]["riduzioni"].get("query.2"):
        manca.append("spostando una query la sua riduzione PDP resta sull'altra")
    # griglia: dalle righe si torna ai pesi
    scheda("uscite")
    p.click("[data-act=gr-personalizza]")
    salva()
    p.click("[data-act=gr-pesi]")
    salva()
    if nel_db(p, T)["griglia"].get("righe"):
        manca.append("«Torna alla griglia dai pesi» non toglie le righe salvate")
    # griglia con i livelli del docente: si tolgono, si cambiano e restano quelli
    p.click("[data-act=gr-personalizza]")
    p.click(".gr-liv > summary")
    p.click('[data-gl-atto=togli][data-gk="1"]')
    p.fill("#gl-nome-0", "Da rivedere")
    p.fill("#gl-fino-0", "55")
    p.fill("#gl-fino-1", "20")
    p.locator("#gl-fino-1").blur()                   # non può scendere sotto il livello prima: torna com'era
    p.wait_for_timeout(200)
    salva()
    g = nel_db(p, T)["griglia"]
    if [x.get("fino") for x in g.get("livelli") or []] == [] or g["livelli"][0] != {"nome": "Da rivedere", "fino": 55} or len(g["livelli"]) != 4 \
            or g["livelli"][1]["fino"] != 70 or any(len(r["descrittori"]) != 4 for r in g["righe"] if r["descrittori"]):
        manca.append("i livelli della griglia della traccia non si salvano bene: %s" % g.get("livelli"))
    p.click("[data-act=gr-pesi]")
    salva()
    if nel_db(p, T)["griglia"].get("livelli"):
        manca.append("«Torna alla griglia dai pesi» non toglie i livelli del docente")
    # Claude cambia un'altra parte; poi il salvataggio non riesce
    scheda("traccia")
    p.fill("#b-realta", "Una realtà nuova")
    da_fuori(p, T, {"titolo": "Titolo di Claude"})
    salva()
    d = nel_db(p, T)
    if d["titolo"] != "Titolo di Claude" or d["testo"]["realta"] != "Una realtà nuova":
        manca.append("salvando la traccia si perde quello che Claude ha cambiato nel frattempo")
    p.fill("#b-titolo", "Titolo da non perdere")
    guasto(p, "tracce/")
    salva(4600)
    guasto(p, None)
    if p.input_value("#b-titolo") != "Titolo da non perdere" or "Traccia salvata" in p.inner_text("#slot-toast"):
        manca.append("se il salvataggio della traccia non riesce si perde il testo o si legge «Traccia salvata»")
    salva()
    # sessione interrotta, e conferma di eliminazione visibile
    da_fuori(p, T, {"inLavorazione": "2026-01-01T10:00:00Z"})
    if not p.locator("[data-act=sblocca]").count():
        return manca + ["una traccia con la sessione interrotta non si può sbloccare"]
    p.click("[data-act=sblocca]")
    p.wait_for_timeout(200)
    if nel_db(p, T)["inLavorazione"]:
        manca.append("«Sblocca la traccia» non toglie inLavorazione")
    p.locator("summary", has_text="Archivia o elimina").click()
    p.click("[data-act=elimina-chiedi]")
    if not p.locator(".conferma").is_visible():
        manca.append("la conferma di eliminazione resta nascosta")
    return manca


def percorso_mappe(p):
    prima = leggi(SKILL / "mappe-prerequisiti" / "references" / "esempio-html.json")
    testo = p.content()
    titoli = [n.get("titolo") or n.get("t") or "" for n in prima["nodi"]]
    manca = [] if any(t and t in testo for t in titoli) else ["la mappa di esempio non viene disegnata"]
    # si scrive durante un salvataggio lento e si cambia subito mappa
    p.evaluate("() => { window.__lento = 500; }")
    p.select_option("#pick", "html")
    p.wait_for_timeout(200)
    p.fill("#m-desc", "Prima")
    p.wait_for_timeout(1000)
    p.fill("#m-desc", "Scritta durante il salvataggio")
    p.select_option("#pick", "altra")
    p.wait_for_timeout(1800)
    if nel_db(p, "gerarchie/html")["descrizione"] != "Scritta durante il salvataggio" or p.input_value("#m-titolo") != "Un'altra mappa":
        manca.append("cambiando mappa durante un salvataggio si perde quello che si è scritto")
    return manca


PAGINE = [
    ("Bozze dei quiz", "progettazione-quiz/assets/dashboard.html", seme_quiz, percorso_bozze),
    ("Correzione verifiche", "correzione-verifiche/assets/dashboard-correzioni.html", seme_verifica, percorso_correzioni),
    ("Tracce di progettazione", "tracce-progettazione/assets/dashboard-tracce.html",
     lambda: {"tracce/t1": dict(leggi(DATI / "traccia.json"), id="t1", stato="da-rivedere", sessione="https://claude.ai/code/session_prova", creato="2026-12-22T10:00:00",
                                aggiornato="2026-12-22T10:00:00", archiviata=False)}, percorso_tracce),
    ("Mappe dei prerequisiti", "mappe-prerequisiti/assets/editor.html",
     lambda: {"gerarchie/html": dict(leggi(SKILL / "mappe-prerequisiti" / "references" / "esempio-html.json"),
                                     creato="2026-12-22T10:00:00", aggiornato="2026-12-22T10:00:00", archiviato=False),
              "gerarchie/altra": {"titolo": "Un'altra mappa", "descrizione": "", "vincoli": True, "nodi": [{"id": "v1", "titolo": "Voce", "sotto": "", "tipo": "scrivere", "pre": []}],
                                  "creato": "2026-12-21T10:00:00", "aggiornato": "2026-12-21T10:00:00", "archiviato": False}}, percorso_mappe),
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
