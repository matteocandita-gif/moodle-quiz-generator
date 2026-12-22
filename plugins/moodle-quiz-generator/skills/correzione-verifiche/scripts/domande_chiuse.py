"""Punteggio automatico delle domande chiuse (Cloze, risposta multipla, vero/falso, risposta breve, corrispondenza),
come lo calcola Moodle, dalla traccia della dashboard dei quiz e dal testo della risposta nell'export.

Si usa come modulo da esegui_risposte.py:
    valuta(riga, risposta) -> (frazione, esito)     frazione tra 0 e 1, oppure None se non si può calcolare

Non si indovina: se la risposta non si riconosce tra quelle della traccia (di solito perché la domanda è stata
cambiata nella dashboard dopo la verifica) la frazione è None e l'esito dice perché. In quel caso vale Moodle.
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "materiali-moodle", "scripts"))
TIPI = ("cloze", "multichoice", "truefalse", "shortanswer", "matching")
MENU = re.compile(r"\{([^{}]*;[^{}]*)\}")             # un menù nell'export: {opzione; opzione; …}


def e_chiusa(tipologia):
    """La tipologia (del plugin) è una domanda chiusa, che Moodle corregge da solo."""
    import da_dashboard as dd
    return dd.CATALOGO.get(tipologia, ("",))[0] in TIPI


def senza_ordine(testo):
    """La traccia dell'export con le opzioni di ogni menù in ordine alfabetico: due tracce mescolate diventano uguali."""
    return MENU.sub(lambda m: "{" + "; ".join(sorted(re.split(r"\s*;\s*", m.group(1).strip()))) + "}", str(testo or ""))


TAG = re.compile(r"</?[a-zA-Z][^>]*>")


def visibile(t):
    """Il testo di una risposta, per i confronti: spazi, maiuscole, apici inversi e grassetti non contano."""
    return re.sub(r"\s+", " ", re.sub(r"\*\*|`", "", str(t or ""))).strip().lower()


def pulito(t):
    """Un'opzione della traccia (HTML) come la vede lo studente: senza i tag della formattazione, con le entità lette."""
    return visibile(html.unescape(TAG.sub("", str(t or ""))))


def trova(risposta, opzioni):
    """L'indice dell'opzione scelta, oppure None. L'Excel toglie i tag anche dalle opzioni («<ul> è una lista» arriva
    come «è una lista»): si accetta il testo senza tag solo se una sola opzione può corrispondere."""
    r = visibile(risposta)
    if r in opzioni:
        return opzioni.index(r)
    senza = [visibile(TAG.sub("", o)) for o in opzioni]
    r = visibile(TAG.sub("", r))
    return senza.index(r) if r and senza.count(r) == 1 else None


def senza_barre(t):
    return re.sub(r"\\([}#~/\"\\{])", r"\1", t)


def opzioni_campo(contenuto, ml):
    """Le opzioni di un campo Cloze: [(frazione, testo)], nell'ordine in cui sono scritte."""
    out = []
    for op in ml._dividi_opzioni(contenuto):
        m = re.match(r"%(-?\d+(?:\.\d+)?)%", op)
        frazione = 1.0 if op.startswith("=") else float(m.group(1)) / 100 if m else 0.0
        out.append((frazione, senza_barre(ml._analizza_opzione(op)[1])))
    return out


def combacia_breve(modello, risposta, maiuscole=False):
    """Il confronto delle risposte brevi di Moodle: * vale qualunque testo, le maiuscole di norma non contano."""
    pezzi = [re.escape(p.replace("\\*", "*")) for p in re.split(r"(?<!\\)\*", re.sub(r"\s+", " ", modello.strip()))]
    return re.fullmatch(".*".join(pezzi), re.sub(r"\s+", " ", risposta.strip()), 0 if maiuscole else re.I) is not None


def numero(t):
    try:
        return float(str(t).strip().replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def valuta_campo(tipo, contenuto, risposta, ml):
    """Frazione di un campo, oppure None se la risposta non è tra quelle previste da un menù."""
    if not risposta.strip():
        return 0.0
    opz = opzioni_campo(contenuto, ml)
    if tipo in ml.MC_FISSI | ml.MC_MESCOLATI:
        i = trova(risposta, [visibile(html.unescape(t)) for _, t in opz])
        return None if i is None else opz[i][0]
    if tipo in ("NUMERICAL", "NM"):
        v = numero(risposta)
        for f, t in opz:
            giusto, _, toll = t.partition(":")
            if t.strip() == "*" or (v is not None and numero(giusto) is not None and abs(v - numero(giusto)) <= (numero(toll) or 0) + 1e-9):
                return f
        return 0.0
    if tipo.startswith(("MULTIRESPONSE", "MR")):
        scelte = riconosci(risposta, [html.escape(html.unescape(t)) for _, t in opz])
        return None if scelte is None else min(1.0, max(0.0, sum(opz[i][0] for i in scelte)))
    return next((f for f, t in opz if combacia_breve(t, risposta, tipo.endswith("_C") or tipo in ("SAC", "MWC"))), 0.0)


def parti(risposta):
    """«parte 1: …; parte 2: …» → {1: "…", 2: "…"} («part 1: …» se lo studente usa Moodle in inglese). I numeri vanno
    in ordine: «; parte 3:» dentro una risposta non inganna."""
    out, inizio, n = {}, None, 1
    testo = str(risposta or "")
    pos = [m for m in re.finditer(r"(?:^|;)\s*parte?\s+(\d+)\s*:", testo)]
    segni = []
    for m in pos:
        if int(m.group(1)) == n:
            segni.append(m)
            n += 1
    for i, m in enumerate(segni):
        fine = segni[i + 1].start() if i + 1 < len(segni) else len(testo)
        out[i + 1] = testo[m.end():fine].strip()
    return out


def riconosci(risposta, opzioni):
    """Le opzioni scelte in «opzione; opzione»: indici, oppure None se un pezzo non è un'opzione."""
    pezzi = [p for p in re.split(r"\s*;\s*", str(risposta).strip()) if p]
    puliti, scelte, i = [re.sub(r"\s*;\s*", "; ", pulito(o)) for o in opzioni], [], 0
    while i < len(pezzi):                            # un'opzione può contenere un punto e virgola: si prova il pezzo più lungo
        for j in range(len(pezzi), i, -1):
            k = trova("; ".join(pezzi[i:j]), puliti)
            if k is not None:
                scelte.append(k)
                i = j
                break
        else:
            return None
    return scelte


CAMBIATA = "da guardare in Moodle: risposta non riconosciuta (domanda cambiata dopo la verifica, o tag tolti dall'Excel)"


def etichetta(testo):
    m = re.search(r"(?:^|\s)([A-Z])$", re.sub(r"[*`]", "", testo).strip())
    return m.group(1) if m else testo


def valuta_cloze(traccia, risposta, ml):
    campi, date = ml.campi_cloze(traccia), parti(risposta)
    if not date:
        return None, CAMBIATA
    if len(date) != len(campi):
        return None, "da guardare in Moodle: %d campi nella risposta, %d nella traccia della dashboard" % (len(date), len(campi))
    if not any(date.values()):
        return 0.0, "vuota"
    pesi, frazioni = [float(c.group(1) or 1) for c in campi], []
    for n, c in enumerate(campi, 1):
        f = valuta_campo(c.group(2), c.group(3), date[n], ml)
        if f is None:
            return None, CAMBIATA + ", campo %d" % n
        frazioni.append(f)
    totale = sum(p * f for p, f in zip(pesi, frazioni)) / sum(pesi)
    sbagliati = [str(n) for n, f in enumerate(frazioni, 1) if f <= 0 and date[n]]
    parziali = [str(n) for n, f in enumerate(frazioni, 1) if 0 < f < 1]
    vuoti = [str(n) for n in date if not date[n]]
    note = [t % ", ".join(x) for t, x in (("sbagliati: %s", sbagliati), ("in parte: %s", parziali), ("vuoti: %s", vuoti)) if x]
    giusti = "%d/%d" % (sum(f >= 1 for f in frazioni), len(campi))
    return totale, ("OK, %s campi" % giusti) if not note else "%s campi (%s)" % (giusti, "; ".join(note))


def risposte_specifica(spec):
    """Dal testo di da_dashboard.domanda(): [(percentuale, testo)] e le opzioni della domanda."""
    righe, risposte, opzioni = spec.split("\n"), [], {}
    for i, r in enumerate(righe):
        m = re.match(r"=== answer (-?[\d.]+)$", r)
        if m:
            risposte.append((float(m.group(1)), righe[i + 1]))
    m = re.search(r"^=== options\n(.*?)(?=^=== )", spec, re.S | re.M)
    for r in (m.group(1) if m else "").splitlines():
        k, _, v = r.partition(":")
        opzioni[k.strip()] = v.strip()
    return risposte, opzioni


def dd_risposte(dd, quiz, riga):
    if "_risposte" not in riga:                      # una volta per domanda, non per studente
        riga["_risposte"] = risposte_specifica(dd.domanda(quiz or {}, riga))
    return riga["_risposte"]


def valuta_scelte(risposte, multi, risposta):
    testi = [t for _, t in risposte]
    scelte = riconosci(risposta, testi)
    if scelte is None:                               # «La riga A» diventata «La regola A» dopo la verifica: vale la lettera
        lettere = [etichetta(t) for t in testi]
        date = [etichetta(p) for p in re.split(r"\s*;\s*", str(risposta).strip()) if p]
        if all(len(x) == 1 for x in lettere) and len(set(lettere)) == len(lettere) and date and all(x in lettere for x in date):
            scelte = [lettere.index(x) for x in date]
        else:
            return None, CAMBIATA
    nome = [etichetta(t) if len(etichetta(t)) == 1 else (pulito(t)[:40]) for t in testi]
    frazione = min(1.0, max(0.0, sum(risposte[i][0] for i in scelte) / 100))
    if frazione > 0.9999:
        return 1.0, "OK, risposta giusta"
    giuste = [i for i, (f, _) in enumerate(risposte) if f > 0]
    if not multi:
        return frazione, "sbagliata (%s invece di %s)" % (nome[scelte[0]], nome[giuste[0]])
    gruppi = (("giuste", [i for i in scelte if i in giuste]), ("in più", [i for i in scelte if i not in giuste]),
              ("mancano", [i for i in giuste if i not in scelte]))
    return frazione, "; ".join("%s: %s" % (t, ", ".join(nome[i] for i in sorted(x))) for t, x in gruppi if x)


def valuta(riga, risposta, quiz=None):
    """(frazione, esito) di una domanda chiusa; None se la tipologia non è chiusa. riga: con la tipologia già ricondotta
    alla base (da_dashboard.risolvi_tipologie)."""
    import da_dashboard as dd
    import moodle_lib as ml
    if not e_chiusa(riga.get("tipologia")):
        return None
    tipo = dd.CATALOGO[riga["tipologia"]][0]
    if not str(risposta or "").strip() or str(risposta).strip() == "-":
        if tipo == "multichoice" and any(not visibile(TAG.sub("", pulito(t))) for _, t in dd_risposte(dd, quiz, riga)[0]):
            return None, CAMBIATA                    # un'opzione è solo un tag: nell'Excel arriva vuota
        return 0.0, "vuota"
    traccia = riga.get("traccia") or ""
    if tipo == "cloze":
        return valuta_cloze(traccia, risposta, ml)
    if tipo == "matching":
        coppie = [(visibile(a), visibile(b)) for a, b in dd.coppie_traccia(traccia)[0] if a]
        date = dict(tuple(visibile(x) for x in re.split(r"\s*(?:->|→)\s*", p, maxsplit=1)) for p in re.split(r";\s*", str(risposta))
                    if re.search(r"->|→", p))
        if not date or any(a not in [x for x, _ in coppie] for a in date):
            return None, CAMBIATA
        giuste = sum(date.get(a) == b for a, b in coppie)
        return giuste / len(coppie), "%s%d/%d coppie" % ("OK, " if giuste == len(coppie) else "", giuste, len(coppie))
    risposte, opzioni = dd_risposte(dd, quiz, riga)
    if tipo == "truefalse":
        giusta = pulito(risposta).startswith(("vero", "true")) == (opzioni.get("correct") == "true")
        return (1.0, "OK, risposta giusta") if giusta else (0.0, "sbagliata")
    if tipo == "shortanswer":
        f = next((f / 100 for f, t in risposte if combacia_breve(t, str(risposta))), 0.0)
        return f, "OK, risposta giusta" if f >= 1 else "in parte giusta" if f > 0 else "sbagliata"
    return valuta_scelte(risposte, opzioni.get("single") == "false", risposta)
