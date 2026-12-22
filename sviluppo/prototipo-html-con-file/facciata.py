"""La facciata di mysqli del prototipo php_sito è una copia di quella del prototipo php_mysqli_sqlite
(domande-php-mysqli-mock/assets/prototipo-sqlite-template.php, fino a «fine del mock»), dentro template.py
tra le righe «# fakedb: inizio» e «# fakedb: fine». Si modifica solo l'originale: crea_prototipo.py
la ricopia con allinea(), e test_php.py controlla che le due siano uguali.
Allo stesso modo DOM_FINTO, il browser simulato dei controlli che eseguono lo script, è una copia di dom_finto.js
(test_dom.py controlla che siano uguali)."""
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
ORIGINALE = os.path.join(QUI, "..", "..", "plugins", "moodle-quiz-generator", "skills", "domande-php-mysqli-mock",
                         "assets", "prototipo-sqlite-template.php")
TEMPLATE = os.path.join(QUI, "template.py")
FINE_MOCK = "/* ======================= fine del mock ======================= */"
BLOCCO = re.compile(r"(FAKEDB_PHP = r''')(.*?)(''')", re.S)
DOM = os.path.join(QUI, "dom_finto.js")
BLOCCO_DOM = re.compile(r"(DOM_FINTO = r''')(.*?)(''')", re.S)


def originale():
    testo = open(ORIGINALE, encoding="utf-8").read()
    return testo[:testo.index(FINE_MOCK) + len(FINE_MOCK)] + "\n"


def nel_template():
    return BLOCCO.search(open(TEMPLATE, encoding="utf-8").read()).group(2)


def ricopia(nuova, blocco, nome):
    for vietato in ("'''", "{{", "{%", "{#"):
        if vietato in nuova:
            raise SystemExit("%s contiene %s: non si può copiare nel template" % (nome, vietato))
    testo = open(TEMPLATE, encoding="utf-8").read()
    if blocco.search(testo).group(2) == nuova:
        return False
    testo = blocco.sub(lambda m: m.group(1) + nuova + m.group(3), testo, count=1)
    open(TEMPLATE, "w", encoding="utf-8").write(testo)
    return True


def dom_originale():
    return "\n" + open(DOM, encoding="utf-8").read()


def dom_nel_template():
    return BLOCCO_DOM.search(open(TEMPLATE, encoding="utf-8").read()).group(2)


def allinea():
    """Ricopia nel template la facciata di mysqli e il browser simulato; restituisce i nomi di ciò che è cambiato."""
    cambiati = []
    if ricopia(originale(), BLOCCO, "la facciata di mysqli"):
        cambiati.append("la facciata di mysqli")
    if ricopia(dom_originale(), BLOCCO_DOM, "dom_finto.js"):
        cambiati.append("il browser simulato (dom_finto.js)")
    return cambiati
