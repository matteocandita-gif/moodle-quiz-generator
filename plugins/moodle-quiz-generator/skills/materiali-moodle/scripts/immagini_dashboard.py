#!/usr/bin/env python3
"""Le immagini di un quiz: confronto tra la dashboard «Bozze dei quiz» (copia per l'anteprima) e la cartella del
computer (gli originali, quelli che finiscono nel backup).

Uso:
    python3 immagini_dashboard.py EXPORT QUIZ_ID CARTELLA [--carica=FILE] [--assets=FILE --ops=FILE]

EXPORT, QUIZ_ID  l'esportazione della dashboard, come per genera_quiz.py; in più la collezione «immagini» in
                 EXPORT/immagini/<id>.json (un documento per immagine: quiz, nome, asset, sha256, byte, w, h, quando)
CARTELLA         la cartella delle immagini del quiz
--carica=FILE    scrive l'elenco dei file da caricare: una lista di gruppi (al massimo 25), ognuno da passare
                 com'è all'argomento «files» dello strumento upload_asset
--assets=FILE    la risposta di list_assets (o di upload_asset) salvata in un file, dopo il caricamento: dall'impronta
                 sha256 si ricava l'id di ogni file. Con --ops=FILE scrive le operazioni per db_write

Per ogni immagine citata (nelle tracce, o in «immagini:» dei siti con l'editor) dice se nella dashboard è uguale,
diversa o assente, e se manca nella cartella. Non scrive niente nella dashboard e non cambia i file.
genera_quiz.py fa lo stesso confronto da solo e stampa solo le differenze.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import sys

IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
FORNITE_RE = re.compile(r"(?m)^immagini\s*:\s*(.+)$")


def leggi(p):
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return d


def dati(d):
    return d.get("data", d) if isinstance(d, dict) else {}


def citate(export, qid):
    """I nomi delle immagini citate nelle righe del quiz, nell'ordine in cui compaiono."""
    righe = [dati(leggi(p)) for p in glob.glob(os.path.join(export, "quiz", qid, "domande", "*.json"))]
    nomi = []
    for r in sorted(righe, key=lambda r: float(r.get("ordine") or 0)):
        nomi += IMG_RE.findall(str(r.get("traccia") or ""))
        m = FORNITE_RE.search(str(r.get("coderunner") or ""))
        if m:
            nomi += [x.strip() for x in re.split(r"[,;]", m.group(1)) if x.strip()]
    return list(dict.fromkeys(nomi))


def registrate(export, qid):
    """nome -> documento della collezione «immagini» per questo quiz (con «_version», se l'esportazione ce l'ha).
    None se l'esportazione non contiene la collezione: allora non si può dire che un'immagine manca."""
    cartella = os.path.join(export, "immagini")
    if not os.path.isdir(cartella):
        return None
    out = {}
    for p in glob.glob(os.path.join(cartella, "*.json")):
        d = leggi(p)
        r = dict(dati(d))
        if r.get("quiz") == qid and r.get("nome"):
            r["_version"] = d.get("version") if "data" in d else None
            r["_id"] = d.get("id") or os.path.splitext(os.path.basename(p))[0]
            out[r["nome"]] = r
    return out


def impronta(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def confronta(export, qid, cartella):
    """Lista di (nome, stato, percorso o None, documento o None); stato: uguale, diversa, da caricare,
    non in cartella, non più citata."""
    reg = registrate(export, qid) or {}
    out, nomi = [], citate(export, qid)
    for n in nomi:
        p = os.path.join(cartella, n)
        if not os.path.isfile(p):
            out.append((n, "non in cartella", None, reg.get(n)))
        elif n not in reg:
            out.append((n, "da caricare", p, None))
        else:
            out.append((n, "uguale" if reg[n].get("sha256") == impronta(p) else "diversa", p, reg[n]))
    return out + [(n, "non più citata", None, r) for n, r in sorted(reg.items()) if n not in nomi]


def avvisi(export, qid, cartella):
    """Le righe da stampare quando si genera il backup: solo ciò che l'utente deve sapere."""
    if registrate(export, qid) is None:
        return ["Immagini: l'esportazione non contiene la collezione «immagini», quindi non so se quelle viste "
                "nell'anteprima della dashboard sono uguali a quelle della cartella."] if citate(export, qid) else []
    C = confronta(export, qid, cartella)
    per = lambda s: [c[0] for c in C if c[1] == s]
    out = []
    if per("diversa"):
        out.append("ATTENZIONE: nel backup vanno le immagini della cartella, ma nell'anteprima della dashboard ce n'è "
                   "una versione diversa: %s. Dillo all'utente, che può aver approvato l'altra, e carica quelle della "
                   "cartella." % ", ".join(per("diversa")))
    if per("da caricare"):
        out.append("Immagini che l'utente non ha potuto vedere nell'anteprima, perché non sono caricate nella "
                   "dashboard: %s." % ", ".join(per("da caricare")))
    if not out and C:
        out.append("Immagini: quelle dell'anteprima della dashboard sono uguali a quelle della cartella.")
    return out


def misure(p):
    """Larghezza e altezza in pixel (0, 0 se non si leggono): la pagina le usa per non saltare mentre carica."""
    try:
        from PIL import Image
        with Image.open(p) as i:
            return i.size
    except Exception:
        return 0, 0


def id_documento(qid, nome):
    return qid + "--" + re.sub(r"[^A-Za-z0-9_-]", "_", nome)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
    if len(a) != 3 or ("ops" in o) != ("assets" in o):
        raise SystemExit(__doc__)
    export, qid, cartella = a
    if not os.path.isdir(cartella):
        raise SystemExit("ERRORE: la cartella %s non c'è" % cartella)
    C = confronta(export, qid, cartella)
    if not C:
        print("Il quiz «%s» non cita immagini." % qid)
        return
    for n, stato, _, _ in C:
        print("%-16s %s" % (stato, n))
    nuove = [c for c in C if c[1] in ("da caricare", "diversa")]
    if o.get("carica"):
        files = [{"name": n, "path": os.path.abspath(p)} for n, _, p, _ in nuove]
        gruppi = [files[i:i + 25] for i in range(0, len(files), 25)]
        with open(o["carica"], "w", encoding="utf-8") as f:
            json.dump(gruppi, f, ensure_ascii=False, indent=1)
        print("%d file da caricare in %d gruppi -> %s" % (len(files), len(gruppi), o["carica"]))
    if o.get("ops"):
        per_sha = {x.get("source_sha256") or x.get("sha256"): x["opaque_id"] for x in leggi(o["assets"])["assets"]}
        adesso = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        ops, mancano = [], []
        for n, _, p, doc in nuove:
            sha = impronta(p)
            if sha not in per_sha:
                mancano.append(n)
                continue
            w, h = misure(p)
            op = {"op": "set", "path": "immagini/" + (doc["_id"] if doc else id_documento(qid, n)),
                  "data": {"quiz": qid, "nome": n, "asset": per_sha[sha], "sha256": sha, "byte": os.path.getsize(p),
                           "w": w, "h": h, "quando": adesso}}
            if doc:
                if not doc.get("_version"):
                    raise SystemExit("ERRORE: %s è già nella dashboard ma l'esportazione non ha la versione del "
                                     "documento: rileggilo con db_get" % n)
                op["ifVersion"] = doc["_version"]
            ops.append(op)
        if mancano:
            raise SystemExit("ERRORE: non ancora caricate con upload_asset: " + ", ".join(mancano))
        with open(o["ops"], "w", encoding="utf-8") as f:
            json.dump(ops, f, ensure_ascii=False, indent=1)
        print("%d operazioni per db_write -> %s" % (len(ops), o["ops"]))


if __name__ == "__main__":
    main()
