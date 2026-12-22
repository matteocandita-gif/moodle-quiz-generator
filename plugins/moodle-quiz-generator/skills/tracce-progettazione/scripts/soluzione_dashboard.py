#!/usr/bin/env python3
"""Il campo «soluzione» di una traccia della dashboard «Tracce di progettazione», dal modello E/R (file .er).

Uso:
    python3 soluzione_dashboard.py MODELLO.er --png ID_ASSET [--tabelle [TABELLE.sql]] [--generata AAAA-MM-GG]
                                  [--uscita FILE.json]

Scrive (su schermo o in FILE.json) il JSON da mettere in `soluzione` del documento della traccia
(references/dashboard.md):
    {"png": ID_ASSET, "ipotesi": [...], "documentazione": "<Markdown>", "schema": "<Markdown>",
     "tabelle": "<CREATE TABLE …>", "query": [{"richiesta": "...", "sql": "..."}], "generata": "AAAA-MM-GG"}

- documentazione e schema sono quelli di diagrammi-er (documentazione.py, schema_relazionale.py --formato=libro);
- le query vengono dai blocchi «query:» del .er, nell'ordine; la pagina le numera da sola (1, 2, 3…),
  quindi nel .er la richiesta si scrive senza numero;
- tabelle (solo con --tabelle) è il codice SQL dei CREATE TABLE in MySQL: serve quando la traccia chiede la
  definizione SQL delle tabelle (testo.presentare.sql_tabelle). Senza un file le genera tabelle_sql.py di
  diagrammi-er dallo stesso modello; le tabelle si provano su MySQL prima di salvarle;
- ID_ASSET è l'id dell'immagine del diagramma caricata come asset della pagina («-» se non c'è ancora:
  il campo png resta vuoto e la scheda mostra la soluzione senza diagramma).
Note e avvisi degli script di diagrammi-er escono su stderr: vanno letti.
"""
import datetime
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
# gli script di diagrammi-er stanno nella skill accanto a questa
sys.path.insert(0, os.path.normpath(os.path.join(QUI, "..", "..", "diagrammi-er", "scripts")))
from modello_er import leggi  # noqa: E402
import documentazione as doc  # noqa: E402
import schema_relazionale as sr  # noqa: E402


def soluzione(testo_er, png, generata, tabelle=None):
    m = leggi(testo_er)
    documentazione, avvisi = doc.documentazione(m)
    relazioni, vincoli = sr.traduci(leggi(testo_er))
    for nota in sr.NOTE:
        print("NOTA: " + nota, file=sys.stderr)
    for av in list(avvisi) + list(sr.AVVISI):
        print("AVVISO: " + av, file=sys.stderr)
    query = []
    for q in m["query"]:
        richiesta = q["titolo"]
        if re.match(r"^\d+[a-z]?[.)]\s", richiesta):
            print("AVVISO: la richiesta «%s» comincia con un numero: la pagina numera già le query" % richiesta,
                  file=sys.stderr)
        query.append({"richiesta": richiesta, "sql": "\n".join(q["sql"]).strip("\n")})
    if not query:
        print("AVVISO: nel .er non ci sono blocchi «query:»", file=sys.stderr)
    s = {"png": None if png in (None, "", "-") else png,
         "ipotesi": list(m["ipotesi"]),
         "documentazione": documentazione,
         "schema": sr.formatta(relazioni, vincoli, "libro"),
         "query": query,
         "generata": generata}
    if tabelle:
        s["tabelle"] = tabelle.strip("\n")
    return s


def main():
    a = sys.argv[1:]
    pos = [x for x in a if not x.startswith("--")]
    opz = {}
    i = 0
    while i < len(a):
        if a[i].startswith("--"):
            k, _, v = a[i][2:].partition("=")
            if not v and i + 1 < len(a) and not a[i + 1].startswith("--"):
                v = a[i + 1]
                pos.remove(v)
                i += 1
            opz[k] = v
        i += 1
    if not pos or "png" not in opz:
        raise SystemExit(__doc__)
    generata = opz.get("generata") or datetime.date.today().isoformat()
    tabelle = open(opz["tabelle"], encoding="utf-8").read() if opz.get("tabelle") else None
    if "tabelle" in opz and not opz["tabelle"]:
        import tabelle_sql
        tabelle, avvisi, note = tabelle_sql.tabelle(open(pos[0], encoding="utf-8").read())
        sr.NOTE.clear(), sr.AVVISI.clear()           # li ristampa lo schema relazionale
        for x in ["NOTA: " + n for n in note] + ["AVVISO: " + av for av in avvisi]:
            print(x, file=sys.stderr)
    s = soluzione(open(pos[0], encoding="utf-8").read(), opz["png"], generata, tabelle)
    testo = json.dumps(s, ensure_ascii=False, indent=1)
    if opz.get("uscita"):
        open(opz["uscita"], "w", encoding="utf-8").write(testo + "\n")
        print("OK: %s" % opz["uscita"], file=sys.stderr)
    else:
        print(testo)


if __name__ == "__main__":
    main()
