#!/usr/bin/env python3
"""Le immagini e i file da scaricare di un quiz: confronto tra la dashboard «Bozze dei quiz» (copia per l'anteprima) e la cartella del
computer (gli originali, quelli che finiscono nel backup).

Uso:
    python3 immagini_dashboard.py EXPORT QUIZ_ID CARTELLA [--carica=FILE] [--ids=FILE] [--scrivi=CARTELLA]
    python3 immagini_dashboard.py EXPORT QUIZ_ID CARTELLA --prendi [--scaricate=CARTELLA]

EXPORT, QUIZ_ID  l'esportazione della dashboard, come per genera_quiz.py; in più la collezione «immagini» in
                 EXPORT/immagini/<id>.json (un documento per immagine: quiz, nome, asset, sha256, byte, w, h, quando)
CARTELLA         la cartella delle immagini del quiz
--carica=FILE    scrive l'elenco dei file da caricare: una lista di gruppi (al massimo 25), ognuno da passare
                 com'è all'argomento «files» dello strumento upload_asset
--ids=FILE       dopo il caricamento, un file di testo con una riga per immagine: l'inizio dell'impronta «source_sha256»
                 (almeno 8 caratteri) e l'«opaque_id», separati da uno spazio, presi dalla risposta di upload_asset
                 (o di list_assets). L'ordine non conta: ogni id si abbina al suo file dall'impronta
--scrivi=CARTELLA  scrive un file per ogni documento da registrare nella dashboard e stampa i gruppi da passare uno
                 alla volta, com'è, all'argomento «files» dello strumento db_write_files. Serve --ids se ci sono immagini
--prendi         il contrario: riempie CARTELLA con le copie della dashboard, per generare il backup dove gli originali
                 non ci sono. I file da scaricare vengono da EXPORT/allegati (collezione «allegati»); le immagini dalla
                 cartella --scaricate, dove sono state salvate con read_asset: si riconoscono dall'impronta, quindi
                 il nome non conta. I file che in CARTELLA ci sono già non si toccano. Dice che cosa manca

I file citati come [testo](sito.zip) non possono stare tra gli «assets» della pagina, che non accettano gli .zip: il
contenuto va in base64 nella collezione «allegati», a pezzi, e il documento in «immagini» ha «parti» (gli id dei pezzi,
in ordine) al posto di «asset». Al massimo 2 MB per file.

Per ogni immagine o file citato (nelle tracce, o in «immagini:» dei siti con l'editor) dice se nella dashboard è uguale,
diversa o assente, e se manca nella cartella. Non scrive niente nella dashboard e non cambia i file.
genera_quiz.py fa lo stesso confronto da solo e stampa solo le differenze.
"""
import base64
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import sys

import dati_dashboard

IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
LINK_RE = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^)\s]+)\)")
TIPI_IMG = ("png", "jpg", "jpeg", "gif", "svg", "webp")
TIPI_FILE = ("zip", "html", "htm", "css", "js", "txt", "pdf", "docx", "xlsx")
PEZZO, MAX_ALLEGATO = 180000, 2 * 1024 * 1024        # come nella pagina: PEZZO è multiplo di 3, ogni pezzo si decodifica da solo
FORNITE_RE = re.compile(r"(?m)^immagini\s*:\s*(.+)$")


def leggi(p):
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return d


def dati(d):
    return d.get("data", d) if isinstance(d, dict) else {}


def estensione(nome):
    return nome.rsplit(".", 1)[-1].lower()


def e_file(nome):
    """Un file da scaricare, che nella dashboard sta in «allegati» e non tra gli assets."""
    return estensione(nome) in TIPI_FILE


def citate(export, qid):
    """I nomi delle immagini e dei file da scaricare citati nelle righe del quiz, nell'ordine in cui compaiono."""
    righe = [dati(leggi(p)) for p in glob.glob(os.path.join(export, "quiz", qid, "domande", "*.json"))]
    nomi = []
    for r in sorted(righe, key=lambda r: float(r.get("ordine") or 0)):
        traccia = str(r.get("traccia") or "")
        nomi += IMG_RE.findall(traccia)
        nomi += [n for n in LINK_RE.findall(traccia) if not re.match(r"[a-z]+:", n, re.I) and estensione(n) in TIPI_IMG + TIPI_FILE]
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
    p_versioni = os.path.join(export, "versioni.json")               # le scrive dati_dashboard.py
    versioni = leggi(p_versioni) if os.path.exists(p_versioni) else {}
    out = {}
    for p in glob.glob(os.path.join(cartella, "*.json")):
        d = leggi(p)
        r = dict(dati(d))
        if r.get("quiz") == qid and r.get("nome"):
            r["_id"] = d.get("id") or os.path.splitext(os.path.basename(p))[0]
            r["_version"] = d.get("version") if "data" in d else versioni.get("immagini/" + r["_id"])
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
        return ["Immagini e file: l'esportazione non contiene la collezione «immagini», quindi non so se quelli della "
                "dashboard sono uguali a quelli della cartella."] if citate(export, qid) else []
    C = confronta(export, qid, cartella)
    per = lambda s: [c[0] for c in C if c[1] == s]
    out = []
    if per("diversa"):
        out.append("ATTENZIONE: nel backup vanno le immagini e i file della cartella, ma nella dashboard ce n'è "
                   "una versione diversa: %s. Dillo all'utente, che può aver approvato l'altra, e carica quelli della "
                   "cartella." % ", ".join(per("diversa")))
    if per("da caricare"):
        out.append("Immagini e file non caricati nella dashboard, che l'utente non ha potuto vedere e che «Esporta» non "
                   "troverebbe: %s." % ", ".join(per("da caricare")))
    if not out and C:
        out.append("Immagini e file: quelli della dashboard sono uguali a quelli della cartella.")
    return out


def misure(p):
    """Larghezza e altezza in pixel (0, 0 se non si leggono): la pagina le usa per non saltare mentre carica."""
    try:
        from PIL import Image
        with Image.open(p) as i:
            return i.size
    except Exception:
        return 0, 0


def leggi_ids(p):
    out = []
    with open(p, encoding="utf-8") as f:
        for riga in f:
            if not riga.strip():
                continue
            m = re.fullmatch(r"\s*([0-9a-f]{8,64})\s+([\w-]{8,80})\s*", riga)
            if not m:
                raise SystemExit("ERRORE in %s: «%s» non è «inizio dell'impronta, spazio, id»" % (p, riga.strip()))
            out.append(m.groups())
    return out


def id_documento(qid, nome):
    return qid + "--" + re.sub(r"[^A-Za-z0-9_-]", "_", nome)


def prendi(export, qid, cartella, scaricate):
    """Riempie la cartella con le copie della dashboard. Restituisce [(nome, esito)]; esito che comincia con «MANCA» se non si può."""
    reg = registrate(export, qid)
    if reg is None:
        raise SystemExit("ERRORE: l'esportazione non contiene la collezione «immagini»: esportala con dati_dashboard.py.")
    impronte = {}
    for radice, _, nomi in os.walk(scaricate) if scaricate else []:
        for n in nomi:
            p = os.path.join(radice, n)
            impronte[impronta(p)] = p
    os.makedirs(cartella, exist_ok=True)
    out = []
    for n in citate(export, qid):
        dove, r = os.path.join(cartella, os.path.basename(n)), reg.get(n)
        if os.path.isfile(dove):
            out.append((n, "già nella cartella"))
        elif not r:
            out.append((n, "MANCA: non è nella dashboard, va chiesto all'utente"))
        elif r.get("parti"):
            pezzi = [os.path.join(export, "allegati", str(x) + ".json") for x in r["parti"]]
            if not all(os.path.isfile(p) for p in pezzi):
                out.append((n, "MANCA: esporta la collezione «allegati» del quiz (tutte le pagine)"))
                continue
            b = b"".join(base64.b64decode(dati(leggi(p))["contenuto"]) for p in pezzi)
            if r.get("sha256") and hashlib.sha256(b).hexdigest() != r["sha256"]:
                out.append((n, "MANCA: la copia nella dashboard è rovinata, va ricaricata"))
                continue
            with open(dove, "wb") as f:
                f.write(b)
            out.append((n, "preso dalla dashboard"))
        elif r.get("sha256") in impronte:
            shutil.copyfile(impronte[r["sha256"]], dove)
            out.append((n, "preso dalla dashboard"))
        else:
            out.append((n, "MANCA: scarica con read_asset l'asset %s e indica la cartella con --scaricate=" % r.get("asset")))
    return out


def documenti_allegato(qid, nome, percorso, adesso):
    """I documenti di un file da scaricare: [(percorso nel database, dati)], i pezzi e per ultimo l'indice."""
    with open(percorso, "rb") as f:
        b = f.read()
    if not b or len(b) > MAX_ALLEGATO:
        raise SystemExit("ERRORE: %s %s" % (nome, "supera i 2 MB: la dashboard non lo può contenere, il backup si genera con la "
                                                  "cartella" if b else "è vuoto"))
    sha, idd = hashlib.sha256(b).hexdigest(), id_documento(qid, nome)
    pezzi = [("%s--%s-%d" % (idd, sha[:12], k), b[i:i + PEZZO]) for k, i in enumerate(range(0, len(b), PEZZO))]
    out = [("allegati/" + pid, {"quiz": qid, "nome": nome, "n": k, "contenuto": base64.b64encode(p).decode("ascii")})
           for k, (pid, p) in enumerate(pezzi)]
    return out + [("immagini/" + idd, {"quiz": qid, "nome": nome, "parti": [pid for pid, _ in pezzi], "sha256": sha,
                                       "byte": len(b), "quando": adesso})]


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
    if len(a) != 3 or ("ids" in o and "scrivi" not in o):
        raise SystemExit(__doc__)
    export, qid, cartella = a
    if "--prendi" in sys.argv:
        esiti = prendi(export, qid, cartella, o.get("scaricate"))
        for n, esito in esiti:
            print("%s: %s" % (n, esito))
        mancano = [n for n, e in esiti if e.startswith("MANCA")]
        if mancano:
            raise SystemExit("ERRORE: non generare il backup, mancano: " + ", ".join(mancano))
        print("OK: %d file in %s" % (len(esiti), cartella) if esiti else "Il quiz «%s» non cita immagini né file." % qid)
        return
    if not os.path.isdir(cartella):
        raise SystemExit("ERRORE: la cartella %s non c'è" % cartella)
    C = confronta(export, qid, cartella)
    if not C:
        print("Il quiz «%s» non cita immagini né file da scaricare." % qid)
        return
    for n, stato, _, _ in C:
        print("%-16s %s" % (stato, n))
    nuove = [c for c in C if c[1] in ("da caricare", "diversa")]
    immagini = [c for c in nuove if not e_file(c[0])]
    if o.get("carica"):
        files = [{"name": n, "path": os.path.abspath(p)} for n, _, p, _ in immagini]
        gruppi = [files[i:i + 25] for i in range(0, len(files), 25)]
        with open(o["carica"], "w", encoding="utf-8") as f:
            json.dump(gruppi, f, ensure_ascii=False, indent=1)
        print("%d immagini da caricare in %d gruppi -> %s" % (len(files), len(gruppi), o["carica"]))
        if len(nuove) > len(immagini):
            print("%d file da scaricare: non si caricano così, li prepara --scrivi" % (len(nuove) - len(immagini)))
    if o.get("scrivi"):
        if immagini and not o.get("ids"):
            raise SystemExit("ERRORE: ci sono immagini da caricare: prima --carica, poi --ids= con gli id")
        ids = leggi_ids(o["ids"]) if o.get("ids") else []
        adesso = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        dove = os.path.abspath(o["scrivi"])
        voci, mancano = [], []
        for n, _, p, doc in nuove:
            if e_file(n):
                docs = documenti_allegato(qid, n, p, adesso)
            else:
                sha = impronta(p)
                trovati = [x for pre, x in ids if sha.startswith(pre)]
                if not trovati:
                    mancano.append(n)
                    continue
                w, h = misure(p)
                docs = [("immagini/" + (doc["_id"] if doc else id_documento(qid, n)),
                         {"quiz": qid, "nome": n, "asset": trovati[0], "sha256": sha, "byte": os.path.getsize(p),
                          "w": w, "h": h, "quando": adesso})]
            if doc and not doc.get("_version"):
                raise SystemExit("ERRORE: %s è già nella dashboard ma l'esportazione non ha la versione del "
                                 "documento: esporta di nuovo la collezione «immagini» con dati_dashboard.py" % n)
            for percorso, contenuto in docs:
                f = os.path.join(dove, *percorso.split("/")) + ".json"
                os.makedirs(os.path.dirname(f), exist_ok=True)
                with open(f, "w", encoding="utf-8") as fo:
                    json.dump(contenuto, fo, ensure_ascii=False)
                voci.append((percorso, f, doc["_version"] if doc and percorso.startswith("immagini/") else None, "set"))
            if doc and doc.get("parti"):
                vecchi = [x for x in doc["parti"] if "allegati/" + x not in [q for q, _ in docs]]
                if vecchi:
                    print("Dopo la scrittura elimina i pezzi vecchi: " + ", ".join("allegati/" + x for x in vecchi))
        if mancano:
            raise SystemExit("ERRORE: non ancora caricate con upload_asset, o non in %s: %s" % (o["ids"], ", ".join(mancano)))
        dati_dashboard.stampa_gruppi(voci)


if __name__ == "__main__":
    main()
