#!/usr/bin/env python3
"""Prepara i documenti di una verifica per la dashboard «Correzione verifiche» dalle proposte di correzione.

Uso:
    python3 prepara_revisione.py LAVORO --id=v5r-5q --titolo="V5R · 5Q SIA" --sottotitolo="Verifica di ripasso SQL e PHP"
                                 [--quiz=ID_DASHBOARD_QUIZ] [--regole=EXPORT] [--solo=D11]
    python3 prepara_revisione.py LAVORO --id=prova-5q --unisci=VERIFICA   (verifica creata con «Nuova correzione»)

LAVORO   la cartella di leggi_export.py, con dati.json, esiti.json (se c'è) e voti/DNN.json:
         una proposta per domanda, scritta da Claude, nella forma
         {"criteri": "…", "voti": {"AL-IU": [5, "commento"], …}}
         (chiave dello studente come in dati.json; vale anche la sigla con lo spazio).
         Per il codice si possono dare le parti al posto del punteggio, e il conto lo fa lo script:
         "AL-IU": {"base": 18, "formattazione": 2, "commento": "…"}
         base = punteggio senza guardare la formattazione, formattazione = punti da togliere (regola dell'80%).
         In un recupero ("recupero": true accanto a "criteri") base = sola logica e "sintassi" = la somma dei punti
         degli errori di sintassi. Per uno studente PDP «sintassi» si può scrivere in ogni verifica, e pesa la metà:
         la metà la calcola lo script, dalle righe con pdp della verifica (--unisci). Le regole sono in references/criteri.md;
         soglie e pesi diversi vengono dalle preferenze del docente e dal metro della verifica (--regole).
         Una domanda senza file voti resta «in attesa» (punteggio vuoto), tranne le domande chiuse di cui
         esegui_risposte.py ha calcolato il punteggio: lì la proposta è il punteggio automatico, senza commento.

--id      identificativo della verifica nella dashboard (lettere, cifre, trattini): quiz e classe,
          per esempio v5r-5q, perché la stessa verifica può essere corretta in più classi.

Scrive in LAVORO/revisione/:
- verifica.json           il documento della verifica (collezione «verifiche»): titolo, sottotitolo,
                          numero di studenti, data, quiz della dashboard, frase sull'IA
- domande/DNN.json        un documento per domanda (collezione «verifiche/ID/domande»)
- valutazioni/DNN.json    le righe degli studenti di quella domanda («verifiche/ID/valutazioni»)
e stampa i gruppi di voci da passare a db_write_files (strumenti-dashboard.md, «Scrivere da file»).

--regole=EXPORT  la cartella esportata con impostazioni/preferenze (le preferenze del docente per la correzione) e, se la
         verifica c'è già nella dashboard, verifiche/ID (il suo metro). Con --unisci non serve: si cercano nella stessa cartella.
         Per una verifica nuova il metro si scrive in LAVORO/metro.json ({"recupero": false, "voci": […]}) e finisce nel
         documento della verifica. Formato in references/preferenze-correzione.md.

--griglia=FILE  la griglia per competenze della verifica, salvata nella dashboard «Bozze dei quiz»: FILE è il
         documento del quiz (db_get di quiz/<id>, con il campo «griglia») o la griglia stessa ({"righe": […], "livelli": […]}).
         Va nel campo «griglia» del documento della verifica, con origine «bozze»: la vista «Feedback» la usa per la
         griglia compilata di ogni studente. Con --unisci il documento della verifica non si riscrive: lo script
         scrive revisione/griglia.json, da applicare con un update di verifiche/ID.
         Senza griglia la pagina propone le competenze dalle tipologie delle domande. --solo=D11,D12 rigenera solo quelle domande (e non il
documento della verifica).

--unisci=VERIFICA  la verifica c'è già nella dashboard (creata con «Nuova correzione», forse con gli
         studenti PDP): VERIFICA è la sua esportazione (list su file, con dati_dashboard.py, di domande e
         valutazioni). Il documento della verifica non si tocca. Ogni riga resta com'è (risposta, sigla,
         ordine, variante, pdp, esclusa, importata, inserito) e prende solo punti, commento, esito e auto
         della proposta. Non cambiano le righe escluse, quelle già inserite in Moodle o modificate dal docente
         (se la proposta è diversa lo script le elenca) e quelle che hanno già un punteggio quando non c'è una
         proposta nuova. Della domanda delle note restano le annotazioni degli studenti. Per ogni domanda si aggiornano max, tipo, criteri,
         breve e titolo. Ogni voce porta la versione letta (versioni.json dell'esportazione).
"""
import datetime
import glob
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dati_dashboard import stampa_gruppi  # noqa: E402
from regole import cerca, combina, leggi_regole  # noqa: E402

CRITERI_CHIUSA = "Domanda a correzione automatica: il punteggio è quello di Moodle, ricalcolato dalle risposte."


def punti_da_parti(v, massimo, recupero=False, pdp=False, regole=None):
    """Il punteggio di un esercizio di codice dalle sue parti, con le regole di criteri.md.

    Recupero: gli errori di sintassi si sommano e si tolgono dall'alto, per intero finché il punteggio è sopra l'80%
    del massimo, a metà tra l'80% e il 60%, un quarto sotto il 60%.
    Studenti PDP: gli errori di sintassi pesano la metà, in ogni verifica.
    Formattazione: conta solo se il resto arriva all'80%, e non porta mai sotto l'80%.
    Metà, soglia della formattazione e mezzi punti sono i valori predefiniti: valgono quelli di «regole» (regole.py).
    """
    ignote = set(v) - {"base", "sintassi", "formattazione", "commento"}
    if ignote or "base" not in v:
        sys.exit(f"Voto {v}: servono «base» e, se servono, «sintassi», «formattazione», «commento».")
    if v.get("sintassi") and not recupero and not pdp:
        sys.exit("«sintassi» si scrive a parte solo in un recupero («recupero»: true) o per uno studente PDP; nelle altre verifiche gli errori di "
                 "sintassi sono già nella base, con la griglia generale.")
    r = (regole or combina())["valori"]
    punti, resto, soglia_f = float(v["base"]), float(v.get("sintassi") or 0), r["K12"]["soglia"] / 100
    if pdp:
        resto *= r["K16"]["pdp"] / 100
    for soglia, peso in ((0.8, 1), (0.6, 0.5), (0, 0.25)) if recupero else ((0, 1),):
        tolti = min(resto * peso, max(0, punti - soglia * massimo))
        punti, resto = punti - tolti, resto - tolti / peso
    if r["K12"]["punti"] and punti >= soglia_f * massimo - 1e-9:
        punti = max(soglia_f * massimo, punti - float(v.get("formattazione") or 0))
    passo = round(1 / r["K02"]["passo"]) if massimo >= 5 else 10                 # mezzi punti, o decimi negli esercizi piccoli
    return math.floor(punti * passo + 0.5 + 1e-9) / passo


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
                   "nome": g.get("nome") or None, "livelli": g.get("livelli") or None, "origine": "bozze", "aggiornata": datetime.date.today().isoformat()}
    p_metro = os.path.join(lavoro, "metro.json")
    if esistente and os.path.exists(p_metro):
        sys.exit("La verifica è già nella dashboard: il metro si salva lì (update di verifiche/ID, campo «metro») e si rilegge, "
                 "così vale anche ciò che cambia il docente dalla pagina. Togli metro.json.")
    metro = json.load(open(p_metro, encoding="utf-8")) if os.path.exists(p_metro) else None
    dove = opz.get("regole") or opz.get("unisci")
    regole = leggi_regole(dove, vid, metro) if dove else combina(None, metro)
    for a in regole["avvisi"]:
        print("ATTENZIONE:", a)
    if esistente and cerca(dove, f"verifiche/{vid}") is None:
        print(f"ATTENZIONE: manca verifiche/{vid} nell'esportazione, quindi non so se la verifica ha un suo metro. Leggilo (get su file) e rilancia.")
    if dove and cerca(dove, "impostazioni/preferenze") is None:
        print("Nessuna preferenza del docente per la correzione nell'esportazione: valgono le regole del plugin.")
    scaglioni = regole["valori"]["N02"]["recupero"] == "scaglioni"
    out = os.path.join(lavoro, "revisione")
    for d in ("domande", "valutazioni"):
        os.makedirs(os.path.join(out, d), exist_ok=True)

    voci, mancanti, intoccate = [], [], []
    for k, dom in sorted(dati["domande"].items(), key=lambda x: int(x[0])):
        did = f"D{int(k):02d}"
        if solo and did not in solo:
            continue
        p_voti = os.path.join(lavoro, "voti", did + ".json")
        prop = json.load(open(p_voti, encoding="utf-8")) if os.path.exists(p_voti) else {}
        voti = {kk.replace(" ", "-"): v for kk, v in prop.get("voti", {}).items()}
        ignote = set(voti) - {s["chiave"] for s in dati["studenti"]}
        if ignote:
            sys.exit(f"voti/{did}.json: sigle che non ci sono tra gli studenti: {', '.join(sorted(ignote))}")
        auto = esiti.get(k)
        chiusa = bool(auto and auto.get("chiusa")) and not voti
        if chiusa:                                    # vale il punteggio di Moodle: non serve un file voti
            voti = {c: [v["auto"], ""] for c, v in auto["studenti"].items() if v.get("auto") is not None}
        gia_dom = esistenti["domande"].get(did, {}) if esistenti else {}
        massimo = dom.get("punti") if dom.get("note") else (dom.get("punti") or prop.get("max") or gia_dom.get("max"))
        if massimo is None:
            sys.exit(f"{did}: punti sconosciuti (riga della dashboard non abbinata): mettili in voti/{did}.json come «max».")
        if prop.get("recupero") and not scaglioni:
            sys.exit(f"voti/{did}.json: «recupero» non si può usare, perché il docente valuta i recuperi come le altre verifiche (N02). "
                     "Togli «recupero» e metti gli errori di sintassi già nella base, con la griglia generale.")
        recupero = bool(prop.get("recupero", regole["recupero"] and scaglioni))
        pdp = {c for c, x in ((esistenti["valutazioni"].get(did) or {}).get("righe", {}) if esistenti else {}).items() if x.get("pdp")}
        voti = {c: [punti_da_parti(v, float(massimo), recupero, c in pdp, regole), v.get("commento") or ""] if isinstance(v, dict) else v
                for c, v in voti.items()}
        pos = re.sub(r"[a-z]$", "", dom.get("pos") or f"D{k}")   # la posizione senza la lettera della variante: T1, non T1a
        doc_dom = {"n": int(k), "breve": pos, "titolo": dom.get("titolo") or f"Domanda {k}",
                   "max": massimo, "tipo": "auto" if auto else "manuale",
                   "criteri": prop.get("criteri", "") or (CRITERI_CHIUSA if chiusa else "") or ("IN ATTESA: proposte non ancora scritte." if not voti else "")}
        if dom.get("tipologia") and not dom.get("note"):
            doc_dom["tipologia"] = dom["tipologia"]
        if dom.get("note"):                           # domanda delle note: niente proposte, solo le annotazioni degli studenti
            doc_dom.update({"breve": "Note", "titolo": "Domanda per note e correzioni", "max": 0, "tipo": "note", "note": True, "criteri": "",
                            "risposte": {s["chiave"]: s["risposte"][k] for s in dati["studenti"] if (s["risposte"].get(k) or "").strip() not in ("", "-")}})
        if esistenti:
            doc_dom = {**gia_dom, **doc_dom}
            if not prop.get("criteri") and not dom.get("note") and not re.match(r"in attesa|$", gia_dom.get("criteri") or "", re.I):   # i criteri già scritti restano
                doc_dom["criteri"] = gia_dom["criteri"]
            if not dom.get("pos") and gia_dom.get("breve"):                     # domanda non abbinata: nome e tipo restano
                doc_dom.update({c: gia_dom[c] for c in ("breve", "titolo", "tipo") if c in gia_dom})
        json.dump(doc_dom, open(os.path.join(out, "domande", did + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        if dom.get("note"):                           # niente righe da correggere: il feedback sta in resoconti/feedback
            voci.append((f"verifiche/{vid}/domande", did, os.path.join(out, "domande", did + ".json")))
            continue
        righe = {}
        gia = (esistenti["valutazioni"].get(did) or {}).get("righe", {}) if esistenti else {}
        for i, s in enumerate(dati["studenti"]):
            p, c = voti.get(s["chiave"], [None, ""])
            if gia.get(s["chiave"], {}).get("esclusa"):
                if s["chiave"] in voti and not chiusa:
                    sys.exit(f"{did} {s['sigla']}: la domanda è esclusa dal PDP, non va corretta.")
                righe[s["chiave"]] = gia[s["chiave"]]
                continue
            vecchia = gia.get(s["chiave"], {})
            if vecchia.get("inserito") or vecchia.get("modificata") or (vecchia.get("punti") is not None and (chiusa or s["chiave"] not in voti)):
                if s["chiave"] in voti and not chiusa and (vecchia.get("punti") is None or float(vecchia["punti"]) != float(p or 0) or (vecchia.get("commento") or "") != (c or "")):
                    intoccate.append(f"{did} {s['sigla']}")
                righe[s["chiave"]] = vecchia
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
                   "studenti": len(dati["studenti"]), "disclaimer": opz.get("disclaimer", ""), **({"metro": metro} if metro else {}),
                   "creato": datetime.date.today().isoformat(), "archiviata": False,
                   "avanzamento": {"righe": 0, "fatte": 0, "ins": 0, "insF": 0}, **({"griglia": griglia} if griglia else {})},
                  open(os.path.join(out, "verifica.json"), "w", encoding="utf-8"), ensure_ascii=False)
        voci.insert(0, ("verifiche", vid, os.path.join(out, "verifica.json")))
    if griglia and (solo or esistente):
        json.dump({"griglia": griglia}, open(os.path.join(out, "griglia.json"), "w", encoding="utf-8"), ensure_ascii=False)
        print(f"Griglia in {os.path.join(out, 'griglia.json')}: applicala con un update di verifiche/{vid} (con ifVersion).")
    if intoccate:
        print("Già inserite in Moodle o modificate dal docente, restano com'erano (la proposta nuova è diversa):", ", ".join(intoccate))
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
