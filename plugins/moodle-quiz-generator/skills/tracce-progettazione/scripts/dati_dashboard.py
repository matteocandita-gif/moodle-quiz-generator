#!/usr/bin/env python3
# COPIA di materiali-moodle/scripts/dati_dashboard.py: non modificarla qui. Si rigenera con
# sviluppo/strumenti/allinea_copie.py dalla radice del repository.
"""Dai file salvati dagli strumenti del database (as_file) alla cartella di esportazione, e ritorno.

Le pagine del plugin tengono i dati in un database. Con `as_file: true`, `db_list` e `db_get` salvano i
documenti in un file di testo, uno per riga: questo script lo trasforma nella cartella EXPORT che leggono
tutti gli altri script, così nessuno ricopia righe a mano e l'utente non deve scaricare niente.
Quali strumenti usare è in strumenti-dashboard.md.

Uso:
    python3 dati_dashboard.py EXPORT PERCORSO=FILE [PERCORSO=FILE ...]
    python3 dati_dashboard.py --carica=CARTELLA [--op=set|update|merge] [--versioni=EXPORT]

1. Esportare
    EXPORT    la cartella da riempire: EXPORT/quiz/<id>.json, EXPORT/quiz/<id>/domande/<riga>.json…
    PERCORSO  lo stesso passato allo strumento: una collezione per db_list (quiz/<id>/domande, impostazioni)
              o un documento per db_get (quiz/<id>, impostazioni/seb)
    FILE      il file di testo salvato dallo strumento
    Un elenco sostituisce la collezione già presente in EXPORT, così non restano righe eliminate. Se
    l'elenco ha più pagine (nextCursor non vuoto) si danno tutti i file nello stesso comando, con lo
    stesso PERCORSO. Le versioni dei documenti finiscono in EXPORT/versioni.json: servono per riscriverli.
    Controlla che il numero stampato sia il `count` della risposta dello strumento.

2. Caricare
    CARTELLA  documenti da scrivere, nella stessa forma di EXPORT (per esempio l'uscita di importa_mbz.py)
    Stampa i gruppi da passare uno alla volta, come argomento `files`, a db_write_files: al massimo 50 file
    e 900 KB per gruppo. Con --versioni ogni documento già letto ha il suo `ifVersion`; un documento che
    esiste nel database e non è stato letto viene rifiutato dallo strumento, ed è giusto così.
"""
import json
import os
import re
import shutil
import sys

ID_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")
MAX_FILE, MAX_BYTE, MAX_DOCUMENTO = 50, 900 * 1024, 256 * 1024      # limiti di db_write_files (con margine)


def parti(percorso):
    """Le parti di un percorso del database, controllate."""
    p = percorso.strip("/").split("/")
    if not all(ID_RE.fullmatch(x) for x in p):
        raise SystemExit("ERRORE: «%s» non è un percorso del database (esempi: quiz/<id>/domande, impostazioni/seb)." % percorso)
    return p


def leggi_file(percorso):
    """I documenti salvati con as_file: un oggetto JSON per riga con id, data e version."""
    documenti = []
    try:
        righe = open(percorso, encoding="utf-8-sig").read().split("\n")
    except OSError as e:
        raise SystemExit("ERRORE: non riesco a leggere %s (%s)." % (percorso, e))
    for n, riga in enumerate(righe, 1):
        if not riga.strip():
            continue
        try:
            d = json.loads(riga)
        except ValueError:
            d = None
        if not isinstance(d, dict) or not ID_RE.fullmatch(str(d.get("id") or "")):
            raise SystemExit("ERRORE: %s, riga %d: non è un documento del database. Serve il file salvato da db_list o "
                             "db_get con as_file, non modificato." % (percorso, n))
        if not isinstance(d.get("data"), dict):
            raise SystemExit("ERRORE: il documento «%s» è senza dati (troppo grande per l'elenco): leggilo da solo con "
                             "db_get e as_file, poi passa anche quel file." % d["id"])
        documenti.append(d)
    return documenti


def esporta(export, coppie):
    """coppie: [(percorso del database, file)]. Restituisce le righe di messaggio."""
    letti = [(p, leggi_file(f)) for p, f in coppie]                  # prima si legge tutto: se un file è sbagliato non si tocca EXPORT
    p_versioni = os.path.join(export, "versioni.json")
    versioni = json.load(open(p_versioni, encoding="utf-8")) if os.path.exists(p_versioni) else {}
    svuotate, msg = set(), []
    for percorso, documenti in letti:
        p = parti(percorso)
        if len(p) % 2 == 0:                                          # un documento solo
            if len(documenti) != 1 or documenti[0]["id"] != p[-1]:
                raise SystemExit("ERRORE: per %s mi aspetto un solo documento con id «%s», nel file ci sono: %s."
                                 % (percorso, p[-1], ", ".join(d["id"] for d in documenti[:5]) or "nessuno"))
            p = p[:-1]
        elif "/".join(p) not in svuotate:                            # una collezione: via i documenti di un'esportazione precedente
            svuotate.add("/".join(p))
            cart = os.path.join(export, *p)
            for f in (os.listdir(cart) if os.path.isdir(cart) else []):
                if f.endswith(".json"):
                    os.remove(os.path.join(cart, f))
            testa = "/".join(p) + "/"
            versioni = {k: v for k, v in versioni.items() if not (k.startswith(testa) and "/" not in k[len(testa):])}
        cart = os.path.join(export, *p)
        os.makedirs(cart, exist_ok=True)
        for d in documenti:
            with open(os.path.join(cart, d["id"] + ".json"), "w", encoding="utf-8") as f:
                json.dump(d["data"], f, ensure_ascii=False, indent=1)
            if d.get("version") is not None:
                versioni["/".join(p + [d["id"]])] = d["version"]
        msg.append("%s: %d document%s" % (percorso, len(documenti), "o" if len(documenti) == 1 else "i"))
    os.makedirs(export, exist_ok=True)
    with open(p_versioni, "w", encoding="utf-8") as f:
        json.dump(versioni, f, ensure_ascii=False, indent=1, sort_keys=True)
    return msg


def gruppi(voci):
    """voci: [(percorso del documento, file, versione o None, operazione)] → gruppi per db_write_files."""
    fuori, attuale, peso = [], [], 0
    for percorso, file, versione, op in voci:
        b = len(json.dumps(json.load(open(file, encoding="utf-8")), ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        if b > MAX_DOCUMENTO:
            raise SystemExit("ERRORE: %s pesa %d KB: il database ne accetta al massimo 256 per documento." % (percorso, b // 1024))
        if attuale and (len(attuale) == MAX_FILE or peso + b > MAX_BYTE):
            fuori.append(attuale)
            attuale, peso = [], 0
        voce = {"op": op, "path": percorso, "file_path": os.path.abspath(file)}
        if versione is not None:
            voce["ifVersion"] = versione
        attuale.append(voce)
        peso += b
    return fuori + ([attuale] if attuale else [])


def stampa_gruppi(voci):
    g = gruppi(voci)
    for i, x in enumerate(g, 1):
        print("== gruppo %d di %d: %d documenti" % (i, len(g), len(x)))
        print(json.dumps(x, ensure_ascii=False))
    return len(g)


def versioni_di(export):
    p = os.path.join(export, "versioni.json")
    if not os.path.exists(p):
        raise SystemExit("ERRORE: in %s manca versioni.json: esporta di nuovo con dati_dashboard.py." % export)
    return json.load(open(p, encoding="utf-8"))


def carica(cartella, op, versioni):
    voci = []
    for radice, _, nomi in os.walk(cartella):
        for n in nomi:
            rel = os.path.relpath(os.path.join(radice, n), cartella).replace(os.sep, "/")
            if n.endswith(".json") and rel.count("/") % 2 == 1:      # collezione/documento, a ogni livello
                p = rel[:-5]
                parti(p)
                voci.append((p, os.path.join(radice, n), versioni.get(p), op))
    if not voci:
        raise SystemExit("ERRORE: in %s non ci sono documenti nella forma collezione/documento.json." % cartella)
    voci.sort(key=lambda v: (v[0].count("/"), v[0]))                 # prima il quiz, poi le sue righe
    return voci


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    opz = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
    if opz.get("carica"):
        op = opz.get("op", "set")
        if op not in ("set", "update", "merge"):
            raise SystemExit("ERRORE: --op può essere set, update o merge.")
        stampa_gruppi(carica(opz["carica"], op, versioni_di(opz["versioni"]) if opz.get("versioni") else {}))
        return
    if len(a) < 2 or not all("=" in x for x in a[1:]):
        raise SystemExit(__doc__)
    print("\n".join(esporta(a[0], [tuple(x.split("=", 1)) for x in a[1:]])))
    print("OK: %s" % a[0])


if __name__ == "__main__":
    main()
