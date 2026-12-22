#!/usr/bin/env python3
"""Le regole di correzione che valgono per una verifica: quelle del plugin, cambiate dalle preferenze del docente e
dal metro della verifica (references/preferenze-correzione.md).

Uso:
    python3 regole.py EXPORT [--id=ID_VERIFICA]

EXPORT   la cartella esportata con dati_dashboard.py: impostazioni/preferenze.json e verifiche/ID.json (se ci sono).

Stampa ogni regola con la sua origine (plugin, docente, verifica): serve per il riassunto da mostrare al docente prima di
correggere. prepara_revisione.py e riepilogo.py usano le stesse regole per i conti.

Una voce è {"codice": "K12", "testo": "…", "valore": {…}}. Per i conti serve «valore»; il testo lo segue Claude.
"""
import glob
import json
import math
import os
import sys

PREDEFINITE = {
    "K01": {"sintassi": 80, "lievi": 60, "gravi": 40},
    "K02": {"passo": 0.5},
    "K03": {"voto": "mezzo"},
    "K12": {"punti": 2, "su": 15, "soglia": 80},
    "K15": {"somiglianze": True},
    "K16": {"pdp": 50},
    "N02": {"recupero": "scaglioni"},
    "C01": {"quando": "non-pieno"},
    "C02": {"lungo": "breve"},
    "C05": {"persona": "tu"},
    "C08": {"frase": "Il seguente feedback è stato scritto con l'aiuto di una IA generativa. "
                     "La valutazione è stata svolta dal docente."},
}
NOMI = {"K01": "Griglia generale", "K02": "Passo dei punteggi", "K03": "Arrotondamento del voto", "K12": "Formattazione del codice",
        "K15": "Somiglianze", "K16": "Sintassi per gli studenti PDP", "N02": "Verifiche di recupero", "C01": "Quando scrivere il commento",
        "C02": "Lunghezza del commento", "C05": "Persona del commento", "C08": "Frase sull'IA"}
NEI_CONTI = ("K02", "K03", "K12", "K16", "N02")              # codici che gli script usano nei calcoli
VOTI = {"mezzo": 0.5, "quarto": 0.25, "decimo": 0.1, "intero": 1, "esatto": 0}
AMMESSI = {("K02", "passo"): (0.1, 0.25, 0.5, 1), ("K03", "voto"): tuple(VOTI), ("N02", "recupero"): ("scaglioni", "altre")}


def _voci(doc):
    v = (doc or {}).get("voci")
    return [x for x in v if isinstance(x, dict) and x.get("testo")] if isinstance(v, list) else []


def combina(preferenze=None, metro=None):
    """{"valori": {codice: {…}}, "origine": {codice: "plugin"|"docente"|"verifica"}, "voci": […], "recupero": bool, "avvisi": […]}"""
    valori, origine = {k: dict(v) for k, v in PREDEFINITE.items()}, {k: "plugin" for k in PREDEFINITE}
    voci, avvisi = [], []
    for doc, chi in ((preferenze, "docente"), (metro, "verifica")):
        for v in _voci(doc):
            cod, val = v.get("codice"), v.get("valore")
            voci.append({"codice": cod, "testo": v["testo"], "origine": chi})
            if cod in valori:
                origine[cod] = chi
                if isinstance(val, dict):
                    valori[cod].update({c: x for c, x in val.items() if c in PREDEFINITE[cod]})
                elif cod in NEI_CONTI:
                    avvisi.append(f"{cod} ({NOMI[cod]}) è scritta solo a parole: nei conti vale ancora {valori[cod]}. Aggiungi «valore».")
    for (cod, campo), ammessi in AMMESSI.items():
        if valori[cod][campo] not in ammessi:
            sys.exit(f"Regola {cod}: «{campo}» vale {valori[cod][campo]!r}, può valere solo {', '.join(map(str, ammessi))}.")
    for cod, campo, massimo in (("K12", "soglia", 100), ("K16", "pdp", 100), ("K12", "punti", None)):
        x = valori[cod][campo]
        if isinstance(x, bool) or not isinstance(x, (int, float)) or x < 0 or (massimo and x > massimo):
            sys.exit(f"Regola {cod}: «{campo}» vale {x!r}, serve un numero{' da 0 a 100' if massimo else ' non negativo'}.")
    return {"valori": valori, "origine": origine, "voci": voci, "recupero": bool((metro or {}).get("recupero")), "avvisi": avvisi}


def _json(p):
    d = json.load(open(p, encoding="utf-8"))
    return d.get("data", d) if isinstance(d, dict) else None


def cerca(cartella, percorso):
    """Il documento «percorso» in una cartella esportata, o None."""
    f = sorted(glob.glob(os.path.join(glob.escape(cartella), "**", *percorso.split("/")) + ".json", recursive=True), key=len)
    return _json(f[0]) if f else None


def leggi_regole(cartella, vid=None, metro=None):
    if metro is None and vid:
        metro = (cerca(cartella, f"verifiche/{vid}") or {}).get("metro")
    return combina(cerca(cartella, "impostazioni/preferenze"), metro)


def arrotonda_voto(voto, regole=None):
    """Il voto in decimi come va comunicato (di norma al mezzo voto più vicino)."""
    passo = VOTI[(regole or combina())["valori"]["K03"]["voto"]]
    return math.floor(voto / passo + 0.5 + 1e-9) * passo if passo else voto


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    opz = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(arg) != 1:
        sys.exit(__doc__)
    r = leggi_regole(arg[0], opz.get("id"))
    print("Verifica di recupero:", "sì" if r["recupero"] else "no")
    for cod, val in r["valori"].items():
        testi = [v["testo"] for v in r["voci"] if v["codice"] == cod]
        print(f"{cod}  {NOMI[cod]} [{r['origine'][cod]}]: {testi[-1] if testi else json.dumps(val, ensure_ascii=False)}")
    altre = [v for v in r["voci"] if v["codice"] not in r["valori"]]
    if altre:
        print("\nAltre regole, in ordine (l'ultima vince):")
        for v in altre:
            print(f"- [{v['origine']}] {v['codice'] + ': ' if v['codice'] else ''}{v['testo']}")
    for a in r["avvisi"]:
        print("ATTENZIONE:", a)


if __name__ == "__main__":
    main()
