"""Controlli delle altre skill: li lancia prova_tutto.py, non si usano da soli.

Ogni funzione controllo_… restituisce una lista di messaggi; lista vuota = controllo superato.
I dati di prova stanno in dati/ e sono inventati: nessuna risposta di studenti veri.
"""
import copy
import json
import pathlib
import re
import subprocess
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET
import zipfile

RADICE = pathlib.Path(__file__).resolve().parents[2]
SKILL = RADICE / "plugins" / "moodle-quiz-generator" / "skills"
PROVE = RADICE / "sviluppo" / "prove"
EXPORT, DATI, ATTESO = PROVE / "export", PROVE / "dati", PROVE / "atteso"
CORREGGI = "   CHE COSA FARE: è quasi sempre un errore nella modifica appena fatta. Leggi il messaggio e correggi la modifica."


def nuova_cartella(nome):
    return pathlib.Path(tempfile.mkdtemp(prefix="prova-%s-" % nome))


def lancia(skill, script, *argomenti):
    """Esegue uno script del plugin (Python o Node). Restituisce (riuscito, testo stampato)."""
    p = SKILL / skill / "scripts" / script
    programma = "node" if script.endswith(".js") else sys.executable
    r = subprocess.run([programma, str(p)] + [str(a) for a in argomenti], capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def fallito(che_cosa, messaggi):
    return "%s: lo script si è fermato. Ultime righe:\n      %s\n%s" % (
        che_cosa, "\n      ".join(messaggi.strip().splitlines()[-8:]), CORREGGI)


def scrivi(percorso, dati):
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.write_text(json.dumps(dati, ensure_ascii=False), encoding="utf-8")


def leggi(percorso):
    return json.loads(pathlib.Path(percorso).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ rimandi tra i file delle skill
def controllo_rimandi():
    """Le cartelle citate esistono, e ogni sezione citata come `file.md`, «Sezione» si trova in quel file."""
    problemi = []
    testi = {p: p.read_text(encoding="utf-8") for p in SKILL.rglob("*.md")}

    def nudo(t):
        return re.sub(r"[*`]", "", t).lower()

    def titoli(t):                                   # i titoli e i grassetti: lì comincia una sezione o un paragrafo con nome
        return "\n".join(nudo(x) for x in re.findall(r"^#+ .*$|\*\*.+?\*\*", t, flags=re.M))
    for md, t in sorted(testi.items()):
        skill = SKILL / md.relative_to(SKILL).parts[0]
        for cart in sorted(set(re.findall(r"^\| `(\w+)/`", t, flags=re.M))):
            if not (skill / cart).is_dir():
                problemi.append("%s cita la cartella `%s/`, che nella skill non c'è.\n   CHE COSA FARE: togli la riga o "
                                "correggi il nome." % (md.relative_to(SKILL), cart))
        for nome, sezione in re.findall(r"`(?:references/)?([\w\-]+\.md)`(?: di `[\w\-]+`)?\)?, «([^»]+)»", t):
            candidati = [x for p, x in testi.items() if p.name == nome]
            if candidati and not any(nudo(sezione).rstrip(".") in titoli(x) for x in candidati):
                problemi.append("%s rimanda a «%s» di %s, che non c'è.\n   CHE COSA FARE: la sezione è stata rinominata o "
                                "spostata? Correggi il rimando." % (md.relative_to(SKILL), sezione, nome))
    return problemi


# ------------------------------------------------------------------ dal database ai file
def controllo_dati_dashboard():
    """dati_dashboard.py: dai file di db_list e db_get alla stessa esportazione, e ritorno con le versioni."""
    d = nuova_cartella("dati")

    def salvato(nome, documenti):                    # come li scrive lo strumento con as_file
        f = d / nome
        f.write_text("".join(json.dumps({"notice": "…", "data": x, "id": i, "updatedAt": "", "version": v}, ensure_ascii=False)
                             + "\n" for i, x, v in documenti), encoding="utf-8")
        return f
    righe = [(p.stem, leggi(p), n + 1) for n, p in enumerate(sorted(EXPORT.glob("quiz/prova/domande/*.json")))]
    quiz = salvato("quiz.txt", [("prova", leggi(EXPORT / "quiz" / "prova.json"), 7)])
    pagine = [salvato("p1.txt", righe[:25]), salvato("p2.txt", righe[25:])]
    usc = d / "export"
    scrivi(usc / "quiz" / "prova" / "domande" / "r99.json", {"pos": "eliminata"})     # avanzo di un'esportazione precedente
    ok, msg = lancia("materiali-moodle", "dati_dashboard.py", usc, "quiz/prova=%s" % quiz,
                     *["quiz/prova/domande=%s" % p for p in pagine])
    if not ok:
        return [fallito("dati_dashboard.py", msg)]
    problemi = []
    prodotti = {p.relative_to(usc).as_posix(): leggi(p) for p in usc.rglob("*.json") if p.name != "versioni.json"}
    attesi = {p.relative_to(EXPORT).as_posix(): leggi(p) for p in [EXPORT / "quiz" / "prova.json"] + sorted(EXPORT.glob("quiz/prova/domande/*.json"))}
    if prodotti != attesi:
        problemi.append("dati_dashboard.py scrive un'esportazione diversa dai documenti del database.\n" + CORREGGI)
    ok, msg = lancia("materiali-moodle", "dati_dashboard.py", "--carica=%s" % usc, "--versioni=%s" % usc)
    voci = [v for r in msg.splitlines() if r.startswith("[") for v in json.loads(r)] if ok else []
    if {v["path"]: v.get("ifVersion") for v in voci} != dict([("quiz/prova", 7)] + [("quiz/prova/domande/" + i, v) for i, _, v in righe]):
        problemi.append("dati_dashboard.py --carica non elenca tutti i documenti con la loro versione.\n" + CORREGGI)
    grande = d / "grande.txt"
    grande.write_text(json.dumps({"id": "r01", "tooLarge": True, "version": 1}) + "\n", encoding="utf-8")
    if lancia("materiali-moodle", "dati_dashboard.py", d / "e2", "quiz/prova/domande=%s" % grande)[0]:
        problemi.append("dati_dashboard.py accetta un documento senza dati: il quiz uscirebbe con una riga in meno.\n" + CORREGGI)
    return problemi


# ------------------------------------------------------------------ importazione e copia PDP
def _genera(quiz, cartella, *opzioni):
    return lancia("materiali-moodle", "genera_quiz.py", EXPORT, quiz, cartella, "--nome=" + quiz, *opzioni)


def controllo_importazione():
    """Un backup generato, importato di nuovo, dà le stesse righe (posizione, tipologia, punti, titolo, pagina)."""
    problemi = []
    for q in ("prova", "verprova"):
        d = nuova_cartella("importa")
        ok, msg = _genera(q, d)
        if not ok:
            return [fallito("Generazione di «%s»" % q, msg)]
        ok, msg = lancia("materiali-moodle", "importa_mbz.py", d / (q + ".mbz"), d / "imp", "--id=" + q)
        if not ok:
            problemi.append(fallito("Importazione di «%s»" % q, msg))
            continue

        def chiave(r):
            return (r.get("pos"), float(r.get("punti") or 0), r.get("titolo"), r.get("tag") or None)
        prima = sorted(map(chiave, map(leggi, EXPORT.glob("quiz/%s/domande/*.json" % q))), key=str)
        dopo = sorted(map(chiave, map(leggi, (d / "imp").glob("quiz/%s/domande/*.json" % q))), key=str)
        if prima != dopo:
            diverse = [str(x) for x in dopo if x not in prima][:6] + ["manca " + str(x) for x in prima if x not in dopo][:6]
            problemi.append("Importando il backup di «%s» le righe cambiano:\n      %s\n%s" % (q, "\n      ".join(diverse), CORREGGI))
    return problemi


def controllo_pdp():
    """La copia PDP ha la dichiarazione in apertura, le domande tolte a 0 punti e le altre con i loro punti."""
    d = nuova_cartella("pdp")
    ok, msg = _genera("verprova", d, "--banca-note=%s" % (DATI / "banca-note.json"))
    if not ok:
        return [fallito("Generazione di «verprova» con la domanda delle note", msg)]
    ok, msg = lancia("materiali-moodle", "crea_pdp.py", d / "verprova.mbz", DATI / "banca-pdp.json", d / "pdp.mbz", "--togli=T1")
    if not ok:
        return [fallito("Copia PDP", msg)]
    slot = _slot(d / "pdp.mbz")
    punti = [p for _, p in sorted(slot)]
    if punti != [0, 0, 0, 0, 0, 60]:                 # dichiarazione, note, istruzioni, riduzione, T1 tolta, E1
        return ["La copia PDP del quiz di prova ha questi punti, slot per slot: %s. Attesi: dichiarazione, note, istruzioni, "
                "descrizione della riduzione e domanda tolta a 0 punti, poi 60.\n%s" % (punti, CORREGGI)]
    return []


def _slot(mbz):
    with tarfile.open(mbz) as t:
        nome = next(n for n in t.getnames() if n.endswith("quiz.xml"))
        r = ET.fromstring(t.extractfile(nome).read())
    return [(int(q.findtext("slot")), float(q.findtext("maxmark"))) for q in r.iter("question_instance")]


# ------------------------------------------------------------------ correzione delle verifiche
def _verifica_finta():
    """La verifica come la salva «Nuova correzione»: domande con le tracce, valutazioni con le risposte."""
    caso = leggi(DATI / "correzione.json")
    righe = {p.stem: leggi(p) for p in EXPORT.glob("quiz/prova/domande/*.json")}
    d = nuova_cartella("correzione")
    for n, rid in enumerate(caso["righe"], 1):
        did = "D%02d" % n
        scrivi(d / "verifiche/v/domande" / (did + ".json"), {"n": n, "breve": did, "titolo": did, "max": None, "tipo": "manuale",
                                                              "criteri": "", "testi": [righe[rid]["traccia"]]})
        scrivi(d / "verifiche/v/valutazioni" / (did + ".json"), {"righe": {
            k: {"s": k.replace("-", " "), "ord": o, "risposta": r[n - 1], "variante": 0, "esito": "in attesa", "auto": None,
                "punti": None, "commento": "", "inserito": False} for o, (k, r) in enumerate(caso["studenti"].items())}})
    scrivi(d / "versioni.json", {"verifiche/v/%s/D%02d" % (c, n): 3 for c in ("domande", "valutazioni") for n in range(1, len(caso["righe"]) + 1)})
    return caso, d


def controllo_correzione():
    """Tutta la correzione su una classe finta: abbinamento, codice rieseguito, proposte, totali, somiglianze."""
    caso, ver = _verifica_finta()
    lav = nuova_cartella("lavoro")
    quiz = ["--dashboard=%s" % EXPORT, "--quiz=prova"]
    ok, msg = lancia("correzione-verifiche", "leggi_export.py", ver, lav, *quiz)
    if not ok:
        return [fallito("leggi_export.py", msg)]
    problemi = []
    abbinate = [x["riga"] for _, x in sorted(leggi(lav / "dati.json")["domande"].items(), key=lambda x: int(x[0]))]
    if abbinate != caso["righe"]:
        problemi.append("leggi_export.py abbina le domande a righe sbagliate: %s invece di %s.\n%s" % (abbinate, caso["righe"], CORREGGI))
    ok, msg = lancia("correzione-verifiche", "esegui_risposte.py", lav, *quiz)
    if not ok:
        return problemi + [fallito("esegui_risposte.py", msg)]
    esiti = {k: {s: [v["auto"], v["esito"]] for s, v in e["studenti"].items()} for k, e in leggi(lav / "esiti.json").items()}
    if esiti != caso["esiti"]:
        diversi = ["D%s %s: %s invece di %s" % (k, s, esiti.get(k, {}).get(s), v) for k, e in caso["esiti"].items()
                   for s, v in e.items() if esiti.get(k, {}).get(s) != v]
        problemi.append("esegui_risposte.py dà esiti diversi da quelli attesi:\n      %s\n%s" % ("\n      ".join(diversi[:10]) or "domande in più", CORREGGI))
    for n in range(1, len(caso["righe"]) + 1):       # proposte finte: il punteggio automatico, o metà dei punti
        k = str(n)
        punti = float(leggi(lav / "dati.json")["domande"][k]["punti"])
        voti = {s: [esiti[k][s][0] if k in esiti else punti / 2, "commento"] for s in caso["studenti"]}
        scrivi(lav / "voti" / ("D%02d.json" % n), {"criteri": "criteri", "voti": voti})
    ok, msg = lancia("correzione-verifiche", "prepara_revisione.py", lav, "--id=v", "--unisci=%s" % ver)
    if not ok:
        return problemi + [fallito("prepara_revisione.py", msg)]
    voci = [v for r in msg.splitlines() if r.startswith("[") for v in json.loads(r)]
    if len(voci) != 2 * len(caso["righe"]) or any(v.get("ifVersion") != 3 for v in voci):
        problemi.append("prepara_revisione.py --unisci non stampa tutte le voci con la versione letta.\n" + CORREGGI)
    ok, msg = lancia("correzione-verifiche", "riepilogo.py", lav / "revisione")
    if not ok:
        return problemi + [fallito("riepilogo.py", msg)]
    totali = {r.split()[0] + "-" + r.split()[1]: r.split()[-2:] for r in msg.splitlines()[1:1 + len(caso["studenti"])]}
    if totali != caso["totali"]:
        problemi.append("riepilogo.py dà totali e voti diversi: %s invece di %s.\n%s" % (totali, caso["totali"], CORREGGI))
    ok, msg = lancia("correzione-verifiche", "controlla_somiglianze.py", lav / "revisione", "--uscita=%s" % (lav / "cand.json"), *quiz)
    if not ok:
        problemi.append(fallito("controlla_somiglianze.py", msg))
    elif not all(s in json.dumps(leggi(lav / "cand.json")) for s in caso["somiglianti"]):
        problemi.append("controlla_somiglianze.py non trova più le due risposte con lo stesso errore raro.\n" + CORREGGI)
    return problemi


# ------------------------------------------------------------------ diagrammi, tracce, mappe, database
def testo_diagrammi():
    """(problemi, documentazione e schema di tutti gli esempi di diagrammi-er)."""
    problemi, testo = [], ""
    for er in sorted((SKILL / "diagrammi-er" / "esempi").glob("*.er")):
        d = nuova_cartella("er")
        ok, msg = lancia("diagrammi-er", "soluzione.py", er, d, "--file=md,html")
        if not ok:
            problemi.append(fallito("soluzione.py con %s" % er.name, msg))
            continue
        for f in d.glob("*.drawio"):
            ET.parse(f)
        for est in ("drawio", "png", "html"):
            if not list(d.glob("*." + est)):
                problemi.append("soluzione.py con %s non produce il file .%s.\n%s" % (er.name, est, CORREGGI))
        testo += "=== %s ===\n%s\n" % (er.name, (d / (er.stem + ".md")).read_text(encoding="utf-8").strip())
    return problemi, testo


def controllo_diagrammi():
    """Gli esempi di diagrammi-er danno diagramma, documentazione e schema relazionale attesi."""
    problemi, testo = testo_diagrammi()
    return problemi or confronta_atteso("diagrammi-er.txt", testo)


def confronta_atteso(nome, testo):
    import prova_tutto
    f = ATTESO / nome
    atteso = f.read_text(encoding="utf-8") if f.exists() else ""
    if atteso == testo:
        return []
    return ["Il risultato è diverso da atteso/%s:\n%s\n   CHE COSA FARE: se la modifica NON doveva cambiarlo, è un errore: "
            "correggila. Altrimenti mostra la differenza all'utente e, con il suo ok, usa sviluppo/prove/aggiorna_atteso.py."
            % (nome, prova_tutto.differenza(atteso, testo, nome))]


def controllo_tracce():
    """Una traccia dà Word, Word PDP e HTML leggibili, con la griglia che fa 100."""
    d = nuova_cartella("tracce")
    ok, msg = lancia("tracce-progettazione", "uscite_traccia.js", DATI / "traccia.json", "--word", d / "v.docx", "--pdp", d / "p.docx",
                     "--html", d / "t.html", "--griglia")
    if not ok:
        return [fallito("uscite_traccia.js", msg)]
    problemi = []
    if not re.search(r"^Totale\s+100\b", msg, flags=re.M):
        problemi.append("La griglia della traccia di prova non fa 100 punti.\n" + CORREGGI)
    t = leggi(DATI / "traccia.json")
    frase = t["testo"]["query"][0]["testo"]
    for f in ("v.docx", "p.docx"):
        with zipfile.ZipFile(d / f) as z:
            for n in z.namelist():
                if n.endswith((".xml", ".rels")):
                    ET.fromstring(z.read(n))
            testo = "".join(ET.fromstring(z.read("word/document.xml")).itertext())
        if frase not in testo:
            problemi.append("Nel Word %s manca il testo della query.\n%s" % (f, CORREGGI))
        if f == "p.docx" and t["pdp"]["riduzioni"]["presentare.documentazione"] not in testo:
            problemi.append("Nel Word PDP manca la riduzione della documentazione.\n" + CORREGGI)
    if frase not in (d / "t.html").read_text(encoding="utf-8"):
        problemi.append("Nell'HTML per Moodle manca il testo della query.\n" + CORREGGI)
    return problemi


def controllo_mappe():
    """La mappa di esempio diventa un backup .mbz leggibile, anche dal documento salvato su file dallo strumento."""
    d = nuova_cartella("mappe")
    mappa = SKILL / "mappe-prerequisiti" / "references" / "esempio-html.json"
    scrivi(d / "salvata.txt", {"notice": "…", "data": leggi(mappa), "id": "html", "version": 1})
    problemi = []
    for nome, f in (("a", mappa), ("b", d / "salvata.txt")):
        ok, msg = lancia("mappe-prerequisiti", "crea_mbz.js", f, d / nome)
        mbz = list((d / nome).glob("*.mbz")) if ok else []
        if not mbz:
            problemi.append(fallito("crea_mbz.js", msg))
            continue
        try:
            with tarfile.open(mbz[0]) as t:
                xml = {n: t.extractfile(n).read() for n in t.getnames() if n.endswith(".xml")}
        except tarfile.ReadError:
            with zipfile.ZipFile(mbz[0]) as z:
                xml = {n: z.read(n) for n in z.namelist() if n.endswith(".xml")}
        for n, x in xml.items():
            ET.fromstring(x)
        if not any(n.endswith("data.xml") for n in xml):
            problemi.append("Nel backup della mappa manca l'attività Database.\n" + CORREGGI)
    return problemi


def controllo_database():
    """I database del catalogo si rigenerano identici dai loro modelli (gli stessi dati che hanno gli studenti)."""
    base = SKILL / "database-didattici"
    d = nuova_cartella("database")
    problemi = []
    for modello in sorted((base / "modelli").glob("*.py")):
        ok, msg = lancia("database-didattici", "costruisci.py", modello, "--tutte", "--uscita", d)
        if not ok:
            problemi.append(fallito("costruisci.py con %s" % modello.name, msg))
    for f in sorted((base / "database").rglob("*.sql")):
        nuovo = d / f.relative_to(base / "database")
        if nuovo.exists() and nuovo.read_text(encoding="utf-8") != f.read_text(encoding="utf-8"):
            problemi.append("Il database %s, rigenerato dal modello, è diverso da quello del catalogo.\n   CHE COSA FARE: se hai cambiato "
                            "il modello di proposito rigenera anche il catalogo, altrimenti correggi." % f.name)
        elif not nuovo.exists() and not problemi:
            problemi.append("Il database %s non viene rigenerato dal suo modello.\n%s" % (f.name, CORREGGI))
    return problemi
