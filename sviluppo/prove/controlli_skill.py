"""Controlli delle altre skill: li lancia prova_tutto.py, non si usano da soli.

Ogni funzione controllo_… restituisce una lista di messaggi; lista vuota = controllo superato.
I dati di prova stanno in dati/ e sono inventati: nessuna risposta di studenti veri.
"""
import base64
import copy
import hashlib
import io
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


# ------------------------------------------------------------------ catalogo delle tipologie
def controllo_catalogo():
    """Il catalogo scritto per Claude (catalogo.md) e quello della pagina (CAT_RAW) dicono le stesse cose; in una verifica
    i controlli di HTML e CSS sono nascosti se la riga non dice altro."""
    base, problemi = SKILL / "progettazione-quiz", []
    md = {}
    for r in re.findall(r"^\| `(\w+)` \|(.*)\|$", (base / "references" / "catalogo.md").read_text(encoding="utf-8"), flags=re.M):
        c = [x.strip() for x in r[1].split("|")]
        if len(c) == 6:
            md[r[0]] = (c[0], c[1], frozenset(c[3].split()))
    pagina = (base / "assets" / "dashboard.html").read_text(encoding="utf-8")
    righe = json.loads(re.search(r"const CAT_RAW=(\[.*?\n\]);", pagina, flags=re.S).group(1))
    html = {r[0]: (r[1], r[2], frozenset(r[4].split())) for r in righe}
    for k in sorted(set(md) | set(html)):
        if md.get(k) != html.get(k):
            problemi.append("La tipologia «%s» è diversa in catalogo.md e nella pagina (CAT_RAW di dashboard.html): nome, famiglia o "
                            "tipi di quiz.\n   CHE COSA FARE: scrivi la stessa cosa in tutti e due." % k)
    sys.path.insert(0, str(SKILL / "materiali-moodle" / "scripts"))
    import da_dashboard
    riga = leggi(EXPORT / "quiz" / "prova" / "domande" / "r36.json")
    riga["coderunner"] = "\n".join(x for x in riga["coderunner"].split("\n") if not x.startswith("controllo:"))
    for verifica, atteso in ((True, "nascosto"), (False, "visibile")):
        if da_dashboard.specifica_controllo(dict(riga), verifica)[0]["controllo"] != atteso:
            problemi.append("Esercizio con controllo senza «controllo:»: in %s deve essere %s.\n%s" % (
                "una verifica" if verifica else "un'esercitazione", atteso, CORREGGI))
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


# ------------------------------------------------------------------ casi difficili della produzione (dati/casi-produzione.json)
PIXEL = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def _casi(cambia=None):
    """Scrive il quiz dei casi difficili come esportazione, con la sua immagine. Restituisce la cartella."""
    d, casi = nuova_cartella("casi"), leggi(DATI / "casi-produzione.json")
    if cambia:
        cambia(casi["righe"])
    scrivi(d / "quiz" / "casi.json", casi["quiz"])
    for i, r in enumerate(casi["righe"], 1):
        scrivi(d / "quiz" / "casi" / "domande" / ("r%02d.json" % i), r)
    (d / "immagini-quiz").mkdir()
    (d / "immagini-quiz" / "figura.png").write_bytes(base64.b64decode(PIXEL))
    return d


def controllo_file_dashboard():
    """Immagini e file da scaricare: dalla cartella alla dashboard e ritorno, con gli errori detti chiaramente."""
    d, manca = _casi(lambda righe: righe[0].update(traccia=righe[0]["traccia"] + "\n\n[Il sito](sito-prova.zip) e [un link](https://example.com/a.zip)")), []
    zip_ = b"PK" + bytes(range(256)) * 1500
    (d / "immagini-quiz" / "sito-prova.zip").write_bytes(zip_)
    s = ("materiali-moodle", "immagini_dashboard.py", d, "casi")
    ok, msg = lancia(*s, d / "immagini-quiz", "--carica=%s" % (d / "carica.json"), "--scrivi=%s" % (d / "x"))
    gruppi = leggi(d / "carica.json")
    if ok or "prima --carica" not in msg or [x["name"] for g in gruppi for x in g] != ["figura.png"]:
        manca.append("lo .zip non va tra i file per upload_asset, e senza gli id delle immagini ci si ferma: " + msg)
    sha = hashlib.sha256(base64.b64decode(PIXEL)).hexdigest()
    (d / "ids.txt").write_text(sha[:12] + " abcdef0123456789\n", encoding="utf-8")
    ok, msg = lancia(*s, d / "immagini-quiz", "--ids=%s" % (d / "ids.txt"), "--scrivi=%s" % d)          # i documenti finiscono nell'esportazione, come se fossero stati scritti
    if not ok or len(list((d / "allegati").glob("*.json"))) != 3 or msg.find('"allegati/') > msg.find('"immagini/casi--sito-prova_zip"'):
        manca.append("i documenti dello .zip devono essere tre pezzi e poi l'indice: " + msg[-400:])
        return [fallito("File nella dashboard", "\n".join(manca))]
    ok, msg = lancia(*s, d / "nuova", "--prendi")
    if ok or "read_asset l'asset abcdef0123456789" not in msg:
        manca.append("se un'immagine non è stata scaricata va detto quale asset serve: " + msg)
    (d / "scaricate").mkdir()
    (d / "scaricate" / "blob-1.bin").write_bytes(base64.b64decode(PIXEL))
    ok, msg = lancia(*s, d / "nuova", "--prendi", "--scaricate=%s" % (d / "scaricate"))
    if not ok or (d / "nuova" / "sito-prova.zip").read_bytes() != zip_ or not (d / "nuova" / "figura.png").is_file():
        manca.append("le copie della dashboard non tornano identiche: " + msg)
    ok, msg = lancia("materiali-moodle", "genera_quiz.py", d, "casi", d / "uscita", "--nome=casi", "--immagini=%s" % (d / "nuova"))
    if not ok or "sono uguali a quelli della cartella" not in msg or "sito-prova.zip" not in (d / "uscita" / "casi.xml").read_text(encoding="utf-8"):
        manca.append("con i file presi dalla dashboard il backup deve generarsi: " + msg[-400:])
    p = sorted((d / "allegati").glob("*.json"))[1]
    scrivi(p, dict(leggi(p), contenuto=base64.b64encode(b"altro").decode()))
    ok, msg = lancia(*s, d / "terza", "--prendi", "--scaricate=%s" % (d / "scaricate"))
    if ok or "rovinata" not in msg or (d / "terza" / "sito-prova.zip").exists():
        manca.append("una copia rovinata non deve essere usata: " + msg)
    return [fallito("File nella dashboard", "\n".join(manca))] if manca else []


def _produci(d, uscita, *opzioni):
    return lancia("materiali-moodle", "genera_quiz.py", d, "casi", uscita, "--nome=casi", "--immagini=%s" % (d / "immagini-quiz"), *opzioni)


def _domande_xml(percorso):
    """{nome: XML della domanda}, senza il contenuto dei file allegati."""
    t = pathlib.Path(percorso).read_text(encoding="utf-8")
    return {re.search(r"<name>\s*<text>(.*?)</text>", b, re.S).group(1): re.sub(r"(<file [^>]*>)[^<]*", r"\1", b)
            for b in re.findall(r'<question type="(?!category).*?</question>', t, re.S)}


def _membro(mbz, nome):
    with tarfile.open(mbz) as t:
        return t.extractfile(nome).read()


def controllo_produzione():
    """Gli errori già corretti nella produzione: elenchi interrotti, codice nei titoli e nelle tabelle, menù con & e tag,
    correzione delle domande CodeRunner, codici di partenza sbagliati, ordine non unico, posizioni ripetute."""
    d = _casi()
    ok, msg = _produci(d, d / "uscita")
    if not ok:
        return [fallito("Generazione dei casi difficili", msg)]
    dom = {n.split(" - ")[1]: x for n, x in _domande_xml(d / "uscita" / "casi.xml").items()}
    manca = []

    def serve(vero, che_cosa):
        if not vero:
            manca.append(che_cosa)
    serve('<ol start="3"' in dom["A0"], "un elenco numerato interrotto da un codice deve riprendere dal suo numero")
    serve('&lt;h1&gt;</span> e il titolo</strong>' in dom["A0"], "il codice nel titolo di un riquadro deve essere formattato")
    serve(">a || b</span></td>" in dom["A0"], "la barra di `a || b` non deve dividere la cella della tabella")
    for pos, pezzo in (("B1", "doppio = "), ("B2", "ORDER"), ("B3", "$riga")):
        fb = re.search(r"<generalfeedback.*?</generalfeedback>", dom[pos], re.S).group(0)
        serve("<pre" in fb and pezzo in fb and "[[codice" not in fb, "la correzione di %s deve arrivare nel feedback generale, con il codice formattato" % pos)
    opzioni = [a.text for a in ET.fromstring(_membro(d / "uscita" / "casi.mbz", "questions.xml")).iter("answertext")]
    serve("?eta=7&amp;note=ok" in opzioni and "&lt;p&gt;" in opzioni, "le opzioni dei menù con & o con un tag si vedrebbero male: %s" % opzioni[:4])
    serve(re.search(r"B1 .*supera già tutti i test", msg), "un debug già giusto in partenza (B1) deve essere segnalato")
    serve(re.search(r"ordine non unico.*: B2\.", msg), "una query con pari merito (B2) deve essere segnalata")
    serve(re.search(r"B3 .*non termina", msg), "un ciclo infinito nel codice di partenza (B3) deve essere detto, non far fallire lo script")

    def ripeti(righe):
        righe[2]["pos"] = righe[1]["pos"]
    ok, msg = _produci(*(lambda c: (c, c / "uscita"))(_casi(ripeti)))
    serve(not ok and "posizione A1 usata da 2 righe" in msg, "due righe con la stessa posizione devono fermare la generazione")

    def vecchia(righe):
        righe[2]["tipologia"] = "libero_html"
    ok, msg = _produci(*(lambda c: (c, c / "uscita"))(_casi(vecchia)))
    serve(not ok and "tolta dal plugin" in msg, "una tipologia tolta dal plugin deve dire che cosa usare al suo posto")
    sys.path.insert(0, str(SKILL / "materiali-moodle" / "scripts"))
    from da_dashboard import DISCLAIMER_PHP
    for f in ("SKILL.md", "references/esempio-sqlite.md"):
        serve(DISCLAIMER_PHP in (SKILL / "domande-php-mysqli-mock" / f).read_text(encoding="utf-8"),
              "il riquadro «N.B. questa è una simulazione» in %s deve essere quello di da_dashboard.py" % f)
    return ["Produzione, casi difficili: %s.\n%s" % (m, CORREGGI) for m in manca]


def controllo_dom():
    """I test che eseguono lo script della pagina: le prove del browser simulato, e l'esempio di tracce-dom.md che
    si genera fino al backup, passa con la sua soluzione e non passa con gli errori tipici."""
    r = subprocess.run([sys.executable, "test_dom.py"], cwd=RADICE / "sviluppo" / "prototipo-html-con-file", capture_output=True, text=True)
    if "PROVE DOM FALLITE: 0" not in r.stdout:
        return ["Browser simulato (sviluppo/prototipo-html-con-file/dom_finto.js):\n      %s\n   CHE COSA FARE: il README di quella cartella, "
                "«Modificare il prototipo»." % (r.stdout + r.stderr).strip()[-1500:].replace("\n", "\n      ")]
    testo = (SKILL / "progettazione-quiz/references/tracce-dom.md").read_text(encoding="utf-8")
    esempio = re.search(r"```text\n(.*?)\n```", testo, re.S).group(1)

    def solo_dom(righe):
        righe[:] = [dict(righe[0], pos="A1", pag=1, titolo="Sconto", tipologia="sito_html", punti=6, stato="approvata",
                         traccia="Scrivere lo script della pagina.", correzione="", coderunner=esempio)]
    d = _casi(solo_dom)
    ok, msg = _produci(d, d / "uscita")
    if not ok:
        return [fallito("Esempio di tracce-dom.md", msg)]
    xml = (d / "uscita" / "casi.xml").read_text(encoding="utf-8")
    if "nell'anteprima dell'editor non funziona" in msg:
        return ["L'esempio di tracce-dom.md non usa alert, ma la generazione avvisa lo stesso.\n" + CORREGGI]
    if 'mostra("risultato", 180)' not in xml:
        return ["L'esempio di tracce-dom.md non arriva nell'XML.\n" + CORREGGI]
    sys.path.insert(0, str(SKILL / "materiali-moodle" / "scripts"))
    import da_dashboard as dd
    problemi = []
    for nome, prima, dopo in (("condizione rovesciata", "prezzo > 100", "prezzo < 100"), ("funzione con le parentesi", "calcolaSconto);", "calcolaSconto());"),
                              ("elemento sbagliato", '("risultato").', '("calcola").')):
        try:
            dd.specifica_sito({"tipoQuiz": "ED"}, {"tipologia": "sito_html", "coderunner": esempio.replace(prima, dopo)})
            problemi.append("Un esercizio sul DOM sbagliato (%s) passa tutti i test.\n%s" % (nome, CORREGGI))
        except ValueError as e:
            if "non supera tutti i controlli" not in str(e):
                problemi.append("Esercizio sul DOM, %s: messaggio inatteso: %s\n%s" % (nome, e, CORREGGI))
    return problemi


def _modifica_in_moodle(mbz, nuovo, cambi):
    """Una copia del backup in cui alcune domande hanno una versione 2, come dopo una modifica in Moodle.
    cambi: [(posizione, elemento, testo, testo nuovo)]."""
    with tarfile.open(mbz) as t:
        membri = [(m, t.extractfile(m).read() if m.isfile() else None) for m in t.getmembers()]
    radice, toccate = None, set()
    for m, dati in membri:
        if m.name == "questions.xml":
            radice = ET.fromstring(dati)
    for voce in radice.iter("question_bank_entry"):
        contenitore = voce.find("question_version")
        prima = contenitore.find("question_versions")
        q = prima.find("questions/question")
        for pos, elemento, a, b in cambi:
            if q.findtext("parent") != "0" or " - %s - " % pos not in q.findtext("name"):
                continue
            if q.get("id") not in toccate:
                toccate.add(q.get("id"))
                v2 = copy.deepcopy(prima)
                v2.set("id", "777" + prima.get("id"))
                v2.find("version").text = "2"
                v2.find("questions/question").set("id", "777" + q.get("id"))
                contenitore.append(v2)
            x = next(e for e in contenitore.findall("question_versions")[1].iter(elemento) if a in (e.text or ""))
            x.text = x.text.replace(a, b, 1)
    with tarfile.open(nuovo, "w:gz") as t:
        for m, dati in membri:
            if m.name == "questions.xml":
                dati = ET.tostring(radice, encoding="utf-8", xml_declaration=True)
            elif m.name == "files.xml":              # i file allegati valgono anche per la versione nuova
                r = ET.fromstring(dati)
                for f in list(r):
                    if f.findtext("itemid") in toccate:
                        g = copy.deepcopy(f)
                        g.set("id", "777" + f.get("id"))
                        g.find("itemid").text = "777" + f.findtext("itemid")
                        r.append(g)
                dati = ET.tostring(r, encoding="utf-8", xml_declaration=True)
            m.size = len(dati or b"")
            t.addfile(m, io.BytesIO(dati) if dati is not None else None)


def controllo_giro_completo():
    """Un backup importato e rigenerato dà le stesse domande; il confronto con la dashboard non segnala differenze che non
    ci sono e, dopo una modifica in Moodle, propone di cambiare solo le righe modificate."""
    d, manca = _casi(), []
    ok, msg = _produci(d, d / "uscita")
    if not ok:
        return [fallito("Generazione dei casi difficili", msg)]
    mbz = d / "uscita" / "casi.mbz"
    ok, msg = lancia("materiali-moodle", "importa_mbz.py", mbz, d / "imp", "--id=casi")
    if not ok:
        return [fallito("Importazione dei casi difficili", msg)]
    ok, msg = lancia("materiali-moodle", "genera_quiz.py", d / "imp", "casi", d / "di-nuovo", "--nome=casi", "--immagini=%s" % (d / "imp" / "immagini"))
    if not ok:
        return [fallito("Rigenerazione dei casi difficili importati", msg)]
    prima, dopo = _domande_xml(d / "uscita" / "casi.xml"), _domande_xml(d / "di-nuovo" / "casi.xml")
    diverse = [n for n in prima if prima[n] != dopo.get(n)]
    if diverse:
        n = diverse[0]
        righe = [(a, b) for a, b in zip(prima[n].split("\n"), dopo.get(n, "").split("\n")) if a != b][:1] or [("", "domanda mancante")]
        manca.append("importando e rigenerando cambiano: %s. Prima differenza:\n      %s\n      %s" % (", ".join(diverse), righe[0][0][:300], righe[0][1][:300]))
    ok, msg = lancia("materiali-moodle", "importa_mbz.py", mbz, d / "conf", "--confronta=%s" % d, "--id=casi")
    if not ok or "6 uguali, modificate in Moodle: nessuna; diverse: nessuna" not in msg:
        manca.append("il confronto con un backup appena generato deve dire tutto uguale: %s" % msg.strip()[-300:])
    _modifica_in_moodle(mbz, d / "cambiato.mbz", [("A0", "questiontext", "Salvate.", "Salvate con Ctrl+S."), ("B2", "answer", "ORDER BY Anno", "ORDER BY Anno, Titolo")])
    ok, msg = lancia("materiali-moodle", "importa_mbz.py", d / "cambiato.mbz", d / "conf2", "--confronta=%s" % d, "--id=casi")
    if not ok or "modificate in Moodle: A0, B2; diverse: nessuna" not in msg:
        manca.append("il confronto deve trovare le due domande modificate in Moodle: %s" % msg.strip()[-300:])
    else:
        r = leggi(DATI / "casi-produzione.json")["righe"]
        attesi = {"r01": {"traccia": r[0]["traccia"].replace("Salvate.", "Salvate con Ctrl+S.")},
                  "r05": {"coderunner": r[4]["coderunner"].replace("ORDER BY Anno", "ORDER BY Anno, Titolo")}}
        avuti = {f.stem: leggi(f)["campi"] for f in (d / "conf2" / "aggiornamenti").glob("*.json")}
        if avuti != attesi:
            manca.append("gli aggiornamenti dopo una modifica in Moodle devono toccare solo le righe cambiate: %s" % json.dumps(avuti, ensure_ascii=False)[:600])
    return ["Giro completo: %s\n%s" % (m, CORREGGI) for m in manca]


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


def controllo_banca_verifiche():
    """La banca di servizio che il docente importa in Moodle ha i nomi che crea_pdp.py cerca, e dal suo backup si fanno
    la domanda delle note e una copia PDP e una PEI con tutte le riduzioni disponibili."""
    d = nuova_cartella("banca")
    xml = SKILL / "materiali-moodle/assets/banca-verifiche.xml"
    ok, msg = lancia("materiali-moodle", "controlla_xml.py", xml)
    if not ok:
        return [fallito("Controllo di banca-verifiche.xml", msg)]
    domande = [(q.get("type"), q.findtext("name/text").strip(), q.findtext("questiontext/text").strip(), q.findtext("defaultgrade"))
               for q in ET.parse(xml).getroot().iter("question")]
    problemi = ["banca-verifiche.xml: «%s» vale %s punti, deve valerne 0.\n%s" % (n, v, CORREGGI) for _, n, _, v in domande if float(v)]
    # il backup della banca, con la struttura di quello che dà Moodle
    voci = "".join('<question_bank_entry id="%d"><questioncategoryid>704</questioncategoryid><question_version><question_versions id="%d">'
                   '<version>1</version><questions><question id="%d"><name>%s</name><questiontext>%s</questiontext><qtype>%s</qtype>'
                   '<defaultmark>0.0000000</defaultmark><stamp>moodle.example+%d+x</stamp></question></questions></question_versions>'
                   '</question_version></question_bank_entry>' % (i, i, i, n, t.replace("&", "&amp;").replace("<", "&lt;"), tipo, i)
                   for i, (tipo, n, t, _) in enumerate(domande, 7000))
    cat = ('<question_category id="%d"><name>%s</name><contextid>701</contextid><contextlevel>70</contextlevel>'
           '<contextinstanceid>702</contextinstanceid><stamp>moodle.example+70%d+c</stamp><parent>%d</parent>'
           '<question_bank_entries>%s</question_bank_entries></question_category>')
    file = {"questions.xml": "<question_categories>%s%s</question_categories>" % (cat % (703, "top", 3, 0, ""), cat % (704, "Banca", 4, 703, voci)),
            "moodle_backup.xml": "<moodle_backup><information><original_course_fullname>Corso di prova</original_course_fullname><contents><activities>"
                                 "<activity><moduleid>702</moduleid><title>Banca di prova</title></activity></activities></contents></information></moodle_backup>"}
    with tarfile.open(d / "banca.mbz", "w:gz") as t:
        for nome, testo in file.items():
            ti = tarfile.TarInfo(nome)
            ti.size = len(testo.encode("utf-8"))
            t.addfile(ti, io.BytesIO(testo.encode("utf-8")))
    for argomenti in (["pdp.json"], ["note.json", "--nomi=Domanda per note e correzioni"]):
        ok, msg = lancia("materiali-moodle", "crea_pdp.py", "--prepara-banca", d / "banca.mbz", d / argomenti[0], *argomenti[1:])
        if not ok:
            return problemi + [fallito("Lettura della banca di servizio", msg)]
    nomi = set(leggi(d / "pdp.json")["domande"])
    attesi = {"Dichiarazione - Solo mappe concettuali", "Dichiarazione - Tempo aggiuntivo e mappe", "Dichiarazione - Generica"} | {
        "Riduzione contenuti %s -%d" % (s, k) for s, n in (("PDP", 7), ("PEI", 6)) for k in range(1, n + 1)}
    if nomi != attesi:
        problemi.append("Nella banca di servizio mancano o sono in più: %s.\n%s" % (", ".join(sorted(nomi ^ attesi)), CORREGGI))
    # stessa banca per le note e per le riduzioni: la categoria c'è già quando arriva la copia PDP
    ok, msg = _genera("verprova", d, "--banca-note=%s" % (d / "note.json"))
    if not ok:
        return problemi + [fallito("Verifica con la domanda delle note della banca di servizio", msg)]
    for opzioni in ([], ["--pei"], ["--dichiarazione=tempo"], ["--dichiarazione=generica"]):
        ok, msg = lancia("materiali-moodle", "crea_pdp.py", d / "verprova.mbz", d / "pdp.json", d / "copia.mbz", "--togli=T1", *opzioni)
        if not ok:
            problemi.append(fallito("Copia con la banca di servizio %s" % opzioni, msg))
            continue
        punti = [p for _, p in sorted(_slot(d / "copia.mbz"))]
        with tarfile.open(d / "copia.mbz") as t:
            categorie = [c.get("id") for c in ET.fromstring(t.extractfile("questions.xml").read()).iter("question_category")]
        if punti != [0, 0, 0, 0, 0, 60] or categorie.count("704") != 1:
            problemi.append("Copia con la banca di servizio %s: punti %s, categoria della banca %d volte.\n%s"
                            % (opzioni, punti, categorie.count("704"), CORREGGI))
    return problemi


def _slot(mbz):
    with tarfile.open(mbz) as t:
        nome = next(n for n in t.getnames() if n.endswith("quiz.xml"))
        r = ET.fromstring(t.extractfile(nome).read())
    return [(int(q.findtext("slot")), float(q.findtext("maxmark"))) for q in r.iter("question_instance")]


# ------------------------------------------------------------------ correzione delle verifiche
def _mescola(testo, giro):
    """I menù {a; b; c} di una traccia dell'export, girati di qualche posto: ogni studente li vede in un ordine diverso."""
    def gira(m):
        o = m.group(1).split("; ")
        return "{%s}" % "; ".join(o[giro % len(o):] + o[:giro % len(o)])
    return re.sub(r"\{([^{}\n]*;[^{}\n]*)\}", gira, testo)


def _verifica_finta():
    """La verifica come la salva «Nuova correzione»: domande con le tracce, valutazioni con le risposte. Le tracce sono
    scritte come nell'export: con i menù mescolati ogni studente ha le opzioni in un ordine suo. In fondo c'è la
    domanda delle note, che non ha valutazioni."""
    sys.path.insert(0, str(SKILL / "correzione-verifiche" / "scripts"))
    from leggi_export import come_export
    caso = leggi(DATI / "correzione.json")
    righe = {p.stem: leggi(p) for p in EXPORT.glob("quiz/prova/domande/*.json")}
    d = nuova_cartella("correzione")
    for n, rid in enumerate(caso["righe"], 1):
        did = "D%02d" % n
        testo = come_export(righe[rid]["traccia"])
        giri = [_mescola(testo, i) for i in range(len(caso["studenti"]))]
        testi = list(dict.fromkeys(giri))
        scrivi(d / "verifiche/v/domande" / (did + ".json"), {"n": n, "breve": did, "titolo": did, "max": None, "tipo": "manuale",
                                                              "criteri": "", "testi": testi})
        scrivi(d / "verifiche/v/valutazioni" / (did + ".json"), {"righe": {
            k: {"s": k.replace("-", " "), "ord": o, "risposta": r[n - 1], "variante": testi.index(giri[o]), "esito": "in attesa", "auto": None,
                "punti": None, "commento": "", "inserito": False} for o, (k, r) in enumerate(caso["studenti"].items())}})
    ultima = len(caso["righe"]) + 1
    scrivi(d / "verifiche/v/domande" / ("D%02d.json" % ultima), {"n": ultima, "breve": "Note", "titolo": "Domanda per note e correzioni", "max": 0,
                                                              "tipo": "note", "note": True, "criteri": "", "risposte": caso["annotazioni"]})
    scrivi(d / "versioni.json", {"verifiche/v/%s/D%02d" % (c, n): 3 for c in ("domande", "valutazioni") for n in range(1, ultima + 1)})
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
    abbinate = [x["riga"] for _, x in sorted(leggi(lav / "dati.json")["domande"].items(), key=lambda x: int(x[0])) if not x.get("note")]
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
    for n in range(1, len(caso["righe"]) + 1):       # proposte finte: il punteggio automatico (0 se non si calcola), o metà dei punti
        k = str(n)
        if leggi(lav / "esiti.json").get(k, {}).get("chiusa"):
            continue                                 # domande chiuse: la proposta la mette prepara_revisione.py
        punti = float(leggi(lav / "dati.json")["domande"][k]["punti"])
        voti = {s: [(esiti[k][s][0] or 0) if k in esiti else punti / 2, "commento"] for s in caso["studenti"]}
        scrivi(lav / "voti" / ("D%02d.json" % n), {"criteri": "criteri", "voti": voti})
    ok, msg = lancia("correzione-verifiche", "prepara_revisione.py", lav, "--id=v", "--unisci=%s" % ver)
    if not ok:
        return problemi + [fallito("prepara_revisione.py", msg)]
    voci = [v for r in msg.splitlines() if r.startswith("[") for v in json.loads(r)]
    if len(voci) != 2 * len(caso["righe"]) + 1 or any(v.get("ifVersion") != 3 for v in voci):
        problemi.append("prepara_revisione.py --unisci non stampa tutte le voci con la versione letta.\n" + CORREGGI)
    note = leggi(lav / "revisione" / "domande" / ("D%02d.json" % (len(caso["righe"]) + 1)))
    if note.get("risposte") != caso["annotazioni"]:
        problemi.append("prepara_revisione.py perde le annotazioni della domanda delle note.\n" + CORREGGI)
    problemi += _riga_del_docente(caso, ver, lav) + _regole_dei_punti() + _regole_del_docente(caso, ver, lav)
    f = lav / "revisione" / "valutazioni" / "D02.json"           # una sigla rinominata solo in parte non raddoppia lo studente
    rin = leggi(f)
    rin["righe"]["BA-RI"]["s"] = "BA RIC"
    scrivi(f, rin)
    ok, msg = lancia("correzione-verifiche", "riepilogo.py", lav / "revisione")
    if not ok:
        return problemi + [fallito("riepilogo.py", msg)]
    totali = {r.split()[0] + "-" + r.split()[1]: r.split()[-3:] for r in msg.split("Voto\n")[1].splitlines()[:len(caso["studenti"])]}
    if "/%d\n" % len(caso["studenti"]) not in msg:
        problemi.append("riepilogo.py conta due volte uno studente con due sigle.\n" + CORREGGI)
    if totali != caso["totali"]:
        problemi.append("riepilogo.py dà totali e voti diversi: %s invece di %s.\n%s" % (totali, caso["totali"], CORREGGI))
    ok, msg = lancia("correzione-verifiche", "controlla_somiglianze.py", lav / "revisione", "--uscita=%s" % (lav / "cand.json"), *quiz)
    if not ok:
        problemi.append(fallito("controlla_somiglianze.py", msg))
    elif not all(s in json.dumps(leggi(lav / "cand.json")) for s in caso["somiglianti"]):
        problemi.append("controlla_somiglianze.py non trova più le due risposte con lo stesso errore raro.\n" + CORREGGI)
    return problemi


def _regole_dei_punti():
    """La soglia dell'80% per la formattazione e, nei recuperi, gli errori di sintassi a scaglioni (criteri.md)."""
    from prepara_revisione import punti_da_parti
    pdp = [({"base": 20, "sintassi": 4}, False, 18), ({"base": 18, "sintassi": 4}, True, 16)]          # la sintassi pesa la metà
    sbagliati = ["prepara_revisione.py: %s su 20 per uno studente PDP non dà %s.\n%s" % (v, atteso, CORREGGI)
                 for v, r, atteso in pdp if punti_da_parti(v, 20, r, True) != atteso]
    casi = [({"base": 20, "formattazione": 2.5}, False, 17.5), ({"base": 17, "formattazione": 2.5}, False, 16), ({"base": 15.5, "formattazione": 2.5}, False, 15.5),
            ({"base": 18, "sintassi": 4}, True, 15), ({"base": 14, "sintassi": 6}, True, 11.5), ({"base": 20, "sintassi": 2, "formattazione": 3}, True, 16)]
    return sbagliati + ["prepara_revisione.py: %s su 20 dà %s invece di %s.\n%s" % (v, punti_da_parti(v, 20, r), atteso, CORREGGI)
            for v, r, atteso in casi if punti_da_parti(v, 20, r) != atteso]


def _regole_del_docente(caso, ver, lav):
    """Le preferenze del docente e il metro della verifica cambiano i conti; senza, valgono le regole del plugin."""
    from prepara_revisione import punti_da_parti
    from regole import PREDEFINITE, arrotonda_voto, combina
    voce = lambda cod, **valore: {"codice": cod, "testo": "regola " + cod, "valore": valore}
    r = lambda pref=(), metro=(): combina({"voci": list(pref)}, {"voci": list(metro)})
    casi = [("formattazione non valutata", punti_da_parti({"base": 20, "formattazione": 3}, 20, regole=r([voce("K12", punti=0)])), 20),
            ("soglia al 60%", punti_da_parti({"base": 14, "formattazione": 3}, 20, regole=r([voce("K12", soglia=60)])), 12),
            ("il metro vince sulla preferenza", punti_da_parti({"base": 20, "formattazione": 5}, 20, regole=r([voce("K12", soglia=90)], [voce("K12", soglia=50)])), 15),
            ("sintassi PDP come gli altri", punti_da_parti({"base": 20, "sintassi": 4}, 20, pdp=True, regole=r([voce("K16", pdp=100)])), 16),
            ("punti interi", punti_da_parti({"base": 17.5}, 20, regole=r([voce("K02", passo=1)])), 18),
            ("mezzo voto", arrotonda_voto(6.4), 6.5), ("mezzo voto a metà strada", arrotonda_voto(6.25), 6.5),
            ("voto esatto", arrotonda_voto(6.4, r([voce("K03", voto="esatto")])), 6.4), ("quarto di voto", arrotonda_voto(6.4, r([voce("K03", voto="quarto")])), 6.5),
            ("voto intero", arrotonda_voto(6.4, r([voce("K03", voto="intero")])), 6)]
    problemi = ["regole.py, %s: %s invece di %s.\n%s" % (n, o, a, CORREGGI) for n, o, a in casi if abs(o - a) > 1e-9]
    if not r([{"codice": "K12", "testo": "solo parole"}])["avvisi"] or combina()["valori"] != PREDEFINITE:
        problemi.append("regole.py non avvisa per una regola senza «valore», o cambia i valori predefiniti.\n" + CORREGGI)
    pagina = (SKILL / "correzione-verifiche/assets/dashboard-correzioni.html").read_text(encoding="utf-8")
    nella_pagina = json.loads(re.search(r"const PREDEFINITE = (\{.*?\});", pagina, re.S).group(1))
    if nella_pagina != PREDEFINITE:
        problemi.append("I valori predefiniti di regole.py e della pagina «Correzione verifiche» (PREDEFINITE) sono diversi: rendili uguali.\n" + CORREGGI)
    copia, lav2 = nuova_cartella("regole"), nuova_cartella("lavoro3")        # dal database ai punti, con le stesse cartelle dell'uso vero
    for f in ver.rglob("*.json"):
        scrivi(copia / f.relative_to(ver), leggi(f))
    scrivi(copia / "impostazioni/preferenze.json", {"voci": [voce("K12", soglia=50)]})
    scrivi(copia / "verifiche/v.json", {"titolo": "V", "metro": {"recupero": True, "voci": []}})
    for f in ("dati.json", "esiti.json"):
        scrivi(lav2 / f, leggi(lav / f))
    m, chi = float(leggi(lav / "dati.json")["domande"]["2"]["punti"]), list(caso["studenti"])
    scrivi(lav2 / "voti/D02.json", {"criteri": "c", "voti": {k: {"base": m, "sintassi": m, "formattazione": 0, "commento": "x"} for k in chi}})
    ok, msg = lancia("correzione-verifiche", "prepara_revisione.py", lav2, "--id=v", "--unisci=%s" % copia, "--solo=D02")
    if not ok:
        return problemi + [fallito("prepara_revisione.py con le regole del docente", msg)]
    # in un recupero: tutti i punti di sintassi, tolti a scaglioni, lasciano 0,2 + 0,4 + 0,4 → m - (0,2 m + 0,2 m + 0,1 m)
    avuti, attesi = leggi(lav2 / "revisione/valutazioni/D02.json")["righe"][chi[0]]["punti"], punti_da_parti({"base": m, "sintassi": m}, m, True)
    if avuti != attesi or attesi == 0:
        problemi.append("prepara_revisione.py non legge il metro della verifica (recupero): %s punti invece di %s.\n%s" % (avuti, attesi, CORREGGI))
    return problemi


def _riga_del_docente(caso, ver, lav):
    """Una riga già inserita in Moodle e una senza proposta nuova restano com'erano, anche rilanciando lo script."""
    copia, chi = nuova_cartella("docente"), list(caso["studenti"])
    for f in ver.rglob("*.json"):
        scrivi(copia / f.relative_to(ver), leggi(f))
    val = copia / "verifiche/v/valutazioni"
    d1, d8 = leggi(val / "D01.json"), leggi(val / "D08.json")
    d1["righe"][chi[0]].update({"punti": 1, "commento": "del docente", "inserito": True})
    d8["righe"][chi[1]].update({"punti": 2.5, "commento": "del docente"})
    scrivi(val / "D01.json", d1)
    scrivi(val / "D08.json", d8)
    lav2 = nuova_cartella("lavoro2")
    for f in ("dati.json", "esiti.json", "voti/D01.json"):
        scrivi(lav2 / f, leggi(lav / f))
    ok, msg = lancia("correzione-verifiche", "prepara_revisione.py", lav2, "--id=v", "--unisci=%s" % copia, "--solo=D01,D08")
    if not ok:
        return [fallito("prepara_revisione.py su una verifica già corretta", msg)]
    dopo = [leggi(lav2 / "revisione/valutazioni" / f)["righe"][k] for f, k in (("D01.json", chi[0]), ("D08.json", chi[1]))]
    if dopo != [d1["righe"][chi[0]], d8["righe"][chi[1]]]:
        return ["prepara_revisione.py cambia una riga decisa dal docente.\n" + CORREGGI]
    return []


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


PROVA_GRIGLIA = r"""
const G = require(process.argv[1]), no = [], J = JSON.stringify, vedi = (n, x, y) => { if (J(x) !== J(y)) no.push(n + ": " + J(x) + " invece di " + J(y)); };
const F = (m, L) => G.fasce(m, L).join(" ");
vedi("cinque livelli", F(15), "0-3 4-6 7-9 10-12 13-15"); vedi("cinque livelli su 4 punti", F(4), "0-1 1,5 2-2,5 3 3,5-4");
vedi("tre livelli", F(10, ["a", "b", "c"]), "0-3 4-7 8-10"); vedi("quattro livelli con le percentuali", F(20, [{nome: "a", fino: 55}, {nome: "b", fino: 70}, {nome: "c", fino: 85}, {nome: "d"}]), "0-11 12-14 15-17 18-20");
vedi("percentuali del docente per difetto", [F(50, [{nome: "a", fino: 69}, {nome: "b"}]), G.livello(34.5, 50, [{nome: "a", fino: 69}, {nome: "b"}]), G.livello(35, 50, [{nome: "a", fino: 69}, {nome: "b"}])], ["0-34 35-50", 0, 1]);
vedi("percentuali non crescenti: livelli uguali", F(10, [{nome: "a", fino: 80}, {nome: "b", fino: 20}, {nome: "c"}]), "0-3 4-7 8-10");
for (const n of [2, 3, 4, 5, 6, 7, 8]) for (let m = 0.5; m <= 40; m += 0.5) {            // ogni punteggio sta nella fascia del suo livello, e il massimo nell'ultimo
  const L = Array.from({length: n}, (_, i) => "L" + i), f = G.fasce(m, L), passo = m < 5 ? 0.5 : 1;
  if (G.livello(m, m, L) !== n - 1 || G.livello(0, m, L) !== 0) no.push("con " + n + " livelli su " + m + " punti lo zero o il massimo stanno nel livello sbagliato");
  for (let p = 0; p < m; p += passo) { const x = f[G.livello(p, m, L)].split("-").map(v => Number(v.replace(",", "."))); if (!(p >= x[0] && p <= (x[1] ?? x[0]))) no.push(n + " livelli, " + p + " su " + m + ": fascia " + f); }
}
const p = {livelli: null, righe: [{area: "Teoria", tipo: "teoria", descrittori: null, pos: ["T1"]}, {area: "Lessico", tipo: "personale", descrittori: ["a", "b", "c", "d", "e"], pos: ["T2"]}]};
vedi("togli", G.cambiaLivelli(p, "togli", 1), ""); vedi("descrittori dopo togli", p.righe[1].descrittori, ["a", "c", "d", "e"]); vedi("descrittori predefiniti dopo togli", p.righe[0].descrittori[1], G.DESCRITTORI.teoria[2]);
G.cambiaLivelli(p, "aggiungi"); G.cambiaLivelli(p, "aggiungi"); vedi("aggiungi", [p.livelli.length, p.righe[1].descrittori], [6, ["a", "c", "d", "e", "", ""]]);
vedi("percentuale valida", [G.cambiaLivelli(p, "fino", 0, "30"), G.livelliDi(p)[0].fino], ["", 30]); vedi("superando il livello dopo, quelli sopra salgono", [G.cambiaLivelli(p, "fino", 0, 60), G.livelliDi(p).map(l => l.fino)], ["", [60, 68, 76, 84, 92, 100]]);
for (const [k, v] of [[1, 60], [1, 10], [0, 96], [0, 0], [2, "x"]]) if (!G.cambiaLivelli(p, "fino", k, v) || G.livelliDi(p)[0].fino !== 60) no.push("percentuale impossibile accettata: livello " + k + " fino a " + v);
if (!G.cambiaLivelli(p, "nome", 0, " ")) no.push("un livello può restare senza nome");
const g = G.daDomande([{pos: "T1", punti: 10, ordine: 1}, {pos: "T2", punti: 6, ordine: 2, pdp: true}], p), h = G.htmlTabella(g, {pdp: true, punti: {0: 10, 1: null}});
vedi("colonne della tabella", [(h.match(/<th /g) || []).length, /colspan="6"[^>]*>Non valutata/.test(h), /colspan="7"/.test(h)], [8, true, true]);
vedi("personalizzazione che torna uguale", G.daDomande([{pos: "T1", punti: 10}], G.personalizzazioneDi(g)).livelli, g.livelli);
vedi("livelli predefiniti salvati come null", G.personalizzazioneDi(G.daDomande([{pos: "T1", punti: 10}])).livelli, null);
console.log(J(no));
"""


def controllo_griglia():
    """Il modulo della griglia con un numero di livelli diverso da cinque: fasce, livello raggiunto, descrittori, tabella."""
    modulo = SKILL / "tracce-progettazione/scripts/griglia.js"
    r = subprocess.run(["node", "-e", PROVA_GRIGLIA, str(modulo)], capture_output=True, text=True)
    if r.returncode:
        return [fallito("griglia.js", r.stderr)]
    return ["griglia.js, %s.\n%s" % (x, CORREGGI) for x in json.loads(r.stdout)[:8]]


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
    for n in (3, 7):                                 # griglia con righe e livelli del docente: ogni riga del Word riempie le stesse colonne
        t["griglia"] = {"pesi": None, "livelli": [{"nome": "Livello %s" % "ABCDEFG"[k]} for k in range(n)], "righe": [
            {"macro": "Progettazione", "area": "Entità", "max": 60, "tipo": "personale", "descrittori": ["d%d" % k for k in range(n)]},
            {"macro": "Progettazione", "area": "Associazioni", "max": 30, "tipo": "personale", "descrittori": None},
            {"macro": "Teoria", "area": "", "max": 10, "tipo": "personale", "descrittori": ["t"] * n}]}
        scrivi(d / "liv.json", t)
        ok, msg = lancia("tracce-progettazione", "uscite_traccia.js", d / "liv.json", "--word", d / "liv.docx")
        if not ok:
            return problemi + [fallito("uscite_traccia.js con %d livelli" % n, msg)]
        w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        with zipfile.ZipFile(d / "liv.docx") as z:
            tab = [x for x in ET.fromstring(z.read("word/document.xml")).iter(w + "tbl") if "Livello A" in "".join(x.itertext())]
        larghezze = {sum(int(c.find("%stcPr/%sgridSpan" % (w, w)).get(w + "val")) if c.find("%stcPr/%sgridSpan" % (w, w)) is not None else 1
                         for c in r.findall(w + "tc")) for r in tab[0].findall(w + "tr")} if tab else set()
        if larghezze != {n + 3}:
            problemi.append("Nel Word la griglia con %d livelli non ha righe di %d colonne: %s.\n%s" % (n, n + 3, larghezze, CORREGGI))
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


def controllo_progettazione():
    """I casi difficili di database, diagrammi, tracce e mappe (dati/casi-progettazione.json)."""
    casi, problemi, d = leggi(DATI / "casi-progettazione.json"), [], nuova_cartella("progettazione")
    for i, c in enumerate(casi["schemi"]):
        er = d / ("schema%d.er" % i)
        er.write_text(c["er"], encoding="utf-8")
        ok, msg = lancia("diagrammi-er", "schema_relazionale.py", er)
        ok2, msg2 = lancia("diagrammi-er", "disegna_er.py", er, d)
        if not (ok and ok2):
            problemi.append(fallito("diagrammi-er, %s" % c["nome"], msg + msg2))
            continue
        problemi += ["Schema relazionale, %s: manca «%s».\n%s" % (c["nome"], x, CORREGGI) for x in c["schema"] if x not in msg]
        problemi += ["Diagramma, %s: manca l'avviso «%s».\n%s" % (c["nome"], x, CORREGGI) for x in c["disegno"] if x not in msg2]
        if not c["disegno"] and "nel diagramma" in msg2:
            problemi.append("Diagramma, %s: qualcosa si sovrappone.\n%s\n%s" % (c["nome"], msg2, CORREGGI))
    c, er = casi["tabelle"], d / "tabelle.er"
    er.write_text(c["er"], encoding="utf-8")
    ok, msg = lancia("diagrammi-er", "schema_relazionale.py", er)
    ok2, sql = lancia("diagrammi-er", "tabelle_sql.py", er)
    if not (ok and ok2):
        problemi.append(fallito("tabelle_sql.py", msg + sql))
    else:
        problemi += ["Tabelle, %s: manca «%s».\n%s" % (c["nome"], x, CORREGGI) for t, attesi in ((msg, c["schema"]), (sql, c["sql"]))
                     for x in attesi if x not in t]
        if "AVVISO" in sql:
            problemi.append("tabelle_sql.py non traduce un vincolo che dovrebbe conoscere.\n%s\n%s" % (sql[:400], CORREGGI))
        ok, msg = lancia("diagrammi-er", "soluzione.py", er, d, "--file=md", "--tabelle")
        if not ok or "CREATE TABLE Reparti" not in (d / "tabelle.md").read_text(encoding="utf-8"):
            problemi.append("La soluzione completa con --tabelle non contiene le tabelle.\n" + CORREGGI)
    codice = "import sys, json; sys.path.insert(0, sys.argv[1]); import schema_relazionale as s; print(json.dumps([s.plurale_parola(x) for x in sys.argv[2:]]))"
    r = subprocess.run([sys.executable, "-c", codice, str(SKILL / "diagrammi-er/scripts")] + list(casi["plurali"]), capture_output=True, text=True)
    for (sing, atteso), avuto in zip(casi["plurali"].items(), json.loads(r.stdout or "[]")):
        if avuto != atteso:
            problemi.append("Il plurale di «%s» è «%s» e non «%s».\n%s" % (sing, avuto, atteso, CORREGGI))
    ok, msg = lancia("database-didattici", "costruisci.py", "--tutte", SKILL / "database-didattici/modelli/biblioteca.py", "--uscita", d)
    if not ok:
        return problemi + [fallito("costruisci.py", msg)]
    for c in casi["query"]:
        _, msg = lancia("database-didattici", "verifica_query.py", d / "biblioteca/medio/biblioteca_medio.db", "--soluzione", c["sql"])
        if any(x not in msg for x in c["attesi"]) or any(x in msg for x in c["vietati"]):
            problemi.append("verifica_query.py, %s: l'esito non è quello atteso.\n      %s\n%s" % (c["nome"], msg.strip().replace("\n", "\n      "), CORREGGI))
    # nel Word e nell'HTML della soluzione un «|» dentro una cella resta un carattere
    t = leggi(DATI / "traccia.json")
    t["soluzione"] = {"documentazione": "| NOME | VINCOLI |\n|---|---|\n| **Stato** | aperto \\| chiuso |", "schema": "", "query": []}
    scrivi(d / "traccia.json", t)
    ok, msg = lancia("tracce-progettazione", "uscite_traccia.js", d / "traccia.json", "--soluzione-html", d / "s.html")
    if not ok or "aperto | chiuso" not in (d / "s.html").read_text(encoding="utf-8"):
        problemi.append("Soluzione di una traccia: una cella con «|» viene divisa.\n" + CORREGGI)
    # i campi di gestione dell'editor non finiscono nel backup della mappa
    m = dict(leggi(SKILL / "mappe-prerequisiti/references/esempio-html.json"), creato="2026-01-01T00:00:00Z", archiviato=False)
    scrivi(d / "mappa.json", m)
    ok, msg = lancia("mappe-prerequisiti", "crea_mbz.js", d / "mappa.json", d / "mbz")
    if not ok:
        return problemi + [fallito("crea_mbz.js", msg)]
    with tarfile.open(next((d / "mbz").glob("*.mbz"))) as z:
        if any(b"archiviato" in z.extractfile(n).read() for n in z.getnames() if n.endswith("data.xml")):
            problemi.append("Nel backup della mappa ci sono i campi di gestione dell'editor.\n" + CORREGGI)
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
