#!/usr/bin/env python3
"""Rilegge il database di una verifica della dashboard «Correzione verifiche» e calcola i totali, per la tabella finale.

Uso:
    python3 riepilogo.py CARTELLA [--csv=riepilogo.csv] [--regole=EXPORT]

CARTELLA  l'esportazione di una verifica (list su file, con dati_dashboard.py, di «verifiche/ID/domande» e
          «verifiche/ID/valutazioni»): sotto CARTELLA, …/domande/DNN.json e …/valutazioni/DNN.json.

Stampa una riga per studente con i punti di ogni domanda, il totale, il voto esatto (totale diviso per
il massimo e moltiplicato per 10; per gli studenti PDP il massimo è senza le domande escluse,
segnate «×») e il voto da comunicare, arrotondato al mezzo voto o come vuole il docente (regola K03: lo
script la legge da impostazioni/preferenze, se è nella cartella; altrimenti con --regole=EXPORT), le righe ancora senza punteggio
e quelle da inserire in Moodle non ancora segnate «inserito». Le somme le fa lo script, mai a mano.
"""
import collections
import csv
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regole import arrotonda_voto, leggi_regole  # noqa: E402


def leggi(p):
    d = json.load(open(p, encoding="utf-8"))
    return d.get("data", d)          # alcuni strumenti avvolgono il corpo in «data»


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    opz = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(arg) != 1:
        sys.exit(__doc__)
    base = arg[0]
    regole = leggi_regole(opz.get("regole") or base)
    domande = {os.path.basename(f)[:-5]: leggi(f) for f in glob.glob(os.path.join(base, "**", "domande", "*.json"), recursive=True)}
    val = {os.path.basename(f)[:-5]: leggi(f) for f in glob.glob(os.path.join(base, "**", "valutazioni", "*.json"), recursive=True)}
    domande = {d: q for d, q in domande.items() if not (q.get("note") or q.get("tipo") == "note")}   # la domanda delle note non conta
    ids = sorted(domande, key=lambda d: domande[d]["n"])
    massimo = sum(float(domande[d]["max"]) for d in ids)
    viste = {}                                         # uno studente è la sua chiave: la sigla può essere diversa in qualche domanda
    for d in val:
        for c, r in val[d]["righe"].items():
            viste.setdefault(c, []).append((r["ord"], r["s"]))
    studenti = sorted((max(o for o, _ in v), c, collections.Counter(s for _, s in v).most_common(1)[0][0]) for c, v in viste.items())
    diverse = [f"{'/'.join(sorted({s for _, s in v}))}" for v in viste.values() if len({s for _, s in v}) > 1]
    if diverse:
        print("ATTENZIONE: stesso studente con sigle diverse nelle domande:", ", ".join(diverse), "\n")
    senza, da_moodle, tabella, voti = [], [], [], []
    for _, c, sigla in studenti:
        riga, tot, mass = [sigla], 0.0, massimo
        for d in ids:
            r = val.get(d, {}).get("righe", {}).get(c)
            if r and r.get("esclusa"):                 # versione PDP: domanda tolta, fuori dai punti e dal massimo
                mass -= float(domande[d]["max"])
                riga.append("×")
                continue
            if not r or r.get("punti") is None:
                senza.append(f"{d} {sigla}")
                riga.append("")
                continue
            p = float(r["punti"])
            tot += p
            riga.append(f"{p:g}".replace(".", ","))
            manuale = domande[d]["tipo"] == "manuale"
            auto = r.get("auto")                     # automatico non calcolato: il punteggio va controllato in Moodle
            if (manuale or auto is None or abs(p - float(auto)) > 0.005) and not r.get("inserito"):
                da_moodle.append(f"{d} {sigla}")
        if mass != massimo:
            riga[0] += " (PDP)"
        riga += [f"{tot:g}".replace(".", ",") + (f"/{mass:g}" if mass != massimo else ""), f"{tot / mass * 10:.2f}".replace(".", ",")]
        voti.append(arrotonda_voto(tot / mass * 10, regole))
        riga.append(f"{round(voti[-1], 2):g}".replace(".", ","))
        tabella.append(riga)
    intest = ["Studente"] + [f"D{domande[d]['n']} ({domande[d]['max']:g})" for d in ids] + [f"Totale ({massimo:g})", "Esatto", "Voto"]
    larg = [max(len(str(x)) for x in col) for col in zip(intest, *tabella)]
    for r in [intest] + tabella:
        print("  ".join(str(x).rjust(w) for x, w in zip(r, larg)))
    print(f"\nMedia dei voti: {sum(voti) / len(voti):.2f} · sufficienti: {sum(v >= 6 for v in voti)}/{len(voti)}")
    print(f"Senza punteggio: {len(senza)}{' (' + ', '.join(senza[:12]) + ('…' if len(senza) > 12 else '') + ')' if senza else ''}")
    print(f"Da inserire in Moodle e non segnate: {len(da_moodle)}")
    if opz.get("csv"):
        with open(opz["csv"], "w", newline="", encoding="utf-8") as f:
            csv.writer(f, delimiter=";").writerows([intest] + tabella)
        print("CSV:", opz["csv"])


if __name__ == "__main__":
    main()
