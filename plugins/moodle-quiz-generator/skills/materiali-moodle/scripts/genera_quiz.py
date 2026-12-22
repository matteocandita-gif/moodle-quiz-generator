#!/usr/bin/env python3
"""Parte 2 in un comando: dal database esportato della dashboard al Moodle XML e al backup .mbz.

Uso:
    python3 genera_quiz.py EXPORT QUIZ_ID USCITA [--js=CARTELLA] [--sql=CARTELLA] [--php=CARTELLA] [--nome=BASE]
                           [--salta-coderunner] [--varianti=a[,b...]] [--immagini=CARTELLA]
                           [--pdp [--pdp-pei] [--pdp-dichiarazione=mappe|tempo|generica|nessuna]]
                           [--banca-note=FILE] [--senza-note]
    python3 genera_quiz.py FILE.quiz.json USCITA [le stesse opzioni]

EXPORT, QUIZ_ID, USCITA  come per da_dashboard.py
FILE.quiz.json  al posto di EXPORT e QUIZ_ID: il file del pulsante «Scarica il quiz» della dashboard, quando
                la sessione non può salvare il database su file. Viene spacchettato in USCITA/export
                (spacchetta_quiz.py) e il resto procede uguale; l'id del quiz è quello scritto nel file
--js=CARTELLA   cartella scripts/ della skill domande-coderunner-js (serve se il quiz ha righe
                CodeRunner JavaScript); se manca la cerca accanto a materiali-moodle
--sql=CARTELLA  cartella scripts/ della skill domande-coderunner-sql (righe CodeRunner SQL);
                se manca la cerca accanto a materiali-moodle
--php=CARTELLA  cartella scripts/ della skill domande-php-mysqli-mock (righe CodeRunner PHP)
--nome=BASE     nome dei file prodotti (predefinito: quiz); / e \\ diventano -
--immagini=CARTELLA  cartella con le immagini citate nelle tracce come ![testo](nome.png) e i file da scaricare
                citati come [testo](sito-scuola.zip): vengono incorporati nell'XML (allega_immagini.py) e
                quindi nell'.mbz; obbligatoria se ce ne sono. Se l'esportazione contiene la collezione «immagini»
                (EXPORT/immagini, la copia per l'anteprima) dice se è diversa dalla cartella (immagini_dashboard.py)
--varianti=a    verifiche ripetibili: genera solo le varianti indicate (lettera finale della posizione);
                le righe senza tag restano tutte (vedi da_dashboard.py)
--pdp           crea anche la copia PDP (BASE-PDP.mbz) con crea_pdp.py: tolte le posizioni segnate
                «tolta nella PDP» nella dashboard. Solo se il quiz ha «deposito» (le domande stanno in
                una banca nota e la copia si aggancia a quelle della verifica); la banca delle descrizioni
                è EXPORT/impostazioni/pdp.json (documento impostazioni/pdp, su file)

--banca-note=FILE  banca della domanda «Domanda per note e correzioni» (predefinita
                EXPORT/impostazioni/note.json, cioè il documento impostazioni/note, su file). Nelle
                verifiche (impostazione «Domanda per note e correzioni» del quiz, di norma sì nelle verifiche
                e no negli altri quiz; impaginazione "note") la domanda va in apertura, sulla pagina delle istruzioni, a 0
                punti: dopo la correzione il docente ci scrive il feedback complessivo e la griglia compilata.
                Senza la banca la verifica esce senza la domanda, con un avviso
--senza-note    nessuna domanda delle note, anche in una verifica
--senza-immagini  non incorpora immagini e file: il backup serve solo al confronto (importa_mbz.py --confronta),
                non si ripristina

Esegue, nella cartella dove sta (insieme agli script di materiali-moodle):
  1. da_dashboard.py            -> specifica.txt, specifica-js.txt, specifica-sql.txt, impaginazione.json
  2. crea_xml.py                -> parti/domande.xml
  3. crea_xml.py della skill JS -> parti/coderunner-js.xml (gli output attesi li calcola Node);
     esercizi liberi HTML/CSS e corrispondenze li scrive già da_dashboard.py in domande-dirette.xml
  3c. php_attesi.py (output attesi eseguendo la soluzione con PHP e il template del prototipo) e
      crea_xml.py --verifica della skill PHP -> parti/coderunner-php.xml
  3b. crea_xml.py della skill SQL -> parti/coderunner-sql.xml (costruisce i database, calcola gli output
     con l'emulatore di sqlite3 e allega il database a ogni domanda)
  4. unisci_xml.py              -> BASE.xml (poi i tag delle varianti e le immagini, se ci sono)
  5. controlla_xml.py
  6. crea_mbz.py                -> BASE.mbz (solo se non mancano righe: con --salta-coderunner no)
Si ferma al primo passo che fallisce e ne mostra l'output.
"""
import glob
import html
import json
import re
import os
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import immagini_dashboard  # noqa: E402


def esegui(args, passo):
    print("== %s" % passo)
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out)
    if r.returncode != 0:
        raise SystemExit("FERMO al passo «%s»" % passo)


def metti_tag(percorso, tag_nomi):
    """Aggiunge <tags> alle domande dell'XML finale (le varianti delle verifiche ripetibili)."""
    testo = open(percorso, encoding="utf-8").read()
    fatti = []

    def sost(m):
        blocco = m.group(0)
        n = re.search(r"<name>\s*<text>(.*?)</text>", blocco, re.S)
        nome = html.unescape(n.group(1)) if n else None
        if nome in tag_nomi and "<tags>" not in blocco:
            fatti.append(nome)
            t = html.escape(tag_nomi[nome], quote=False)
            return blocco.replace("</question>", "    <tags>\n      <tag><text>%s</text></tag>\n    </tags>\n  </question>" % t)
        return blocco
    testo = re.sub(r'<question type="(?!category)[^"]*">.*?</question>', sost, testo, flags=re.S)
    mancano = sorted(set(tag_nomi) - set(fatti))
    if mancano:
        raise SystemExit("FERMO: domande con tag non trovate nell'XML: %s" % mancano)
    open(percorso, "w", encoding="utf-8").write(testo)
    return "OK: %d domande con tag" % len(fatti)


def cerca_js(skill="domande-coderunner-js"):
    """Cartella scripts/ di una skill sorella: prima accanto a questa skill (stesso plugin),
    poi nelle cartelle dove Claude installa le skill."""
    for pat in [os.path.join(QUI, "..", "..", skill, "scripts"),
                os.path.join(QUI, "..", skill, "scripts"),
                "/mnt/skills/*/%s/scripts" % skill,
                "/mnt/skills/*/*/%s/scripts" % skill,
                "/root/.claude/skills/*/%s/scripts" % skill,
                "/root/.claude/skills/*/*/%s/scripts" % skill,
                os.path.expanduser("~/.claude/skills/*/*/%s/scripts" % skill)]:
        for d in glob.glob(pat):
            if os.path.exists(os.path.join(d, "crea_xml.py")):
                return os.path.abspath(d)
    return None


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) == 2 and os.path.isfile(a[0]):
        # il file del pulsante «Scarica il quiz» della dashboard: si spacchetta in USCITA/export
        sys.path.insert(0, QUI)
        import spacchetta_quiz
        usc = a[1]
        export = os.path.join(usc, "export")
        print("== file scaricato dalla dashboard")
        qid, msg = spacchetta_quiz.spacchetta(a[0], export)
        print("\n".join(msg))
    elif len(a) == 3:
        export, qid, usc = a
    else:
        raise SystemExit(__doc__)
    opz = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
    salta = "--salta-coderunner" in sys.argv
    base = re.sub(r"[/\\]", "-", opz.get("nome", "quiz"))
    parti = os.path.join(usc, "parti")
    os.makedirs(parti, exist_ok=True)

    esegui([os.path.join(QUI, "da_dashboard.py"), export, qid, usc] + (["--salta-coderunner"] if salta else [])
           + (["--varianti=" + opz["varianti"]] if opz.get("varianti") else []), "conversione dal database")
    xmls = []
    if "=== question" in open(os.path.join(usc, "specifica.txt"), encoding="utf-8").read():
        xmls.append(os.path.join(parti, "domande.xml"))
        esegui([os.path.join(QUI, "crea_xml.py"), os.path.join(usc, "specifica.txt"), xmls[0]], "XML delle domande")
    spec_js = os.path.join(usc, "specifica-js.txt")
    if os.path.exists(spec_js):
        js = opz.get("js") or cerca_js()
        if not js:
            raise SystemExit("Servono gli script di domande-coderunner-js: indica la cartella con --js=")
        xmls.append(os.path.join(parti, "coderunner-js.xml"))
        esegui([os.path.join(js, "crea_xml.py"), spec_js, xmls[-1]], "XML CodeRunner JavaScript")
    spec_sql = os.path.join(usc, "specifica-sql.txt")
    if os.path.exists(spec_sql):
        sq = opz.get("sql") or cerca_js("domande-coderunner-sql")
        if not sq:
            raise SystemExit("Servono gli script di domande-coderunner-sql: indica la cartella con --sql=")
        xmls.append(os.path.join(parti, "coderunner-sql.xml"))
        esegui([os.path.join(sq, "crea_xml.py"), spec_sql, xmls[-1], "--cartella-db", os.path.join(usc, "database")],
               "XML CodeRunner SQL")
    spec_php = os.path.join(usc, "specifica-php.txt")
    if os.path.exists(spec_php):
        ph = opz.get("php") or cerca_js("domande-php-mysqli-mock")
        if not ph:
            raise SystemExit("Servono gli script di domande-php-mysqli-mock: indica la cartella con --php=")
        sys.path.insert(0, QUI)
        from php_attesi import prepara_sqlite3
        print("== client sqlite3 per PHP: " + prepara_sqlite3())   # anche per i sottoprocessi
        esegui([os.path.join(QUI, "php_attesi.py"), spec_php, "--php=" + ph], "output attesi PHP")
        xmls.append(os.path.join(parti, "coderunner-php.xml"))
        esegui([os.path.join(ph, "crea_xml.py"), spec_php, xmls[-1], "--verifica"], "XML CodeRunner PHP")
    web = os.path.join(usc, "domande-dirette.xml")
    if os.path.exists(web):
        xmls.append(web)
    if not xmls:
        raise SystemExit("Nessuna domanda da convertire")
    finale = os.path.join(usc, base + ".xml")
    if len(xmls) > 1:
        esegui([os.path.join(QUI, "unisci_xml.py"), finale] + xmls, "unione")
    else:
        open(finale, "w", encoding="utf-8").write(open(xmls[0], encoding="utf-8").read())
    ptag = os.path.join(usc, "tag.json")
    if os.path.exists(ptag):
        print("== tag delle varianti")
        print(metti_tag(finale, json.load(open(ptag, encoding="utf-8"))))
    contenuto = open(finale, encoding="utf-8").read()
    if "--senza-immagini" in sys.argv:
        contenuto = re.sub(r"<file [^>]*>@@DA_CARTELLA@@</file>\n?", "", contenuto)
        open(finale, "w", encoding="utf-8").write(contenuto)
    elif "@@PLUGINFILE@@" in contenuto or "@@DA_CARTELLA@@" in contenuto:
        if not opz.get("immagini"):
            raise SystemExit("Le tracce citano delle immagini o dei file da scaricare: indica la cartella che li "
                             "contiene con --immagini=")
        esegui([os.path.join(QUI, "allega_immagini.py"), finale, opz["immagini"]], "immagini")
        # l'anteprima della dashboard usa una copia delle immagini: se è diversa da quella della cartella va detto
        for riga in immagini_dashboard.avvisi(export, qid, opz["immagini"]):
            print(riga)
    esegui([os.path.join(QUI, "controlla_xml.py"), finale], "controllo")
    if salta:
        print("== .mbz non creato: mancano le righe CodeRunner lasciate fuori. Uniscile all'XML e lancia crea_mbz.py.")
        return
    esegui([os.path.join(QUI, "crea_mbz.py"), finale, os.path.join(usc, "impaginazione.json"),
            os.path.join(usc, base + ".mbz")], "backup .mbz")
    imp = json.load(open(os.path.join(usc, "impaginazione.json"), encoding="utf-8"))
    con_note = False
    if imp.get("note", imp.get("preset") == "verifica") and "--senza-note" not in sys.argv:
        bnote = opz.get("banca-note") or os.path.join(export, "impostazioni", "note.json")
        if os.path.exists(bnote):
            mbz = os.path.join(usc, base + ".mbz")
            esegui([os.path.join(QUI, "crea_pdp.py"), "--aggiungi-note", mbz, bnote, mbz + ".tmp"], "domanda delle note")
            os.replace(mbz + ".tmp", mbz)
            con_note = True
        else:
            print("AVVISO: manca la banca della domanda delle note (%s): la verifica esce senza. "
                  "Come prepararla: references/verifiche.md, «La banca delle domande di servizio»" % bnote)
    print("FATTO: %s e %s" % (finale, os.path.join(usc, base + ".mbz")))
    if "--pdp" in sys.argv:
        if not imp.get("banca"):
            raise SystemExit("ERRORE: copia PDP dalla dashboard solo per un quiz con «deposito»: le domande della "
                             "verifica devono stare in una banca nota. Altrimenti usa crea_pdp.py con il backup "
                             "della verifica ripristinata.")
        voci = [d for s in imp["sezioni"] for d in s["domande"]]
        togli = [str(i + (1 if con_note else 0)) for i, d in enumerate(voci, 1) if d.get("pdp")]   # la domanda delle note è lo slot 1
        if not togli:
            raise SystemExit("ERRORE: nessuna posizione segnata «tolta nella PDP» nella dashboard.")
        banca = opz.get("banca-pdp") or os.path.join(export, "impostazioni", "pdp.json")
        if not os.path.exists(banca):
            raise SystemExit("ERRORE: manca la banca delle descrizioni PDP (%s). Come prepararla: "
                             "references/verifiche.md, «La banca delle domande di servizio»" % banca)
        cmd = [os.path.join(QUI, "crea_pdp.py"), os.path.join(usc, base + ".mbz"), banca,
               os.path.join(usc, base + "-PDP.mbz"), "--togli=" + ",".join(togli)]
        if "--pdp-pei" in sys.argv:
            cmd.append("--pei")
        if opz.get("pdp-dichiarazione"):
            cmd.append("--dichiarazione=" + opz["pdp-dichiarazione"])
        esegui(cmd, "copia PDP")
        print("FATTO: %s" % os.path.join(usc, base + "-PDP.mbz"))


if __name__ == "__main__":
    main()
