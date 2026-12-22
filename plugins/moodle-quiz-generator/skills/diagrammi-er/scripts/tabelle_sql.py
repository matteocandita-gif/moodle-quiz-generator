#!/usr/bin/env python3
"""Dal modello E/R (file .er) alla definizione delle tabelle in SQL per MySQL 8 (CREATE TABLE con i vincoli).

Uso:
    python3 tabelle_sql.py MODELLO.er [--uscita=TABELLE.sql]

Le tabelle sono quelle di schema_relazionale.py, nell'ordine in cui si possono creare (prima quelle puntate dalle
chiavi esterne). Tipi e vincoli vengono dalle righe «tipo ATTRIBUTO: TIPO; VINCOLI» della descrizione:

    Testo fisso; lunghezza 8        CHAR(8)
    Testo; lunghezza ≤ 30           VARCHAR(30)
    Intero, Data, Orario, Data-ora  INT, DATE, TIME, DATETIME
    Decimale                        DECIMAL(8,2); con «cifre 5,1» DECIMAL(5,1)
    Booleano                        BOOLEAN
    Elenco; valori ammessi: {A, B}  VARCHAR con CHECK (… IN ('A', 'B'))
    valore > 0, ≥ DataInizio,       CHECK (Campo > 0), CHECK (Campo >= DataInizio)
    successiva a DataFirma          CHECK (Campo > DataFirma)
    unico, unico insieme a B        UNIQUE

NOT NULL per tutti i campi che non sono facoltativi; UNIQUE per le chiavi esterne delle associazioni 1 a 1. Una riga
«check TABELLA: ESPRESSIONE» della descrizione aggiunge un CHECK che non sta nei tipi (per esempio
«check Volontari: CodFiscaleTutor <> CodFiscale»).

Quello che non riesce a tradurre lo scrive come AVVISO, e i vincoli «vincolo:» del modello come NOTA: vanno guardati uno
per uno. Le tabelle si provano sempre su MySQL prima di consegnarle.
"""
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from modello_er import leggi  # noqa: E402
import schema_relazionale as sr  # noqa: E402

SEMPLICI = {"intero": "INT", "data": "DATE", "orario": "TIME", "data-ora": "DATETIME", "booleano": "BOOLEAN"}
SEGNI = {"≥": ">=", "≤": "<=", ">=": ">=", "<=": "<=", ">": ">", "<": "<", "≠": "<>", "<>": "<>"}
SEGNO = r"(≥|≤|>=|<=|<>|≠|>|<)"


def apici(v):
    return "'%s'" % v.strip().replace("'", "''")


def dividi_vincoli(testo):
    """I vincoli separati da ; o da virgole, senza tagliare le graffe dei valori ammessi e «cifre 5,1»."""
    pezzi, cur, liv = [], "", 0
    for i, c in enumerate(testo):
        liv += (c == "{") - (c == "}")
        numero = c == "," and testo[i - 1:i].isdigit() and testo[i + 1:i + 2].isdigit()
        if c in ";," and not liv and not numero:
            pezzi.append(cur)
            cur = ""
        else:
            cur += c
    return [p.strip() for p in pezzi + [cur] if p.strip()]


def traduci_campo(rel, c, avvisi):
    """(tipo SQL, è unico da solo, [CHECK], [gruppi unici]) di un attributo."""
    dove = "%s.%s" % (rel.nome, c.nome)
    tipo, vincoli = c.tipo or ("", "")
    t = tipo.strip().lower()
    lung = cifre = None
    unico, check, gruppi, valori = False, [], [], None
    for v in dividi_vincoli(vincoli):
        m = re.fullmatch(r"lunghezza\s*(?:≤|<=|massima)?\s*(\d+)", v, re.I)
        if m:
            lung = int(m.group(1))
            continue
        m = re.fullmatch(r"cifre\s*(\d+)\s*,\s*(\d+)", v, re.I)
        if m:
            cifre = (int(m.group(1)), int(m.group(2)))
            continue
        m = re.fullmatch(r"(?:valori ammessi\s*:?\s*)?\{(.*)\}", v, re.I | re.S)
        if m:
            valori = [x.strip() for x in m.group(1).split(",") if x.strip()]
            continue
        m = re.fullmatch(r"(?:valore|valori)?\s*%s\s*(-?\d+(?:[.,]\d+)?)" % SEGNO, v, re.I)
        if m:
            check.append("%s %s %s" % (c.nome, SEGNI[m.group(1)], m.group(2).replace(",", ".")))
            continue
        m = re.fullmatch(r"(?:valore\s+)?(?:compres[oa]\s+)?tra\s+(-?\d+)\s+e\s+(-?\d+)", v, re.I)
        if m:
            check.append("%s BETWEEN %s AND %s" % (c.nome, m.group(1), m.group(2)))
            continue
        m = re.fullmatch(r"(?:%s|(successiv[oa] a|dopo)|(precedente a|prima di))\s*([A-Za-z_]\w*)" % SEGNO, v, re.I)
        if m and rel.ha(m.group(4)):
            check.append("%s %s %s" % (c.nome, SEGNI[m.group(1)] if m.group(1) else (">" if m.group(2) else "<"), m.group(4)))
            continue
        if re.fullmatch(r"unic[oa]", v, re.I):
            unico = True
            continue
        m = re.fullmatch(r"unic[oa] insieme a\s+(.+)", v, re.I)
        if m:
            altri = [x.strip() for x in re.split(r"\s+e\s+|,", m.group(1))]
            if all(rel.ha(x) for x in altri):
                gruppi.append([c.nome] + altri)
                continue
        avvisi.append("%s: non so tradurre il vincolo «%s»: scrivilo con una riga «check %s: …» o lascialo tra i vincoli "
                      "non esprimibili" % (dove, v, rel.nome))
    if valori:
        check.insert(0, "%s IN (%s)" % (c.nome, ", ".join(apici(x) for x in valori)))
    if t == "testo fisso":
        if not lung:
            avvisi.append("%s: Testo fisso senza lunghezza, uso CHAR(10)" % dove)
        sql = "CHAR(%d)" % (lung or 10)
    elif t in ("testo", "elenco"):
        if t == "testo" and not lung:
            avvisi.append("%s: Testo senza lunghezza, uso VARCHAR(100)" % dove)
        # un elenco ha la larghezza del valore più lungo, arrotondata alla decina
        larga = max([len(x) for x in valori or ["x" * 50]])
        sql = "VARCHAR(%d)" % (lung or (100 if t == "testo" else -(-larga // 10) * 10))
    elif t == "decimale":
        sql = "DECIMAL(%d,%d)" % (cifre or (8, 2))
    elif t in SEMPLICI:
        sql = SEMPLICI[t]
    else:
        avvisi.append("%s: %s, uso VARCHAR(50)" % (dove, "tipo «%s» sconosciuto" % tipo if tipo else "manca il tipo"))
        sql = "VARCHAR(50)"
    return sql, unico, check, gruppi


def campo_finale(c):
    """Il campo a cui una chiave esterna arriva, anche passando per altre chiavi esterne: ne prende il tipo."""
    while c.rif:
        c = c.rif[1]
    return c


def in_ordine(relazioni):
    """Prima le tabelle puntate; le chiavi esterne che chiudono un giro si aggiungono dopo, con ALTER TABLE."""
    fatte, resto, rimandate = [], list(relazioni), set()
    while resto:
        pronta = next((r for r in resto if all(c.rif is None or c.rif[0] is r or c.rif[0] in fatte
                                               or (r.nome, c.gruppo) in rimandate for c in r.campi)), None)
        if pronta is None:
            # giro: si rimanda una chiave esterna che non sta nella chiave primaria
            r, c = next(((r, c) for r in resto for c in r.campi if c.rif and not c.pk and c.rif[0] not in fatte), (None, None))
            if r is None:
                raise SystemExit("ERRORE: le tabelle %s si puntano a vicenda con la chiave primaria"
                                 % ", ".join(x.nome for x in resto))
            rimandate.add((r.nome, c.gruppo))
            continue
        fatte.append(pronta)
        resto.remove(pronta)
    return fatte, rimandate


def tabelle(testo_er):
    """(codice SQL, avvisi, note)."""
    m = leggi(testo_er)
    relazioni, _ = sr.traduci(m)
    avvisi, blocchi, dopo = [], [], []
    ordine, rimandate = in_ordine(relazioni)
    extra = {}
    for tab, espr in m["check"]:
        r = next((r for r in relazioni if r.nome.lower() == tab.lower()), None)
        if r is None:
            raise SystemExit("ERRORE: «check %s: …»: nello schema non c'è la tabella «%s» (ci sono: %s)"
                             % (tab, tab, ", ".join(x.nome for x in relazioni)))
        extra.setdefault(r.nome, []).append(espr)
    for r in ordine:
        campi = sr.campi_ordinati(r)
        pk = [c for c in campi if c.pk]
        unici = [[c.nome for c in g] for g in r.unici]
        righe, sotto, check = [], [], []
        for c in campi:
            sql, unico, ck, gruppi = traduci_campo(r, c, avvisi) if not c.fk else (None, False, [], [])
            if c.fk:
                sql = traduci_campo(c.rif[0], campo_finale(c), [])[0]
            riga = "%s %s" % (c.nome, sql)
            if len(pk) == 1 and c.pk:
                riga += " PRIMARY KEY"
            elif not c.pk and not c.facoltativo:
                riga += " NOT NULL"
            if unico or [c.nome] in unici:
                riga += " UNIQUE"
            righe.append(riga)
            check += ck
            sotto += ["UNIQUE (%s)" % ", ".join(g) for g in gruppi]
        if len(pk) > 1:
            sotto.insert(0, "PRIMARY KEY (%s)" % ", ".join(c.nome for c in pk))
        sotto += ["UNIQUE (%s)" % ", ".join(g) for g in unici if len(g) > 1]
        gruppi_fk = {}
        for c in campi:
            if c.fk:
                gruppi_fk.setdefault(c.gruppo, []).append(c)
        for g, cc in gruppi_fk.items():
            fk = "FOREIGN KEY (%s) REFERENCES %s(%s)" % (", ".join(c.nome for c in cc), cc[0].rif[0].nome,
                                                        ", ".join(c.rif[1].nome for c in cc))
            if (r.nome, g) in rimandate:
                dopo.append("ALTER TABLE %s\n    ADD %s;" % (r.nome, fk))
            else:
                sotto.append(fk)
        sotto += ["CHECK (%s)" % x for x in check + extra.get(r.nome, [])]
        blocchi.append("CREATE TABLE %s (\n    %s\n);" % (r.nome, ",\n    ".join(righe + sotto)))
    note = ["vincoli del modello da guardare uno per uno: se uno si controlla su una riga sola e qui sopra non c'è, aggiungi "
            "«check TABELLA: …» nella descrizione; altrimenti resta non esprimibile:\n" +
            "\n".join("  - " + v for v in m["vincoli"])] if m["vincoli"] else []
    return "\n\n".join(blocchi + dopo) + "\n", avvisi, note


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        raise SystemExit(__doc__)
    opz = dict(x[2:].split("=", 1) if "=" in x else (x[2:], "1") for x in sys.argv[1:] if x.startswith("--"))
    testo, avvisi, note = tabelle(open(a[0], encoding="utf-8").read())
    for n in note:
        print("NOTA: " + n, file=sys.stderr)
    for av in avvisi:
        print("AVVISO: " + av, file=sys.stderr)
    if opz.get("uscita"):
        open(opz["uscita"], "w", encoding="utf-8").write(testo)
        print("OK: %s" % opz["uscita"], file=sys.stderr)
    else:
        sys.stdout.write(testo)


if __name__ == "__main__":
    main()
