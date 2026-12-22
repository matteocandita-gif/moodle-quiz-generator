#!/usr/bin/env python3
"""Prepara i documenti di una verifica per la dashboard «Correzione verifiche» dalle proposte di correzione.

Uso:
    python3 prepara_revisione.py LAVORO --id=v5r-5q --titolo="V5R · 5Q SIA" --sottotitolo="Verifica di ripasso SQL e PHP"
                                 [--quiz=ID_DASHBOARD_QUIZ] [--disclaimer="…"] [--solo=D11]
    python3 prepara_revisione.py LAVORO --id=prova-5q --unisci=VERIFICA   (verifica creata con «Nuova correzione»)

LAVORO   la cartella di leggi_export.py, con dati.json, esiti.json (se c'è) e voti/DNN.json:
         una proposta per domanda, scritta da Claude, nella forma
         {"criteri": "…", "voti": {"AL-IU": [5, "commento"], …}}
         (chiave dello studente come in dati.json; vale anche la sigla con lo spazio).
         Una domanda senza file voti resta «in attesa» (punteggio vuoto).

--id      identificativo della verifica nella dashboard (lettere, cifre, trattini): quiz e classe,
          per esempio v5r-5q, perché la stessa verifica può essere corretta in più classi.

Scrive in LAVORO/revisione/:
- verifica.json           il documento della verifica (collezione «verifiche»): titolo, sottotitolo,
                          numero di studenti, data, quiz della dashboard, frase sull'IA
- domande/DNN.json        un documento per domanda (collezione «verifiche/ID/domande»)
- valutazioni/DNN.json    le righe degli studenti di quella domanda («verifiche/ID/valutazioni»)
e stampa i gruppi di voci da passare a db_write_files (strumenti-dashboard.md, «Scrivere da file»).

--griglia=FILE  la griglia per competenze della verifica, salvata nella dashboard «Bozze dei quiz»: FILE è il
         documento del quiz (db_get di quiz/<id>, con il campo «griglia») o la griglia stessa ({"righe": […]}).
         Va nel campo «griglia» del documento della verifica, con origine «bozze»: la vista «Feedback» la usa per la
         griglia compilata di ogni studente. Con --unisci il documento della verifica non si riscrive: lo script
         scrive revisione/griglia.json, da applicare con un update di verifiche/ID.
         Senza griglia la pagina propone le competenze dalle tipologie delle domande. --solo=D11,D12 rigenera solo quelle domande (e non il
documento della verifica).

--unisci=VERIFICA  la verifica c'è già nella dashboard (creata con «Nuova correzione», forse con gli
         studenti PDP): VERIFICA è la sua esportazione (list su file, con dati_dashboard.py, di domande e
         valutazioni). Il documento della verifica non si tocca. Ogni riga resta com'è (risposta, sigla,
         ordine, variante, pdp, esclusa, importata, inserito) e prende solo punti, commento, esito e auto
         della proposta; le righe escluse non cambiano. Per ogni domanda si aggiornano max, tipo, criteri,
         breve e titolo. Ogni voce porta la versione letta (versioni.json dell'esportazione).
"""
import datetime
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dati_dashboard import stampa_gruppi  # noqa: E402

DISCLAIMER = ("Il seguente feedback è stato scritto con l'aiuto di una IA generativa. "
              "La valutazione è stata svolta dal docente.")


def leggi_verifica(cartella):
    """L'esportazione di una verifica della dashboard → {"domande": {DNN: doc}, "valutazioni": {DNN: doc}}."""
    out = {}
    for nome in ("domande", "valutazioni"):
        out[nome] = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8"))
                     for f in glob.glob(os.path.join(cartella, "**", nome, "*.json"), recursive=True)}
    if not out["domande"] or not out["valutazioni"]:
        sys.exit(f"In {cartella} non trovo domande/ e valutazioni/ della verifica.")
    return out


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    opz = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    esistenti = leggi_verifica(opz["unisci"]) if opz.get("unisci") else None
    esistente = esistenti is not None
    if len(arg) != 1 or "id" not in opz or ("titolo" not in opz and not esistente):
        sys.exit(__doc__)
    vid = opz["id"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,60}", vid):
        sys.exit("--id: solo lettere, cifre, trattini e trattini bassi")
    lavoro = arg[0]
    dati = json.load(open(os.path.join(lavoro, "dati.json"), encoding="utf-8"))
    p_esiti = os.path.join(lavoro, "esiti.json")
    esiti = json.load(open(p_esiti, encoding="utf-8")) if os.path.exists(p_esiti) else {}
    solo = set(opz["solo"].split(",")) if opz.get("solo") else None
    griglia = None
    if opz.get("griglia"):
        g = json.load(open(opz["griglia"], encoding="utf-8"))
        g = g.get("griglia", g) if isinstance(g, dict) else None
        if not g or not isinstance(g.get("righe"), list) or not g["righe"]:
            sys.exit(f"{opz['griglia']}: non trovo la griglia (campo «griglia» con «righe»). Il quiz non ha una griglia personalizzata: "
                     "senza --griglia la pagina la propone dalle tipologie.")
        griglia = {"righe": [{"area": r.get("area", ""), "tipo": r.get("tipo", "personale"), "descrittori": r.get("descrittori"),
                              "pos": list(r.get("pos") or [])} for r in g["righe"]],
                   "origine": "bozze", "aggiornata": datetime.date.today().isoformat()}
    out = os.path.join(lavoro, "revisione")
    for d in ("domande", "valutazioni"):
        os.makedirs(os.path.join(out, d), exist_ok=True)

    voci, mancanti = [], []
    for k, dom in sorted(dati["domande"].items(), key=lambda x: int(x[0])):
        did = f"D{int(k):02d}"
        if solo and did not in solo:
            continue
        p_voti = os.path.join(lavoro, "voti", did + ".json")
        prop = json.load(open(p_voti, encoding="utf-8")) if os.path.exists(p_voti) else {}
        voti = {kk.replace(" ", "-"): v for kk, v in prop.get("voti", {}).items()}
        auto = esiti.get(k)
        massimo = dom.get("punti") if dom.get("note") else (dom.get("punti") or prop.get("max"))
        if massimo is None:
            sys.exit(f"{did}: punti sconosciuti (riga della dashboard non abbinata): mettili in voti/{did}.json come «max».")
        pos = dom.get("pos") or f"D{k}"
        if len(dom.get("righe") or []) > 1:           # con le varianti la posizione è una sola: T1, non T1a
            pos = re.sub(r"[a-z]$", "", pos)
        doc_dom = {"n": int(k), "breve": pos, "titolo": dom.get("titolo") or f"Domanda {k}",
                   "max": massimo, "tipo": "auto" if auto else "manuale",
                   "criteri": prop.get("criteri", "") or ("IN ATTESA: proposte non ancora scritte." if not voti else "")}
        if dom.get("tipologia"):
            doc_dom["tipologia"] = dom["tipologia"]
        if dom.get("note"):                           # domanda delle note: niente proposte, solo le annotazioni degli studenti
            doc_dom.update({"breve": "Note", "titolo": "Domanda per note e correzioni", "max": 0, "tipo": "note", "note": True, "criteri": "",
                            "risposte": {s["chiave"]: s["risposte"][k] for s in dati["studenti"] if (s["risposte"].get(k) or "").strip() not in ("", "-")}})
        if esistenti:
            doc_dom = {**esistenti["domande"].get(did, {}), **doc_dom}
        json.dump(doc_dom, open(os.path.join(out, "domande", did + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        if dom.get("note"):                           # niente righe da correggere: il feedback sta in resoconti/feedback
            voci.append((f"verifiche/{vid}/domande", did, os.path.join(out, "domande", did + ".json")))
            continue
        righe = {}
        gia = (esistenti["valutazioni"].get(did) or {}).get("righe", {}) if esistenti else {}
        for i, s in enumerate(dati["studenti"]):
            p, c = voti.get(s["chiave"], [None, ""])
            if gia.get(s["chiave"], {}).get("esclusa"):
                if s["chiave"] in voti:
                    sys.exit(f"{did} {s['sigla']}: la domanda è esclusa dal PDP, non va corretta.")
                righe[s["chiave"]] = gia[s["chiave"]]
                continue
            if voti and s["chiave"] not in voti and not dom.get("note"):
                mancanti.append(f"{did} {s['sigla']}")
            if p is not None and not (0 <= float(p) <= float(massimo)):
                sys.exit(f"{did} {s['sigla']}: {p} fuori da 0–{massimo}")
            ea = (auto or {}).get("studenti", {}).get(s["chiave"], {})
            nuovi = {"esito": ea.get("esito", "" if voti else "in attesa"), "auto": ea.get("auto"),
                     "punti": p, "commento": c or ""}
            if s["chiave"] in gia:
                righe[s["chiave"]] = {**gia[s["chiave"]], **nuovi}
            else:
                righe[s["chiave"]] = {"s": s["sigla"], "ord": i, "risposta": s["risposte"][k], **nuovi, "inserito": False}
        json.dump({"righe": righe}, open(os.path.join(out, "valutazioni", did + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False)
        voci += [(f"verifiche/{vid}/domande", did, os.path.join(out, "domande", did + ".json")),
                 (f"verifiche/{vid}/valutazioni", did, os.path.join(out, "valutazioni", did + ".json"))]

    if not solo and not esistente:
        json.dump({"titolo": opz["titolo"], "sottotitolo": opz.get("sottotitolo", ""), "quiz": opz.get("quiz", ""),
                   "studenti": len(dati["studenti"]), "disclaimer": opz.get("disclaimer", DISCLAIMER),
                   "creato": datetime.date.today().isoformat(), "archiviata": False,
                   "avanzamento": {"righe": 0, "fatte": 0, "ins": 0, "insF": 0}, **({"griglia": griglia} if griglia else {})},
                  open(os.path.join(out, "verifica.json"), "w", encoding="utf-8"), ensure_ascii=False)
        voci.insert(0, ("verifiche", vid, os.path.join(out, "verifica.json")))
    if griglia and (solo or esistente):
        json.dump({"griglia": griglia}, open(os.path.join(out, "griglia.json"), "w", encoding="utf-8"), ensure_ascii=False)
        print(f"Griglia in {os.path.join(out, 'griglia.json')}: applicala con un update di verifiche/{vid} (con ifVersion).")
    if mancanti:
        print("ATTENZIONE, studenti senza proposta:", ", ".join(mancanti))
    versioni = {}
    if esistente:
        p_versioni = os.path.join(opz["unisci"], "versioni.json")
        if os.path.exists(p_versioni):
            versioni = json.load(open(p_versioni, encoding="utf-8"))
        else:
            print("ATTENZIONE: nell'esportazione manca versioni.json: aggiungi tu a ogni voce la versione letta (ifVersion).")
    stampa_gruppi([(f"{c}/{d}", f, versioni.get(f"{c}/{d}"), "set") for c, d, f in voci])
    print(f"\n{len(voci)} documenti in {out}")


if __name__ == "__main__":
    main()
