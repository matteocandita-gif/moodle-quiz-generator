"""Prove dei controlli che eseguono lo script nel browser simulato (dom_finto.js): esito di ogni test di casi_dom.py,
messaggi per gli studenti, sito dell'editor, pagine diverse dalla principale, copia uguale nel template."""
import json
import re
import sys

import facciata
from casi_dom import CASI, SCONTO, SCONTO_JS, P200, pagina
from domande import zip_sito
from prova import esegui

fallite = 0


def riga(ok, testo):
    global fallite
    fallite += not ok
    if not ok or "-v" in sys.argv:
        print("%s %s" % ("  " if ok else "!!", testo))


def file_del_caso(c):
    return {"index.html": pagina(c["html"]), "js/script.js": c["js"], "css/stile.css": c.get("css", "p { margin: 0; }")}


if __name__ == "__main__":
    riga(facciata.dom_nel_template() == facciata.dom_originale(), "dom_finto.js e la copia nel template sono uguali (python3 crea_prototipo.py)")
    for c in CASI:
        uscite = esegui([t for t, _ in c["test"]], {"sito.zip": zip_sito(file_del_caso(c))}, pagina="index.html")
        for (t, attesa), u in zip(c["test"], uscite):
            riga((u == "OK") == attesa and "avvisa l'insegnante" not in u, "%s | %s | %s" % (c["titolo"], t.replace("\n", "; "), u.replace("\n", " // ")))
        if len(uscite) != len(c["test"]):
            riga(False, c["titolo"] + ": uscite " + repr(uscite))
        if "dice" in c:
            riga(any(c["dice"] in u for u in uscite), "%s: tra i messaggi c'è «%s»" % (c["titolo"], c["dice"]))

    def uno(titolo, codice, attesa, dice=None, **opz):
        u = esegui([codice], pagina="index.html", **opz)[0]
        riga((u == "OK") == attesa and (dice is None or dice in u), "%s | %s" % (titolo, u.replace("\n", " // ")))

    sito = {"index.html": "<p>Home</p>", "pagine/sconto.html": pagina(SCONTO).replace('src="js/', 'src="../js/'), "js/script.js": SCONTO_JS, "css/stile.css": ""}
    uno("altra pagina con usa_pagina", 'usa_pagina("pagine/sconto.html")\n' + P200, True, allegati={"sito.zip": zip_sito(sito)})
    uno("pagina senza script", P200, False, "nessuno script", allegati={"sito.zip": zip_sito(sito)})
    editor = json.dumps({"htmlve": 1, "cartelle": ["js"], "files": {"index.html": pagina(SCONTO), "js/script.js": SCONTO_JS}, "immagini": {}})
    uno("sito scritto con l'editor", P200, True, risposta=editor)
    uno("controllo di lettura e passi nello stesso test", 'js_funzione("calcolaSconto")\n' + P200, True, risposta=editor)
    uno("id che non c'è nella pagina", 'clic("bottone")', False, 'id="bottone"', risposta=editor)
    uno("senza node", P200, False, "Node", risposta=editor, senza_node=True)
    print("PROVE DOM FALLITE:", fallite)
