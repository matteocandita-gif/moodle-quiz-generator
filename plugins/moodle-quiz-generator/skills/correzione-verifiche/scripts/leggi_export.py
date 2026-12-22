#!/usr/bin/env python3
"""Legge l'export «Risposte» di un quiz Moodle (xlsx, csv o ods) e lo abbina alle righe della dashboard.

Uso:
    python3 leggi_export.py EXPORT.xlsx USCITA [--dashboard=CARTELLA --quiz=ID] [--mappa=3=r08,4=r11]
    python3 leggi_export.py VERIFICA/   USCITA [--dashboard=CARTELLA --quiz=ID] [--mappa=…]

EXPORT    il file scaricato da Moodle (Risultati → Risposte), già anonimizzato dall'utente:
          nelle colonne Cognome e Nome ci sono solo le iniziali.
VERIFICA/ in alternativa, una verifica creata con «Nuova correzione» nella dashboard delle correzioni:
          la cartella dell'esportazione (list su file, con dati_dashboard.py, di verifiche/ID/domande e
          verifiche/ID/valutazioni). Sigle e risposte le ha già preparate la pagina, senza nomi.
USCITA    cartella dove scrivere dati.json e un file di lettura per domanda (D01.txt, D02.txt…).
--dashboard, --quiz
          esportazione del database della dashboard (su file, con dati_dashboard.py: CARTELLA/quiz/ID.json
          e CARTELLA/quiz/ID/domande/*.json). Ogni «Domanda N» dell'export viene abbinata alla riga
          con la traccia più simile; l'abbinamento si stampa e va controllato.
--mappa   abbinamento forzato: N=idRiga vale per tutte le varianti della domanda N, N:V=idRiga solo per
          la variante V (il numero che lo script stampa accanto alla traccia).

Con le domande casuali (varianti per tag) ogni traccia diversa dell'export viene abbinata alla sua riga:
in dati.json ogni studente ha «righe» (domanda → riga della sua variante) e ogni domanda l'elenco «righe».
Le tracce di una domanda si cercano tra le righe di una sola posizione (lo stesso tag), una riga per traccia.
Se una traccia resta senza riga sicura lo script si ferma: si risolve con --mappa, dopo averla letta.

Lo script non stampa mai nomi: identifica gli studenti con la sigla «COGNOME NOME» delle colonne
dell'export. Se quelle colonne sembrano contenere nomi completi si ferma e chiede di anonimizzare.
"""
import difflib
import glob
import json
import os
import re
import sys


def leggi_tabella(percorso):
    import pandas as pd
    if percorso.lower().endswith(".csv"):
        return pd.read_csv(percorso, keep_default_na=False)
    return pd.read_excel(percorso, keep_default_na=False)   # «NA» è una sigla, non un dato mancante


def pulisci(testo):
    """Testo per il confronto: la dashboard e l'export scrivono diversamente elenchi, tabelle e blocchi."""
    testo = re.sub(r"(?m)^\s*```.*$", " ", str(testo or ""))
    testo = re.sub(r"(?m)^\s*(\d+\.|[-*•])\s+", " ", testo)
    testo = re.sub(r"(?m)^[\s|:-]+$", " ", testo)
    testo = re.sub(r"[*_`#>|]", " ", testo)
    return re.sub(r"\s+", " ", testo).strip().lower()


def simile(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


SICURA = 0.5                                         # sotto questa somiglianza una traccia non ha una riga sicura


def abbina_varianti(varianti, righe, forzate_varianti):
    """Le tracce di una domanda → {traccia: (somiglianza, riga)}, tra le righe di una sola posizione, una riga per traccia."""
    testi = {t: pulisci(t) for t in varianti}
    puliti = {rid: pulisci(r.get("traccia", "")) for rid, r in righe.items()}
    sim = {t: {rid: simile(testi[t], p) for rid, p in puliti.items()} for t in varianti}
    gruppi = {}
    for rid, r in righe.items():
        gruppi.setdefault(r.get("tag") or re.sub(r"[a-z]$", "", r.get("pos") or rid), []).append(rid)
    # la posizione giusta è quella in cui le tracce si riconoscono meglio, ciascuna con la sua riga migliore
    gruppo = max(gruppi.values(), key=lambda g: sum(max(sim[t][rid] for rid in g) for t in varianti))
    coppie = sorted(((sim[t][rid], varianti.index(t), rid) for t in varianti for rid in gruppo), reverse=True)
    esito, libere = {}, set(gruppo)
    for s, i, rid in coppie:
        if varianti[i] not in esito and rid in libere:
            esito[varianti[i]] = (s, rid)
            libere.discard(rid)
    for t in varianti:                                # più tracce che righe: la copia PDP riscrive le tracce
        if t not in esito:
            esito[t] = max((sim[t][rid], rid) for rid in gruppo)
    for i, t in enumerate(varianti):
        if i in forzate_varianti:
            esito[t] = (None, forzate_varianti[i])
    return esito


def da_dashboard(cartella):
    """Studenti e testi delle domande da una verifica creata nella dashboard delle correzioni."""
    dom = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8"))
           for f in glob.glob(os.path.join(cartella, "**", "domande", "*.json"), recursive=True)}
    val = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8"))
           for f in glob.glob(os.path.join(cartella, "**", "valutazioni", "*.json"), recursive=True)}
    if not dom or not val:
        sys.exit("Nella cartella non trovo domande/ e valutazioni/ di una verifica della dashboard.")
    studenti = {}
    for did, d in val.items():
        n = str(dom[did]["n"])
        for k, r in d.get("righe", {}).items():
            s = studenti.setdefault(k, {"sigla": r["s"], "chiave": k, "ord": r["ord"], "stato": "", "tempo": "",
                                        "risposte": {}, "testi": {}})
            s["risposte"][n] = r.get("risposta", "")
            testi = dom[did].get("testi") or [""]
            s["testi"][n] = testi[r.get("variante", 0)] if r.get("variante", 0) < len(testi) else testi[0]
    studenti = sorted(studenti.values(), key=lambda s: s["ord"])
    for s in studenti:
        s.pop("ord")
    num = sorted(int(d["n"]) for d in dom.values())
    return studenti, num


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    opz = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(arg) != 2:
        sys.exit(__doc__)
    export, uscita = arg
    os.makedirs(uscita, exist_ok=True)
    import pandas as pd
    if os.path.isdir(export):
        studenti, num = da_dashboard(export)
        df = None
    else:
        df = leggi_tabella(export)
    if df is not None:
        studenti, num = da_export(df)
    abbina_e_scrivi(export, uscita, opz, studenti, num)


def da_export(df):
    import pandas as pd
    if "Cognome" not in df.columns:
        sys.exit("Nell'export manca la colonna Cognome: è l'export «Risposte» di Moodle?")
    sensibili = [c for c in df.columns if re.search(r"e-?mail|username|nome utente|identificativo|id number", str(c), re.I)]
    if sensibili:
        sys.exit(f"L'export ha colonne con dati personali ({', '.join(map(str, sensibili))}): chiedi all'utente di "
                 "eliminarle (sezione «Preparare l'export» della skill) prima di procedere.")
    nomi = [str(x) for x in list(df["Cognome"]) + list(df.get("Nome", [])) if str(x).strip()]
    lunghi = [n for n in nomi if len(n.strip()) > 3]
    if lunghi:
        sys.exit(f"{len(lunghi)} celle di Cognome/Nome hanno più di 3 caratteri: l'export non sembra "
                 "anonimizzato. Chiedi all'utente di lasciare solo le iniziali prima di procedere.")
    num = sorted(int(m.group(1)) for c in df.columns if (m := re.fullmatch(r"Domanda (\d+)", str(c))))
    studenti = []
    for _, r in df.iterrows():
        sigla = f"{'' if pd.isna(r['Cognome']) else r['Cognome']} {'' if pd.isna(r.get('Nome')) else r.get('Nome')}".strip()
        studenti.append({
            "sigla": sigla,
            "chiave": re.sub(r"[^A-Za-z0-9]+", "-", sigla).strip("-") or f"S{len(studenti)+1}",
            "stato": str(r.get("Stato", "")),
            "tempo": str(r.get("Tempo impiegato", "")),
            "risposte": {str(k): ("" if pd.isna(r.get(f"Risposta data {k}")) else str(r.get(f"Risposta data {k}")))
                         for k in num},
            "testi": {str(k): ("" if pd.isna(r.get(f"Domanda {k}")) else str(r.get(f"Domanda {k}"))) for k in num},
        })
    chiavi = [s["chiave"] for s in studenti]
    if len(set(chiavi)) != len(chiavi):
        sys.exit("Due studenti hanno la stessa sigla: chiedi all'utente di distinguerli nell'export (es. «MA AN2»).")
    return studenti, num


def abbina_e_scrivi(export, uscita, opz, studenti, num):

    righe = {}
    if opz.get("dashboard") and opz.get("quiz"):
        for f in glob.glob(os.path.join(opz["dashboard"], "quiz", opz["quiz"], "domande", "*.json")):
            r = json.load(open(f, encoding="utf-8"))
            if r.get("tipologia") not in ("istruzioni", "descrizione") and r.get("punti", 0):
                righe[os.path.basename(f)[:-5]] = r
    forzate = dict(x.split("=") for x in opz.get("mappa", "").split(",") if "=" in x)
    dubbi = []
    domande = {}
    for k in num:
        testi = [s["testi"][str(k)] for s in studenti if s["testi"][str(k)]]
        varianti = sorted(set(testi), key=testi.index)
        # la domanda delle note (materiali-moodle, «Domanda delle note»): non si corregge, nel suo commento va il
        # feedback complessivo con la griglia (vista «Feedback» della dashboard)
        if varianti and all("non fa parte della verifica" in t for t in varianti):
            for s in studenti:
                s.setdefault("righe", {})[str(k)] = None
            domande[str(k)] = {"n": k, "riga": None, "righe": [], "pos": "Note", "titolo": "Domanda per note e correzioni",
                               "punti": 0, "tipologia": "note", "note": True, "varianti": 1, "somiglianza": None}
            print(f"D{k:02d} → domanda delle note (0 punti, non si corregge: ci va il feedback complessivo)")
            continue
        per_testo = {}                                   # con le domande casuali ogni variante ha la sua riga
        if forzate.get(str(k)):
            per_testo = {t: (None, forzate[str(k)]) for t in varianti}
        elif righe and varianti:
            f_var = {int(c.split(":")[1]): v for c, v in forzate.items() if c.startswith(f"{k}:")}
            per_testo = abbina_varianti(varianti, righe, f_var)
            for i, t in enumerate(varianti):
                sim, rid = per_testo[t]
                if sim is not None and sim < SICURA:
                    dubbi.append(f"D{k:02d} variante {i} ({sim:.2f}, proposta {rid}): {pulisci(t)[:80]}…")
        for s in studenti:
            s.setdefault("righe", {})[str(k)] = per_testo.get(s["testi"][str(k)], (None, None))[1]
        usate = []
        for t in varianti:
            sim, rid = per_testo.get(t, (None, None))
            if rid and rid not in [u[1] for u in usate]:
                usate.append((sim, rid))
        riga = usate[0][1] if usate else None
        info = righe.get(riga, {})
        punti = {righe[r].get("punti") for _, r in usate if r in righe}
        domande[str(k)] = {"n": k, "riga": riga, "righe": [r for _, r in usate], "pos": info.get("pos", ""),
                           "titolo": info.get("titolo", ""), "punti": info.get("punti"),
                           "tipologia": info.get("tipologia", ""), "varianti": len(varianti),
                           "somiglianza": round(min(x for x, _ in usate), 2) if usate and usate[0][0] is not None else None}
        if len(punti) > 1:
            print(f"ATTENZIONE D{k:02d}: le varianti abbinate hanno punti diversi {sorted(punti)}: controlla l'abbinamento")
        basse = [f"{righe[r].get('pos', r)} {x:.2f}" for x, r in usate if x is not None and x < 0.6]
        print(f"D{k:02d} → " + ", ".join(f"{r} {righe.get(r, {}).get('pos', '')}" for _, r in usate) +
              f" · {info.get('titolo', '')} ({info.get('punti', '?')} punti, {info.get('tipologia', '?')}; "
              f"varianti: {len(varianti)}){'  ← somiglianza bassa: ' + ', '.join(basse) if basse else ''}")
        if len(usate) < len(varianti):
            print(f"   ATTENZIONE: {len(varianti)} varianti nell'export ma {len(usate)} righe diverse nella dashboard: "
                  "è normale solo se la copia PDP ha le tracce riscritte")
    if dubbi:
        sys.exit("Tracce senza una riga sicura: leggile e abbinale con --mappa=N:V=idRiga.\n" + "\n".join(dubbi))
    for s in studenti:
        s.pop("testi")
    json.dump({"export": os.path.basename(export), "domande": domande, "studenti": studenti},
              open(os.path.join(uscita, "dati.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k in num:
        with open(os.path.join(uscita, f"D{k:02d}.txt"), "w", encoding="utf-8") as f:
            for s in studenti:
                rv = s["righe"].get(str(k))
                pv = righe.get(rv, {}).get("pos", "")
                f.write(f"\n##### {s['sigla']}{'   [' + pv + ']' if len(domande[str(k)]['righe']) > 1 else ''}\n{s['risposte'][str(k)]}\n")
    print(f"\n{len(studenti)} studenti, {len(num)} domande: dati.json e D01.txt… in {uscita}")


if __name__ == "__main__":
    main()
