#!/usr/bin/env python3
"""Riesegue le risposte degli studenti con i test delle domande CodeRunner, come Jobe, per sapere
quali test superano e stimare il punteggio automatico che ha dato Moodle.

Uso:
    python3 esegui_risposte.py LAVORO --dashboard=CARTELLA --quiz=ID

LAVORO       la cartella di leggi_export.py (dati.json). Scrive esiti.json e aggiunge l'esito
             in testa a ogni risposta dei file D01.txt… (riscrivendoli).
--dashboard  esportazione del database della dashboard (come per leggi_export.py).

Linguaggio della riga deciso come nella generazione del quiz (linguaggio_cr di da_dashboard.py, materiali-moodle);
il database è quello di `database:` nelle opzioni o, se manca, l'unico database del quiz:
- SQL. Come il prototipo sql_salvemini: a ogni test una copia pulita del database, poi `=== extra`, la risposta e
  il codice del test (la SELECT che fa vedere l'effetto di INSERT, UPDATE, DELETE o CREATE TABLE), con
  emula_sqlite.py di domande-coderunner-sql. Contano anche i nomi delle colonne, come in Moodle.
- PHP (prototipo php_mysqli_sqlite). Ogni test esegue la pagina
  con il template della skill domande-php-mysqli-mock e il database del quiz; spazi e a capo non
  contano. Serve `php`; il client sqlite3 lo sostituisce sqlite3_cli.py di materiali-moodle.
- JavaScript con prompt (niente `=== code`). Esegue in Node con esegui_js.py di
  domande-coderunner-js.
- Sito con l'editor (tipologie sito_html e sito_php): la risposta è il sito dell'editor (JSON). Esegue i
  controlli con il template del prototipo html_con_file (php_sito per le pagine PHP, eseguite con php),
  come da_dashboard.py di materiali-moodle; nei file
  DNN.txt il sito si legge file per file. L'export in Excel toglie i tag HTML anche da qui: se le
  pagine non hanno tag, l'esito lo dice e le risposte vanno importate da Moodle (SKILL.md, passo 4).
- Consegna PHP (.zip, tipologia consegna_php): lo .zip non è nell'export delle risposte, quindi non si
  riesegue: resta alla correzione manuale.
- HTML e CSS con controllo automatico (tipologia esercizio_controllo): gli stessi controlli, sul codice della casella.
- Domande chiuse (Cloze, risposta multipla, trova l'errore, vero/falso, risposta breve, corrispondenza): il
  punteggio si calcola dalle risposte scritte nella traccia (domande_chiuse.py). In esiti.json hanno «chiusa»: per
  queste prepara_revisione.py propone da solo il punteggio automatico, senza un file voti.
Le tipologie del docente («mia-…») valgono come la loro base. Le righe senza test (teoria, HTML libero) e quelle con
consegna di file restano alla correzione manuale.

Il punteggio automatico è stimato: tutto o niente, salvo `allornothing: 0` nelle opzioni (frazione
dei test superati); il sito con l'editor dà i punti in proporzione ai pesi dei controlli superati.
Se Moodle dice altro, vale Moodle.
"""
import concurrent.futures
import glob
import json
import os
import pathlib
import re
import sqlite3
import subprocess
import sys
import tempfile

QUI = pathlib.Path(__file__).resolve().parent
SKILLS = QUI.parent.parent
SENZA_TAG = "le pagine non hanno tag: l'export Excel li ha tolti, importa le risposte da Moodle"


def sezioni(campo):
    """Il campo coderunner della dashboard: opzioni, soluzione, test (con stdin, extra, nascosto)."""
    opz, answer, code, tests, cur, nome = {}, "", None, [], None, None
    buf = []

    def chiudi():
        testo = "\n".join(buf).strip("\n")
        if nome == "options":
            for r in testo.splitlines():
                if ":" in r:
                    k, v = r.split(":", 1)
                    opz[k.strip()] = v.strip()
        elif nome == "answer":
            nonlocal answer
            answer = testo
        elif nome == "code":
            nonlocal code
            code = testo
        elif nome == "test":
            tests.append({"codice": testo, "stdin": "", "extra": "", "nascosto": cur})
        elif nome in ("stdin", "extra", "descrizione", "expected") and tests:
            tests[-1][nome] = testo

    for riga in (campo or "").splitlines():
        m = re.match(r"^=== (\w+)(?:\s+(HIDE))?\s*$", riga)
        if m:
            if nome:
                chiudi()
            nome, cur, buf = m.group(1), bool(m.group(2)), []
        else:
            buf.append(riga)
    if nome:
        chiudi()
    return opz, answer, code, tests


def sql_della_skill():
    """crea_xml.py ed emula_sqlite.py di domande-coderunner-sql: gli stessi che calcolano gli output attesi."""
    import importlib.util
    cartella = SKILLS / "domande-coderunner-sql" / "scripts"
    sys.path.insert(0, str(cartella))
    spec = importlib.util.spec_from_file_location("crea_xml_sql", cartella / "crea_xml.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def prepara_sql(script, nome, answer, opz, cartella):
    """Il file del database come lo allega la domanda: pieno, solo struttura (INSERT) o vuoto (CREATE TABLE)."""
    cx = sql_della_skill()
    dati = opz.get("dati") or cx.deduci_dati(answer)
    percorso = os.path.join(cartella, "%s_%s.sqlite" % (nome, dati))
    if not os.path.exists(percorso):
        cx.costruisci_db(script, dati, percorso)
    return cx, percorso, opz.get("foreign_keys", "1") != "0", opz.get("grader", "") == "NearEqualityGrader"


def risultati_sql(em, percorso, codice, chiavi_esterne):
    """Le tabelle stampate, una per istruzione con righe: [(intestazione, righe)]. Serve a spiegare la differenza."""
    con = sqlite3.connect(":memory:", isolation_level=None)
    with sqlite3.connect(percorso) as origine:
        origine.backup(con)
    if chiavi_esterne:
        con.execute("PRAGMA foreign_keys = ON")
    out, buffer = [], ""
    for riga in codice.split("\n"):
        if em._solo_commenti(buffer) and riga.lstrip().startswith("."):
            continue
        buffer += riga + "\n"
        if sqlite3.complete_statement(buffer):
            try:
                cur = con.execute(buffer)
                righe = cur.fetchall() if cur.description else []
                if righe:
                    out.append(([d[0] for d in cur.description], [tuple(r) for r in righe]))
            except sqlite3.Error:
                pass
            buffer = ""
    con.close()
    return out


def differenza_sql(ottenute, attese):
    """Che cosa non torna nel risultato, in poche parole."""
    if len(ottenute) != len(attese):
        return "nessuna riga nel risultato" if not ottenute else "%d risultati invece di %d" % (len(ottenute), len(attese))
    for (nomi_o, ottenuto), (nomi_a, atteso) in zip(ottenute, attese):
        if nomi_o == nomi_a and ottenuto == atteso:
            continue
        if len(ottenuto) != len(atteso):
            return f"{len(ottenuto)} rig{'a' if len(ottenuto) == 1 else 'he'} invece di {len(atteso)}"
        if len(ottenuto[0]) != len(atteso[0]):
            return f"colonne: {len(ottenuto[0])} invece di {len(atteso[0])}"
        if ottenuto == atteso:
            return "valori giusti, cambiano i nomi delle colonne: %s invece di %s" % (", ".join(nomi_o), ", ".join(nomi_a))
        if sorted(map(repr, ottenuto)) == sorted(map(repr, atteso)):
            return "stesse righe, ordine diverso"
        if all(sorted(map(repr, x)) == sorted(map(repr, y)) for x, y in zip(ottenuto, atteso)):
            return "colonne in ordine diverso"
        return f"{sum(x != y for x, y in zip(ottenuto, atteso))} righe su {len(atteso)} con valori diversi"
    return "output diverso"


def esito_sql(ctx, answer, tests, risposta):
    cx, percorso, chiavi_esterne, tollerante = ctx
    em, esiti = cx.em, []
    norma = (lambda t: re.sub(r"\s+", "", t).lower()) if tollerante else str.rstrip
    for t in tests:
        verifica = cx.STRUTTURA_RE.sub(cx.macro_struttura, t["codice"])
        codice = {k: "\n".join([t["extra"], em.chiudi_risposta(x), verifica]) for k, x in (("a", answer), ("s", risposta))}
        try:
            uscite = {k: em.esegui(percorso, c, chiavi_esterne) for k, c in codice.items()}
        except ValueError as e:                      # comando del client sqlite3 non emulato
            esiti.append(("errore", str(e)))
            continue
        if norma(em.formatta_test(*uscite["s"])) == norma(em.formatta_test(*uscite["a"])):
            esiti.append(("ok", ""))
            continue
        errori = [e for e in uscite["s"][1] if e not in uscite["a"][1]]
        if errori:
            esiti.append(("errore", errori[0]))
        else:
            esiti.append(("diverso", differenza_sql(*(risultati_sql(em, percorso, codice[k], chiavi_esterne) for k in "sa"))))
    return esiti


def prepara_php(script, nome, cartella):
    tpl = SKILLS / "domande-php-mysqli-mock" / "assets" / "prototipo-sqlite-template.php"
    if not tpl.exists():
        sys.exit("Non trovo il template del prototipo php_mysqli_sqlite (skill domande-php-mysqli-mock).")
    dbfile = os.path.join(cartella, nome + ".db")
    if not os.path.exists(dbfile):
        con = sqlite3.connect(dbfile)
        con.executescript(script)
        con.commit()
        con.close()
    sqlite = "sqlite3"
    if not any(os.access(os.path.join(p, "sqlite3"), os.X_OK) for p in os.environ.get("PATH", "").split(os.pathsep)):
        cli = SKILLS / "materiali-moodle" / "scripts" / "sqlite3_cli.py"
        sqlite = os.path.join(cartella, "sqlite3")
        with open(sqlite, "w") as f:
            f.write(f"#!/bin/sh\nexec python3 '{cli}' \"$@\"\n")
        os.chmod(sqlite, 0o755)
    return tpl.read_text(encoding="utf-8"), dbfile, sqlite


def esegui_php(tpl, dbfile, sqlite, test, codice, quiz_db):
    configura = (f"\nFakeDB::configure(['user' => 'root', 'password' => '', 'database' => '{quiz_db}', "
                 f"'dbfile' => '{dbfile}', 'sqlite' => '{sqlite}']);\n")
    prog = tpl.replace("{{ TEST.testcode }}", test["codice"] + configura).replace("{{ STUDENT_ANSWER }}", codice)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "pagina.php"
        p.write_text(prog, encoding="utf-8")
        try:
            r = subprocess.run(["php", "-n", "-d", "display_errors=stdout", str(p)],
                               capture_output=True, text=True, cwd=d, timeout=20)
            return r.stdout
        except subprocess.TimeoutExpired:
            return "##TIMEOUT##"


def esito_php(ctx, answer, tests, risposta):
    tpl, dbfile, sqlite, nome = ctx
    norm = lambda s: re.sub(r"\s+", "", s)
    esiti = []
    for t in tests:
        if "atteso" not in t:                        # una volta per domanda, non per studente
            t["atteso"] = esegui_php(tpl, dbfile, sqlite, t, answer, nome)
        atteso = t["atteso"]
        ottenuto = esegui_php(tpl, dbfile, sqlite, t, risposta, nome)
        if norm(ottenuto) == norm(atteso):
            esiti.append(("ok", ""))
        else:
            if ottenuto == "##TIMEOUT##":
                esiti.append(("errore", "ciclo infinito o troppo lento"))
                continue
            m = re.search(r"(Parse error|Fatal error|Warning)[^\n]*", ottenuto)
            esiti.append(("errore" if m else "diverso",
                          re.sub(r" in /\S+ on line \d+", "", m.group(0))[:120] if m else "output diverso"))
    return esiti


def esito_js(answer, tests, risposta, opz):
    sys.path.insert(0, str(SKILLS / "domande-coderunner-js" / "scripts"))
    import esegui_js as ej
    esiti = []
    for t in tests:
        if "atteso" not in t:                        # una volta per domanda, non per studente
            t["atteso"] = ej.esegui(ej.programma_prompt(answer, t["codice"], t["stdin"], t["extra"]))["output"]
        o = ej.esegui(ej.programma_prompt(risposta, t["codice"], t["stdin"], t["extra"]))
        if o["errore"] or o["timeout"]:
            esiti.append(("errore", "ciclo infinito o troppo lento" if o["timeout"] else o["errore"][:120]))
        elif o["output"].rstrip() == t["atteso"].rstrip():
            esiti.append(("ok", ""))
        else:
            esiti.append(("diverso", "output diverso"))
    return esiti


def sito_della_risposta(testo):
    """Il sito dell'editor html_sito dalla risposta (JSON, anche dentro {"crui_…": [json]}), oppure None."""
    try:
        o = json.loads((testo or "").strip())
        if isinstance(o, dict) and "htmlve" not in o and len(o) == 1:
            v = next(iter(o.values()))
            o = json.loads(v[0] if isinstance(v, list) and v else v)
    except (ValueError, TypeError, StopIteration):
        return None
    return o if isinstance(o, dict) and o.get("htmlve") == 1 and isinstance(o.get("files"), dict) else None


def sito_leggibile(testo, prima=None):
    """La risposta di un sito con l'editor, file per file, per i DNN.txt. Nei passi dello stesso sito
    (prima = (numero, sito) dello stesso studente nella domanda prima) i file uguali al passo prima non si
    ripetono: si valuta solo la parte nuova (references/criteri.md)."""
    o = sito_della_risposta(testo)
    if o is None:
        return testo
    parti = ["[sito con l'editor: %d file%s%s]" % (len(o["files"]), ", cartelle " + ", ".join(o.get("cartelle") or [])
                                                   if o.get("cartelle") else "",
                                                   "; passo dopo D%02d" % prima[0] if prima else "")]
    for p in sorted(o["files"]):
        testo_f = str(o["files"][p]).rstrip("\n")
        if prima and p in prima[1]["files"]:
            if str(prima[1]["files"][p]).rstrip() == testo_f.rstrip():
                parti.append("--- %s --- uguale a D%02d" % (p, prima[0]))
                continue
            parti.append("--- %s (modificato rispetto a D%02d) ---\n%s" % (p, prima[0], testo_f))
        else:
            parti.append("--- %s%s ---\n%s" % (p, " (nuovo)" if prima else "", testo_f))
    if prima:
        parti += ["--- %s --- tolto rispetto a D%02d" % (p, prima[0]) for p in sorted(set(prima[1]["files"]) - set(o["files"]))]
    for p, v in sorted((o.get("immagini") or {}).items()):
        parti.append("--- %s --- immagine %s" % (p, v if not str(v).startswith("data:") else "caricata dallo studente"))
    return "\n".join(parti)


def prepara_sito(quiz, riga):
    """Template, pagina, sito della soluzione e controlli di un «Sito con l'editor» (da_dashboard.py)."""
    sys.path.insert(0, str(SKILLS / "materiali-moodle" / "scripts"))
    import xml.etree.ElementTree as ET
    import da_dashboard as dd
    _, pagina, test, sito, _, _, altro = dd.specifica_sito(quiz, riga)
    php, lasco, database = altro["php"], altro["lasco"], altro["database"]
    template = ET.parse(dd.PROTOTIPO_PHP_SITO if php else dd.PROTOTIPO_CONSEGNA).getroot().find("question/template").text or ""
    return (dd.esegui_controlli, template, pagina, sito, php, lasco, database), [{"codice": t["codice"], "peso": t["peso"],
                                                            "extra": t["extra"]} for t in test]


def esito_sito(ctx, tests, risposta):
    esegui, template, pagina, soluzione, php, lasco, database = ctx
    o = sito_della_risposta(risposta)
    if o is None:
        return [("errore", "risposta non leggibile come sito dell'editor")] * len(tests)
    html = [v for p, v in o["files"].items() if p.lower().endswith((".html", ".htm"))]
    # L'Excel lascia solo <!DOCTYPE html>: contano i tag veri (<html, <p, </p…)
    if any(str(v).strip() for v in html) and not any(re.search(r"<[a-zA-Z/]", str(v)) for v in html):
        return [("errore", SENZA_TAG)] * len(tests)
    try:
        uscite = esegui(template, [t["codice"] for t in tests], json.dumps(o, ensure_ascii=False), pagina, soluzione, php, lasco, database)
    except Exception as e:
        return [("errore", str(e)[:120])] * len(tests)
    return [("ok", "") if u.strip() == "OK" else ("diverso", t["extra"].rstrip(".") + ": " + u.strip().replace("\n", " | "))
            for t, u in zip(tests, uscite)]


def prepara_controllo(riga):
    """Template, pagina, soluzione e controlli di un esercizio HTML o CSS con controllo automatico (da_dashboard.py)."""
    import xml.etree.ElementTree as ET
    import da_dashboard as dd
    _, pagina, test, answer, _ = dd.specifica_controllo(riga)
    template = ET.parse(dd.PROTOTIPO_CONTROLLO).getroot().find("question/template").text or ""
    return (dd.esegui_controlli, template, pagina, answer), test


def esito_controllo(ctx, tests, risposta):
    esegui, template, pagina, answer = ctx
    if pagina.endswith(".html") and not re.search(r"<[a-zA-Z/]", risposta):
        return [("errore", SENZA_TAG)] * len(tests)
    try:
        uscite = esegui(template, [t["codice"] for t in tests], risposta, pagina, answer)
    except Exception as e:
        return [("errore", str(e)[:120])] * len(tests)
    return [("ok", "") if u.strip() == "OK" else ("diverso", t["extra"].rstrip(".") + ": " + u.strip().replace("\n", " | "))
            for t, u in zip(tests, uscite)]


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    opz = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(arg) != 1 or "dashboard" not in opz or "quiz" not in opz:
        sys.exit(__doc__)
    lavoro = arg[0]
    dati = json.load(open(os.path.join(lavoro, "dati.json"), encoding="utf-8"))
    quiz = json.load(open(os.path.join(opz["dashboard"], "quiz", opz["quiz"] + ".json"), encoding="utf-8"))
    esiti = {}
    tmp = tempfile.mkdtemp(prefix="php-", dir=lavoro)
    cache = {}

    sys.path.insert(0, str(SKILLS / "materiali-moodle" / "scripts"))
    import da_dashboard as dd
    import domande_chiuse as dc
    basi = dd.databases_quiz(quiz)
    nomi_db = list(basi)

    def prepara(rid):
        """Riga della dashboard → (lingua, contesto, answer, tests, punti, tutto) oppure None."""
        if rid in cache:
            return cache[rid]
        riga = json.load(open(os.path.join(opz["dashboard"], "quiz", opz["quiz"], "domande", rid + ".json"),
                              encoding="utf-8"))
        riga["id"] = rid
        dd.risolvi_tipologie(opz["dashboard"], [riga])   # le tipologie del docente valgono come la loro base
        o, answer, code, tests = sezioni(riga.get("coderunner", ""))
        out = None
        if dc.e_chiusa(riga.get("tipologia")):
            out = ("chiusa", riga, None, [], float(riga.get("punti") or 0), False, o)
            cache[rid] = out
            return out
        if riga.get("tipologia") in ("sito_html", "sito_php"):
            ctx, tests = prepara_sito(quiz, riga)
            out = ("sito", ctx, None, tests, float(riga.get("punti") or 0), False, o)
        elif riga.get("tipologia") in dd.CR_CONTROLLO:
            ctx, tests = prepara_controllo(riga)
            out = ("controllo", ctx, None, tests, float(riga.get("punti") or 0), False, o)
        elif tests and answer:
            punti = float(riga.get("punti") or 0)
            tutto = o.get("allornothing", "1").strip() != "0"
            lingua = dd.linguaggio_cr(riga)
            db = o.get("database") or (nomi_db[0] if len(nomi_db) == 1 else None)
            if lingua in ("sql", "php") and not db:
                sys.exit(f"{rid}: domanda {lingua.upper()} senza database: il quiz ne ha {len(nomi_db)} e la riga non dice quale.")
            if lingua in ("sql", "php") and db not in basi:
                sys.exit(f"{rid}: il database «{db}» non è tra quelli del quiz ({', '.join(basi) or 'nessuno'}).")
            if lingua == "php":
                out = ("php", prepara_php(basi[db], db, tmp) + (db,), answer, tests, punti, tutto, o)
            elif lingua == "sql":
                out = ("sql", prepara_sql(basi[db], db, answer, o, tmp), answer, tests, punti, tutto, o)
            elif lingua == "consegna":
                print(f"{rid}: consegna di file, non rieseguita: si corregge a mano")
            elif code is None:
                out = ("js", None, answer, tests, punti, tutto, o)
            else:
                print(f"{rid}: gapfiller JavaScript, non rieseguito")
        cache[rid] = out
        return out

    def valuta(s, k, rid, p):
        """L'esito di uno studente in una domanda."""
        lingua, ctx, answer, tests, punti, tutto, o = p
        r = s["risposte"][k].strip()
        if (not r or r == "-") and lingua != "chiusa":
            return {"esito": "vuota", "auto": 0, "riga": rid}
        if lingua == "chiusa":
            frazione, testo = dc.valuta(ctx, r, quiz)
            return {"esito": testo, "auto": None if frazione is None else round(punti * frazione, 2), "riga": rid}
        if lingua == "sql":
            e = esito_sql(ctx, answer, tests, r)
        elif lingua == "php":
            e = esito_php(ctx, answer, tests, r)
        elif lingua == "sito":
            e = esito_sito(ctx, tests, r)
        elif lingua == "controllo":
            e = esito_controllo(ctx, tests, r)
        else:
            e = esito_js(answer, tests, r, o)
        passati = sum(1 for x in e if x[0] == "ok")
        if lingua in ("sito", "controllo"):
            pesi = [t["peso"] for t in tests]
            # senza i tag il codice non si può giudicare: il punteggio resta da vedere in Moodle, non è 0
            auto = None if e and e[0][1] == SENZA_TAG else round(punti * sum(p for p, x in zip(pesi, e) if x[0] == "ok") / sum(pesi), 2)
        else:
            auto = punti if passati == len(tests) else (0 if tutto else round(punti * passati / len(tests), 2))
        if passati == len(tests):
            testo = "OK, test superati"
        elif auto is None:
            testo = "ERRORE: " + SENZA_TAG
        elif lingua in ("sito", "controllo") and e[0][0] != "errore":
            # tutti i controlli che mancano: nella pagina il primo, nei DNN.txt l'elenco
            mancano = [x[1] for x in e if x[0] != "ok"]
            testo = f"{passati}/{len(tests)} controlli · " + mancano[0] + (f" (e altri {len(mancano) - 1})" if len(mancano) > 1 else "")
        else:
            i = next(i for i, x in enumerate(e) if x[0] != "ok")
            primo = e[i]                          # il primo test non superato: può non averlo visto lo studente
            quale = "test nascosto: " if tests[i].get("nascosto") else ""
            testo = (f"{passati}/{len(tests)} test · " if not tutto else "") + quale + (
                primo[1] if primo[0] != "errore" else "ERRORE: " + primo[1])
        return {"esito": testo[:160 if lingua in ("sito", "controllo") else 110], "auto": auto, "riga": rid,
                                  "dettaglio": [list(x) for x in e]}

    gruppo = concurrent.futures.ThreadPoolExecutor(max_workers=6)
    for k, dom in dati["domande"].items():
        if not dom.get("riga"):
            continue
        lavori = []
        for s in dati["studenti"]:
            rid = s.get("righe", {}).get(k) or dom["riga"]
            p = prepara(rid) if rid else None
            if p:
                lavori.append((s, k, rid, p))
        # più studenti insieme: chi ha scritto un ciclo infinito non fa aspettare tutti gli altri
        risultati = dict(zip([x[0]["chiave"] for x in lavori], gruppo.map(lambda x: valuta(*x), lavori)))
        if not risultati:
            continue
        lingue = {cache[r][0] for r in dom.get("righe", [dom["riga"]]) if cache.get(r)}
        esiti[k] = {"lingua": "/".join(sorted(lingue)), "studenti": risultati, **({"chiusa": True} if lingue == {"chiusa"} else {})}
        pieni = sum(1 for c, v in risultati.items() if v["esito"].startswith("OK"))
        print(f"D{int(k):02d} {'/'.join(sorted(lingue)).upper()}: {pieni}/{len(dati['studenti'])} con il punteggio pieno in automatico")
        incerti = [s["sigla"] for s in dati["studenti"] if risultati.get(s["chiave"], {}).get("auto", 0) is None]
        if incerti:
            print(f"   ATTENZIONE: punteggio non calcolato per {', '.join(incerti)}: guardalo in Moodle ({risultati[next(c for c, v in risultati.items() if v['auto'] is None)]['esito']})")
    json.dump(esiti, open(os.path.join(lavoro, "esiti.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    posizioni = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")).get("pos", "")
                 for f in glob.glob(os.path.join(opz["dashboard"], "quiz", opz["quiz"], "domande", "*.json"))}
    numeri = sorted(dati["domande"], key=int)

    def passo_prima(s, k, sito):
        """(numero, sito) dello stesso studente nella domanda prima, se è un passo dello stesso sito."""
        for k2 in reversed(numeri[:numeri.index(k)]):
            o2 = sito_della_risposta(s["risposte"].get(k2))
            if o2 is not None and set(o2["files"]) & set(sito["files"]):
                return int(k2), o2
        return None

    for k in dati["domande"]:
        with open(os.path.join(lavoro, f"D{int(k):02d}.txt"), "w", encoding="utf-8") as f:
            for s in dati["studenti"]:
                es = esiti.get(k, {}).get("studenti", {}).get(s["chiave"], {})
                rid = s.get("righe", {}).get(k)
                pos = f"[{posizioni.get(rid, rid)}] " if rid and len(dati["domande"][k].get("righe", [])) > 1 else ""
                testo = s["risposte"][k]
                r2 = rid or dati["domande"][k].get("riga")
                if r2 and cache.get(r2) and cache[r2][0] == "sito":
                    sito = sito_della_risposta(testo)
                    testo = sito_leggibile(testo, passo_prima(s, k, sito) if sito else None)
                    mancano = [x[1] for x in es.get("dettaglio") or [] if x[0] == "diverso"]
                    if len(mancano) > 1:
                        testo = "Controlli non superati:\n" + "\n".join("- " + m for m in mancano) + "\n" + testo
                f.write(f"\n##### {s['sigla']}   {pos}{es.get('esito', '')}\n{testo}\n")
    print("esiti.json scritto; i file D01.txt… hanno l'esito accanto a ogni studente.")


if __name__ == "__main__":
    main()
