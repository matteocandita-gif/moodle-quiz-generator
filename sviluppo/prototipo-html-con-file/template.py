# Prototipo html_con_file: controlla la pagina HTML consegnata dallo studente.
# Lo stesso template fa anche css_con_test (CSS o HTML nella casella) e php_sito (sito con pagine PHP
# eseguite davvero con php: parametro del template "php").
# La pagina arriva come file allegato (.html, oppure .zip con la cartella del sito),
# dal sito scritto con l'editor (interfaccia html_sito: JSON con "htmlve": 1)
# o, se non ci sono allegati, dalla casella di risposta.
# Ogni test chiama UNA funzione di controllo (elenco nella descrizione del prototipo):
# la funzione stampa OK se il requisito c'è, altrimenti un messaggio per lo studente.
# Output atteso di ogni test: OK.

import base64
import binascii
import json
import os
import posixpath
import re
import shutil
import subprocess
import tempfile
import zipfile
from html import unescape
from html.parser import HTMLParser
from urllib.parse import unquote

SEPARATORE = "#<ab@17943918#@>#"
ALLEGATI = [n for n in "{{ ATTACHMENTS }}".split(",") if n.strip()]
RISPOSTA = """{{ STUDENT_ANSWER | e('py') }}"""
SOLUZIONE = """{{ QUESTION.answer | e('py') }}"""
PAGINA = "{{ pagina | default('') }}".strip()   # parametro del template: il file da controllare
PHP = "{{ php | default('') }}".strip() not in ("", "0")   # parametro del template: prototipo php_sito
# parametro del template: controllo tollerante (pagine e campi del modulo trovati anche con nomi diversi,
# uscita confrontata parola per parola o solo sui dati indicati con cerca=)
LASCO = "{{ lasco | default('') }}".strip() not in ("", "0")
# parametro del template: il database delle pagine PHP (nome di mysqli_connect e del file .db allegato)
DATABASE = "{{ database | default('') }}".strip()

CARTELLA = "consegna"
FILE_DI_SISTEMA = {"thumbs.db", "desktop.ini", ".ds_store"}   # li crea il sistema operativo: si ignorano
VUOTI = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
         "param", "source", "track", "wbr"}


# ------------------------------------------------------------ preparazione della consegna

def leggi_testo(percorso):
    """Legge un file di testo: UTF-8 oppure la codifica di Windows (Notepad++ in ANSI)."""
    with open(percorso, "rb") as f:
        dati = f.read()
    for codifica in ("utf-8-sig", "cp1252"):
        try:
            return dati.decode(codifica)
        except UnicodeDecodeError:
            pass
    return dati.decode("utf-8", errors="replace")


def estrai_zip(nome):
    """Estrae lo zip nella cartella della consegna, saltando i percorsi pericolosi."""
    with zipfile.ZipFile(nome) as z:
        for voce in z.infolist():
            percorso = voce.filename.replace("\\", "/")
            if voce.is_dir() or percorso.startswith("/") or ".." in percorso.split("/"):
                continue
            if percorso.startswith("__MACOSX/") or posixpath.basename(percorso).lower() in FILE_DI_SISTEMA:
                continue
            destinazione = os.path.join(CARTELLA, *percorso.split("/"))
            os.makedirs(os.path.dirname(destinazione), exist_ok=True)
            with z.open(voce) as sorgente, open(destinazione, "wb") as uscita:
                shutil.copyfileobj(sorgente, uscita)


def sito_dall_editor(testo):
    """Se la risposta viene dall'editor HTML (JSON con "htmlve": 1), restituisce il sito, altrimenti None.
    Il JSON può arrivare da solo (domanda Saggio) o dentro la serializzazione dell'interfaccia Html
    di CodeRunner ({"crui_sito": ["{...}"]})."""
    testo = testo.strip()
    if not testo.startswith("{"):
        return None
    try:
        dati = json.loads(testo)
    except ValueError:
        return None
    if isinstance(dati, dict) and dati.get("htmlve") == 1 and isinstance(dati.get("files"), dict):
        return dati
    if isinstance(dati, dict):
        for valore in dati.values():
            for elemento in (valore if isinstance(valore, list) else [valore]):
                if isinstance(elemento, str):
                    sito = sito_dall_editor(elemento)
                    if sito is not None:
                        return sito
    return None


# Immagine PNG di 1x1 pixel: segnaposto quando l'immagine vera non è disponibile (i controlli guardano i percorsi).
SEGNAPOSTO_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


def percorso_sicuro(percorso):
    """Percorso relativo dentro la cartella della consegna, oppure None se esce dalla cartella."""
    parti = percorso.replace("\\", "/").split("/")
    if percorso.startswith("/") or any(p in ("", ".", "..") for p in parti):
        return None
    return os.path.join(CARTELLA, *parti)


def scrivi_sito(sito):
    """Ricrea nella cartella della consegna le cartelle, i file e le immagini del sito scritto con l'editor HTML."""
    for cartella in sito.get("cartelle") or []:
        destinazione = percorso_sicuro(str(cartella))
        if destinazione:
            os.makedirs(destinazione, exist_ok=True)
    for nome, contenuto in sito["files"].items():
        destinazione = percorso_sicuro(str(nome))
        if not destinazione or not isinstance(contenuto, str):
            continue
        os.makedirs(os.path.dirname(destinazione), exist_ok=True)
        with open(destinazione, "w", encoding="utf-8") as f:
            f.write(contenuto)
    # Immagini: fornite dalla domanda (nome del file) oppure caricate dallo studente (data URL).
    for nome, origine in (sito.get("immagini") or {}).items():
        destinazione = percorso_sicuro(str(nome))
        if not destinazione or not isinstance(origine, str):
            continue
        os.makedirs(os.path.dirname(destinazione), exist_ok=True)
        dati = None
        if origine.startswith("data:") and "," in origine:
            try:
                dati = base64.b64decode(origine.split(",", 1)[1])
            except (ValueError, binascii.Error):
                dati = None
        elif os.path.isfile(os.path.basename(origine)):
            # La stessa immagine allegata alla domanda come file di supporto: si usa quella vera.
            with open(os.path.basename(origine), "rb") as f:
                dati = f.read()
        with open(destinazione, "wb") as f:
            f.write(dati if dati is not None else SEGNAPOSTO_PNG)


def pagina_della_soluzione(soluzione):
    """Se la soluzione dell'autore è un sito dell'editor HTML, ne prende la pagina principale."""
    sito = sito_dall_editor(soluzione)
    if sito is None:
        return soluzione
    return sito["files"].get(PAGINA or "index.html", "")


SITO_SOLUZIONE = sito_dall_editor(SOLUZIONE)   # la soluzione intera, per eseguire le sue pagine PHP
SOLUZIONE = pagina_della_soluzione(SOLUZIONE)


def prepara_consegna():
    """Mette tutti i file consegnati in CARTELLA e restituisce (elenco dei file, avviso)."""
    os.makedirs(CARTELLA, exist_ok=True)
    avviso = ""
    for nome in ALLEGATI:
        if nome.lower().endswith(".zip"):
            try:
                estrai_zip(nome)
            except zipfile.BadZipFile:
                avviso = "Il file %s non è un archivio .zip valido." % nome
        else:
            shutil.copy(nome, os.path.join(CARTELLA, nome))
    sito_editor = None if ALLEGATI else sito_dall_editor(RISPOSTA)
    if sito_editor is not None:
        scrivi_sito(sito_editor)
    elif not ALLEGATI and RISPOSTA.strip():
        with open(os.path.join(CARTELLA, PAGINA or "index.html"), "w", encoding="utf-8") as f:
            f.write(RISPOSTA)
    file_consegnati = []
    for radice, _, nomi in os.walk(CARTELLA):
        for nome in nomi:
            completo = os.path.join(radice, nome)
            file_consegnati.append(os.path.relpath(completo, CARTELLA).replace(os.sep, "/"))
    return sorted(file_consegnati), avviso


def scegli_pagina(file_consegnati):
    """Trova il file da controllare: PAGINA se indicato, altrimenti l'unico .html in cima."""
    if PAGINA.lower().endswith(".css") and not ALLEGATI:
        # prototipo css_con_test: la casella contiene un foglio di stile, non una pagina
        if PAGINA in file_consegnati:
            return PAGINA, ""
        return None, "La risposta è vuota: scrivi il codice CSS nella casella."
    html = [f for f in file_consegnati if f.lower().endswith((".html", ".htm"))]
    if PAGINA.lower().endswith(".php"):
        html = [f for f in file_consegnati if f.lower().endswith(".php")]   # prototipo php_sito
    if PAGINA:
        trovati = [f for f in html if posixpath.basename(f) == PAGINA]
        if not trovati:
            simili = [f for f in html if posixpath.basename(f).lower() == PAGINA.lower()]
            if simili and LASCO:
                return min(simili, key=lambda f: f.count("/")), ""
            if simili:
                return None, ("Il file si deve chiamare %s, tu l'hai chiamato %s: "
                              "attenzione a maiuscole e minuscole." % (PAGINA, posixpath.basename(simili[0])))
            return None, "Non trovo il file %s nella tua consegna." % PAGINA
        # se ce ne sono più di uno (per esempio in più cartelle) si prende quello più in alto
        return min(trovati, key=lambda f: f.count("/")), ""
    if not html:
        return None, "Non trovo nessun file .html nella tua consegna."
    in_cima = min(f.count("/") for f in html)
    candidati = [f for f in html if f.count("/") == in_cima]
    if len(candidati) > 1:
        return None, ("Hai consegnato più pagine (%s) e non so quale controllare."
                      % ", ".join(candidati))
    return candidati[0], ""


# ------------------------------------------------------------ lettura dell'HTML

class Elemento:
    def __init__(self, tag, attributi, genitore, riga):
        self.tag = tag
        self.attributi = attributi
        self.genitore = genitore
        self.riga = riga
        self.figli = []
        self.pezzi_di_testo = []

    def testo(self):
        """Tutto il testo dell'elemento e dei suoi figli, con gli spazi normalizzati."""
        parti = list(self.pezzi_di_testo)
        for figlio in self.figli:
            parti.append(figlio.testo())
        return " ".join(" ".join(parti).split())

    def antenati(self):
        e = self.genitore
        while e is not None:
            yield e
            e = e.genitore


class Lettore(HTMLParser):
    """Costruisce l'albero degli elementi e annota i tag non chiusi o chiusi senza apertura."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.radice = Elemento("#documento", {}, None, 0)
        self.aperti = [self.radice]
        self.elementi = []
        self.problemi_chiusura = []

    def handle_starttag(self, tag, attrs):
        e = Elemento(tag, {n: (v if v is not None else "") for n, v in attrs},
                     self.aperti[-1], self.getpos()[0])
        self.aperti[-1].figli.append(e)
        self.elementi.append(e)
        if tag not in VUOTI:
            self.aperti.append(e)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VUOTI:
            self.aperti.pop()

    def handle_endtag(self, tag):
        if tag in VUOTI:
            return
        aperti = [e.tag for e in self.aperti]
        if tag not in aperti:
            self.problemi_chiusura.append(
                "Riga %d: chiudi </%s>, ma non c'è un <%s> aperto." % (self.getpos()[0], tag, tag))
            return
        while self.aperti[-1].tag != tag:
            e = self.aperti.pop()
            self.problemi_chiusura.append("Riga %d: il tag <%s> non è chiuso." % (e.riga, e.tag))
        self.aperti.pop()

    def handle_data(self, data):
        self.aperti[-1].pezzi_di_testo.append(data)

    def close(self):
        super().close()
        for e in self.aperti[1:]:
            self.problemi_chiusura.append("Riga %d: il tag <%s> non è chiuso." % (e.riga, e.tag))


def usa_pagina(percorso):
    """Legge la pagina indicata (percorso dalla cartella del sito) e la rende quella da controllare."""
    global PAGINA_SCELTA, PAGINA_TRACCIA, LETTORE, ELEMENTI
    PAGINA_TRACCIA = percorso
    completo = nel_sito(file_dello_studente(percorso))
    if completo not in FILE_CONSEGNATI:
        raise ConsegnaIncompleta("Non trovo la pagina %s nella tua consegna." % percorso)
    PAGINA_SCELTA = completo
    LETTORE = Lettore()
    if completo.lower().endswith(".css"):
        LETTORE.close()          # un foglio di stile nella casella: nessun elemento HTML
        ELEMENTI = LETTORE.elementi
        return
    LETTORE.feed(leggi_testo(os.path.join(CARTELLA, completo)))
    LETTORE.close()
    ELEMENTI = LETTORE.elementi


class ConsegnaIncompleta(Exception):
    pass


def nel_sito(percorso):
    """Da un percorso scritto dal docente (relativo alla cartella del sito) al percorso nella consegna."""
    return posixpath.normpath(posixpath.join(SITO, percorso)) if SITO else posixpath.normpath(percorso)


def dal_sito(percorso):
    """Il percorso come lo vede lo studente, a partire dalla cartella del sito."""
    return posixpath.relpath(percorso, SITO) if SITO else percorso


# ------------------------------------------------------------ modalità tollerante (parametro lasco)

def leggi_html(testo):
    lettore = Lettore()
    lettore.feed(testo)
    lettore.close()
    return lettore


def stesso_file(percorso):
    """Il file dello studente con il percorso indicato, anche con maiuscole diverse o in un'altra cartella
    del sito (percorso dalla cartella del sito), oppure None."""
    completo = nel_sito(percorso)
    if completo in FILE_CONSEGNATI:
        return percorso
    for f in FILE_CONSEGNATI:
        if f.lower() == completo.lower():
            return dal_sito(f)
    nome = posixpath.basename(completo).lower()
    stessi = [f for f in FILE_CONSEGNATI if posixpath.basename(f).lower() == nome
              and (not SITO or f.startswith(SITO + "/"))]
    if stessi:
        return dal_sito(min(stessi, key=lambda f: f.count("/")))
    return None


def indirizzo_locale(indirizzo):
    pulito = unquote(indirizzo.strip().split("#")[0].split("?")[0])
    if not pulito or pulito.lower().startswith(("http:", "https:", "mailto:", "tel:", "javascript:", "data:", "/")):
        return None
    return pulito


def collegamenti(percorso):
    """I moduli e i link che nella soluzione portano alla pagina indicata, ognuno con il modulo o il link che
    gli corrisponde nella stessa pagina dello studente (stesso testo del link, altrimenti stessa posizione)."""
    if SITO_SOLUZIONE is None:
        return
    for pagina_s, testo in sorted(SITO_SOLUZIONE["files"].items()):
        if not pagina_s.lower().endswith((".html", ".htm", ".php")):
            continue
        pagina_stu = stesso_file(pagina_s)
        if pagina_stu is None:
            continue
        el_sol = leggi_html(testo).elementi
        el_stu = leggi_html(leggi_testo(os.path.join(CARTELLA, nel_sito(pagina_stu)))).elementi
        for tag, attributo in (("form", "action"), ("a", "href")):
            del_sol = [e for e in el_sol if e.tag == tag]
            dello_stu = [e for e in el_stu if e.tag == tag]
            for i, e in enumerate(del_sol):
                pulito = indirizzo_locale(e.attributi.get(attributo) or "")
                if pulito is None:
                    continue
                if posixpath.normpath(posixpath.join(posixpath.dirname(pagina_s), pulito)) != posixpath.normpath(percorso):
                    continue
                candidati = [x for x in dello_stu if tag == "a" and x.testo().lower() == e.testo().lower()]
                if not candidati and i < len(dello_stu):
                    candidati = [dello_stu[i]]
                for x in candidati:
                    suo = indirizzo_locale(x.attributi.get(attributo) or "")
                    if suo is None:
                        continue
                    arrivo = stesso_file(posixpath.normpath(posixpath.join(posixpath.dirname(pagina_stu), suo)))
                    yield {"tag": tag, "sol": e, "stu": x, "el_sol": el_sol, "el_stu": el_stu, "arrivo": arrivo}


def pagina_collegata(percorso):
    """La pagina dello studente a cui portano il suo modulo o il suo link che, nella soluzione, portano
    alla pagina indicata: così il controllo segue i suoi collegamenti anche se ha scelto altri nomi."""
    for c in collegamenti(percorso):
        if c["arrivo"] is not None:
            return c["arrivo"]
    return None


def nomi_della_coda(href):
    """I nomi dei dati nel ?… di un link, nell'ordine."""
    coda = href.split("#")[0].split("?", 1)[1] if "?" in href else ""
    return [unquote(x.split("=")[0]) for x in coda.split("&") if x.split("=")[0]]


def dati_dello_studente(pagina, get, post):
    """Controllo tollerante: i dati di un test che apre direttamente una pagina PHP, con i nomi che usa lo
    studente: quelli del suo modulo (o dei suoi link ?…) che porta alla pagina, abbinati come in invia."""
    if not LASCO:
        return get, post
    dati = dict(get or {}, **(post or {}))
    if not dati:
        return get, post
    for c in collegamenti(pagina):
        if c["arrivo"] is None:
            continue
        if c["tag"] == "form":
            campi_sol = campi_del_modulo(c["sol"], c["el_sol"])
            campi_stu = campi_del_modulo(c["stu"], c["el_stu"])
            mappa = mappa_campi(list(dati), campi_sol, c["el_sol"], campi_stu, c["el_stu"])
            traduci = lambda d: None if d is None else {
                mappa.get(k, k): valore_per_lo_studente(v, k, campi_sol, mappa.get(k, k), campi_stu) for k, v in d.items()}
        else:
            nomi_sol = nomi_della_coda(c["sol"].attributi.get("href", ""))
            nomi_stu = nomi_della_coda(c["stu"].attributi.get("href", ""))
            mappa = {k: k for k in dati if k in nomi_stu}
            for k in dati:
                if k not in mappa:
                    simile = next((n for n in nomi_stu if n.lower() == k.lower() and n not in mappa.values()), None)
                    if simile:
                        mappa[k] = simile
            rimasti_sol = [k for k in nomi_sol if k in dati and k not in mappa]
            rimasti_stu = [n for n in nomi_stu if n not in mappa.values() and n not in dati]
            mappa.update(zip(rimasti_sol, rimasti_stu))
            traduci = lambda d: None if d is None else {mappa.get(k, k): v for k, v in d.items()}
        return traduci(get), traduci(post)
    return get, post


def file_dello_studente(percorso):
    """Il file dello studente che corrisponde a quello della traccia: con il controllo tollerante si cerca
    anche senza maiuscole, in un'altra cartella o seguendo i suoi moduli e link."""
    if not LASCO or nel_sito(percorso) in FILE_CONSEGNATI:
        return percorso
    return stesso_file(percorso) or pagina_collegata(percorso) or percorso


FILE_CONSEGNATI, ERRORE_CONSEGNA = prepara_consegna()
PAGINA_PRINCIPALE, SITO = None, ""
if not ERRORE_CONSEGNA:
    PAGINA_PRINCIPALE, ERRORE_CONSEGNA = scegli_pagina(FILE_CONSEGNATI)
if PAGINA_PRINCIPALE:
    SITO = posixpath.dirname(PAGINA_PRINCIPALE)   # la cartella del sito è quella della pagina principale
PAGINA_SCELTA, LETTORE, ELEMENTI = None, None, []
PAGINA_TRACCIA = None   # la pagina come la chiama la traccia (con il controllo tollerante può avere un altro nome)


# ------------------------------------------------------------ funzioni di supporto

PROBLEMI_DEL_TEST = None   # dentro esegui_test: i problemi di tutti i controlli dello stesso test


def esito(problemi):
    """Stampa OK se non ci sono problemi, altrimenti un problema per riga. Dentro un test i problemi si
    raccolgono, così un test con più controlli (un invio e poi stessa_tabella) stampa un solo esito."""
    if PROBLEMI_DEL_TEST is not None:
        PROBLEMI_DEL_TEST.extend(problemi)
    elif problemi:
        print("\n".join(problemi))
    else:
        print("OK")


def trova(tag, dentro=None):
    elementi = [e for e in ELEMENTI if e.tag == tag]
    if dentro:
        elementi = [e for e in elementi if any(a.tag == dentro for a in e.antenati())]
    return elementi


def descrivi(tag, dentro):
    return "<%s>" % tag + (" dentro <%s>" % dentro if dentro else "")


def risolvi(indirizzo):
    """Il file a cui porta un percorso relativo scritto nella pagina, rispetto alla cartella della pagina."""
    pulito = unquote(indirizzo.split("#")[0].split("?")[0])
    cartella = posixpath.dirname(PAGINA_SCELTA)
    return posixpath.normpath(posixpath.join(cartella, pulito))


def problema_indirizzo(indirizzo):
    """None se il percorso porta a un file consegnato (o è esterno), altrimenti il messaggio."""
    minuscolo = indirizzo.strip().lower()
    if minuscolo.startswith(("http://", "https://", "mailto:", "tel:", "#", "javascript:", "data:")):
        return None
    if minuscolo == "":
        return "è vuoto"
    if minuscolo.startswith("file:") or (len(minuscolo) > 1 and minuscolo[1] == ":"):
        return "è un percorso del tuo computer: sul server non esiste. Usa un percorso relativo"
    if "\\" in indirizzo:
        return "contiene \\: nei percorsi del web le cartelle si separano con /"
    if indirizzo.startswith("/"):
        return "inizia con /: usa un percorso relativo alla pagina"
    destinazione = risolvi(indirizzo)
    if destinazione in FILE_CONSEGNATI:
        return None
    simili = [f for f in FILE_CONSEGNATI if f.lower() == destinazione.lower()]
    if simili:
        return ("porta a %s, ma il file si chiama %s: sul server maiuscole e minuscole "
                "contano" % (dal_sito(destinazione), dal_sito(simili[0])))
    return "porta a %s, che non c'è nei file consegnati" % dal_sito(destinazione)


def quasi_giusti(tag, nome, destinazione):
    """Per i messaggi: i tag che puntano a un file con lo stesso nome ma con un percorso sbagliato."""
    nome_file = posixpath.basename(destinazione).lower()
    indizi = []
    for e in trova(tag):
        indirizzo = e.attributi.get(nome, "")
        if posixpath.basename(indirizzo.replace("\\", "/")).lower() == nome_file:
            problema = problema_indirizzo(indirizzo) or "porta a %s" % dal_sito(risolvi(indirizzo))
            indizi.append('Riga %d: hai scritto %s="%s", che %s.' % (e.riga, nome, indirizzo, problema))
    return indizi


# ------------------------------------------------------------ funzioni di controllo (una per test)

def struttura_base():
    """La pagina ha html, head con un title non vuoto, e body, nell'ordine giusto."""
    problemi = []
    for tag in ("html", "head", "title", "body"):
        if not trova(tag):
            problemi.append("Manca il tag <%s>." % tag)
    if trova("title") and not trova("title", dentro="head"):
        problemi.append("Il <title> deve stare dentro <head>.")
    if trova("title") and not trova("title")[0].testo():
        problemi.append("Il <title> è vuoto: scrivi il titolo della pagina.")
    if trova("head") and trova("body") and trova("head")[0].riga > trova("body")[0].riga:
        problemi.append("Il <head> deve venire prima del <body>.")
    for e in ELEMENTI:
        if e.tag not in ("html", "head", "title", "meta", "link", "style", "script", "base", "body") \
                and not any(a.tag == "body" for a in e.antenati()) and trova("body"):
            problemi.append("Riga %d: <%s> sta fuori dal <body>." % (e.riga, e.tag))
    esito(problemi)


def tag_chiusi():
    """Ogni tag aperto è chiuso, e nell'ordine giusto."""
    esito(LETTORE.problemi_chiusura)


def almeno(n, tag, dentro=None):
    trovati = len(trova(tag, dentro))
    if trovati >= n:
        esito([])
    else:
        esito(["Ci sono %d elementi %s, ne servono almeno %d." % (trovati, descrivi(tag, dentro), n)])


def esattamente(n, tag, dentro=None):
    trovati = len(trova(tag, dentro))
    if trovati == n:
        esito([])
    else:
        esito(["Ci sono %d elementi %s, ne servono esattamente %d." % (trovati, descrivi(tag, dentro), n)])


def presente(tag, dentro=None):
    if trova(tag, dentro):
        esito([])
    else:
        esito(["Manca un elemento %s." % descrivi(tag, dentro)])


def attributo(tag, nome, valore=None):
    """Almeno un elemento tag ha l'attributo nome (con il valore indicato, se c'è)."""
    elementi = trova(tag)
    if not elementi:
        esito(["Manca un elemento <%s>." % tag])
    elif valore is None:
        if any(nome in e.attributi for e in elementi):
            esito([])
        else:
            esito(["Nessun <%s> ha l'attributo %s." % (tag, nome)])
    elif any(e.attributi.get(nome, "").strip().lower() == valore.lower() for e in elementi):
        esito([])
    else:
        esito(['Nessun <%s> ha %s="%s".' % (tag, nome, valore)])


def tutti_con_attributo(tag, nome):
    """Ogni elemento tag ha l'attributo nome non vuoto (per esempio alt in tutte le img)."""
    if not trova(tag):
        esito(["Nella pagina non c'è nessun <%s>." % tag])
        return
    mancanti = [e for e in trova(tag) if not e.attributi.get(nome, "").strip()]
    esito(["Riga %d: <%s> senza %s." % (e.riga, tag, nome) for e in mancanti])


def testo(tag, parole):
    """Almeno un elemento tag contiene il testo indicato (maiuscole e spazi non contano)."""
    cercato = " ".join(parole.lower().split())
    if any(cercato in e.testo().lower() for e in trova(tag)):
        esito([])
    else:
        esito(["Nessun <%s> contiene il testo «%s»." % (tag, parole)])


def link_validi(*pagine):
    """Ogni href e src relativo porta a un file che c'è davvero nella consegna.
    Senza argomenti controlla la pagina principale; altrimenti le pagine indicate."""
    problemi = []
    for pagina in (pagine or [dal_sito(PAGINA_PRINCIPALE)]):
        usa_pagina(pagina)
        for e in ELEMENTI:
            for nome in ("href", "src"):
                if nome in e.attributi and e.tag in ("a", "img", "link", "script", "source", "iframe"):
                    messaggio = problema_indirizzo(e.attributi[nome])
                    if messaggio:
                        problemi.append('%s, riga %d: %s="%s" %s.'
                                        % (pagina, e.riga, nome, e.attributi[nome], messaggio))
    esito(problemi)


def link_a(destinazione):
    """C'è un <a> il cui href porta al file indicato (percorso dalla cartella del sito)."""
    for e in trova("a"):
        indirizzo = e.attributi.get("href", "")
        if problema_indirizzo(indirizzo) is None and risolvi(indirizzo) == nel_sito(destinazione):
            esito([])
            return
    esito(["Manca un link che porta alla pagina %s." % destinazione] + quasi_giusti("a", "href", destinazione))


def immagine(destinazione):
    """C'è un <img> il cui src porta al file indicato (percorso dalla cartella del sito)."""
    for e in trova("img"):
        indirizzo = e.attributi.get("src", "")
        if problema_indirizzo(indirizzo) is None and risolvi(indirizzo) == nel_sito(destinazione):
            esito([])
            return
    esito(["Manca l'immagine %s." % destinazione] + quasi_giusti("img", "src", destinazione))


def file_presente(percorso):
    """Nella cartella del sito c'è il file indicato (per esempio img/logo.png)."""
    if nel_sito(percorso) in FILE_CONSEGNATI:
        esito([])
        return
    simili = [f for f in FILE_CONSEGNATI if f.lower() == nel_sito(percorso).lower()]
    if simili:
        esito(["Il file %s si deve chiamare %s: maiuscole e minuscole contano." % (dal_sito(simili[0]), percorso)])
    else:
        esito(["Nella consegna manca il file %s." % percorso])


# ------------------------------------------------------------ link: ancore, link esterni, contenuto

def ancore_valide(almeno=1):
    """Ci sono almeno n link a un punto della pagina (href="#id"), ognuno porta a un id che esiste,
    e gli id della pagina sono tutti diversi."""
    problemi = []
    id_visti = {}
    for e in ELEMENTI:
        if "id" in e.attributi:
            identificatore = e.attributi["id"]
            if identificatore in id_visti:
                problemi.append('Riga %d: id="%s" c\'è già alla riga %d: ogni id deve essere unico, '
                                'altrimenti il link porta sempre al primo.' % (e.riga, identificatore, id_visti[identificatore]))
            else:
                id_visti[identificatore] = e.riga
    ancore = [e for e in trova("a") if e.attributi.get("href", "").startswith("#") and len(e.attributi["href"]) > 1]
    for e in ancore:
        destinazione = e.attributi["href"][1:]
        if destinazione not in id_visti:
            simili = [x for x in id_visti if x.lower() == destinazione.lower()]
            problemi.append('Riga %d: href="#%s" cerca l\'id %s, che nella pagina non c\'è%s.'
                            % (e.riga, destinazione, destinazione,
                               " (c'è %s: maiuscole e minuscole contano)" % simili[0] if simili else ""))
    for e in trova("a"):
        indirizzo = e.attributi.get("href", "")
        if not indirizzo.startswith("#") and indirizzo in id_visti:
            problemi.append('Riga %d: href="%s" è il nome di un id: per un punto della pagina ci vuole il '
                            'cancelletto, href="#%s".' % (e.riga, indirizzo, indirizzo))
    if len(ancore) < almeno:
        problemi.append("Ci sono %d link a un punto della pagina (href=\"#...\"), ne servono almeno %d."
                        % (len(ancore), almeno))
    esito(problemi)


def link_esterno(nuova_scheda=False):
    """C'è un link a un altro sito, con l'indirizzo completo (https://); con nuova_scheda=True deve
    aprirsi in una nuova scheda (target="_blank")."""
    esterni = [e for e in trova("a")
               if e.attributi.get("href", "").strip().lower().startswith(("http://", "https://"))]
    if not esterni:
        quasi = [e for e in trova("a") if e.attributi.get("href", "").strip().lower().startswith("www.")]
        esito(["Manca un link a un altro sito, con l'indirizzo completo che comincia con https://."]
              + ['Riga %d: href="%s" comincia con www: senza https:// il browser cerca un file con quel '
                 'nome nella cartella.' % (e.riga, e.attributi["href"]) for e in quasi])
        return
    if nuova_scheda and not any(e.attributi.get("target", "").strip().lower() == "_blank" for e in esterni):
        esito(['Il link a un altro sito (riga %d) si apre nella stessa scheda: aggiungi target="_blank".'
               % esterni[0].riga])
        return
    esito([])


def uno_tra(*tag):
    """C'è almeno un elemento di uno dei tipi indicati, per esempio uno_tra("p", "ul", "ol")."""
    if any(trova(t) for t in tag):
        esito([])
    else:
        esito(["Manca il contenuto: serve almeno un elemento tra %s." % ", ".join("<%s>" % t for t in tag)])



# ------------------------------------------------------------ cartella del sito e nomi dei file

IMMAGINI = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".bmp")
ALTRI_FILE_DEL_SITO = (".html", ".htm", ".css", ".js", ".pdf", ".woff", ".woff2", ".ttf", ".otf",
                       ".mp3", ".mp4", ".ogg", ".webm")


def file_del_sito():
    """I file dentro la cartella del sito, con il percorso visto dalla cartella del sito."""
    return [dal_sito(f) for f in FILE_CONSEGNATI if not dal_sito(f).startswith("../")]


def cartella_ben_formata(css="css", img="img", js="js", pagine=None):
    """Tutto sta nella cartella del sito, ogni tipo di file nella sua cartella (anche annidata, come
    "risorse/css"), nessun file estraneo. Per non controllare un tipo si passa None (ad esempio js=None).
    Con pagine="pagine", le pagine diverse dalla principale devono stare in quella cartella."""
    problemi = []
    for f in FILE_CONSEGNATI:
        if dal_sito(f).startswith("../"):
            problemi.append("Il file %s sta fuori dalla cartella del sito." % f)
    principale = dal_sito(PAGINA_PRINCIPALE)
    for f in file_del_sito():
        estensione = posixpath.splitext(f)[1].lower()
        attesa = None
        if estensione == ".css":
            attesa = css
        elif estensione == ".js":
            attesa = js
        elif estensione in IMMAGINI:
            attesa = img
        elif estensione in (".html", ".htm") and f != principale:
            attesa = pagine
        elif estensione not in ALTRI_FILE_DEL_SITO:
            problemi.append("Il file %s non fa parte del sito: toglilo dalla cartella." % f)
            continue
        if attesa and not f.startswith(attesa.strip("/") + "/"):
            problemi.append("Il file %s va nella cartella %s." % (f, attesa.strip("/")))
    esito(problemi)


def nomi_file_corretti():
    """Nomi di file e cartelle del sito: solo lettere minuscole, numeri, - _ . (niente spazi né accenti)."""
    problemi = []
    visti = set()
    for f in file_del_sito():
        parti = f.split("/")
        for i, nome in enumerate(parti):
            percorso = "/".join(parti[:i + 1])
            if percorso in visti:
                continue
            visti.add(percorso)
            cosa = "Il file" if i == len(parti) - 1 else "La cartella"
            if " " in nome:
                problemi.append("%s «%s» ha uno spazio nel nome: usa - oppure _." % (cosa, percorso))
            elif nome != nome.lower():
                problemi.append("%s «%s» ha lettere maiuscole: usa solo minuscole." % (cosa, percorso))
            elif not re.fullmatch(r"[a-z0-9_.-]+", nome):
                problemi.append("%s «%s» ha lettere accentate o simboli: usa solo lettere senza accento, "
                                "numeri, - e _." % (cosa, percorso))
    esito(problemi)


# ------------------------------------------------------------ CSS

class FoglioDiStile:
    """Le regole di un file CSS e i problemi di scrittura trovati leggendolo."""

    def __init__(self, nome, testo):
        self.nome = nome
        self.regole = []      # dizionari: selettori, dichiarazioni [(proprietà, valore)], riga
        self.problemi = []
        self.scritte_male = []   # (proprietà, selettore) delle dichiarazioni che il browser ignora
        if testo.count("/*") > testo.count("*/"):
            self.problemi.append("%s: c'è un commento /* non chiuso con */." % nome)
        # i commenti diventano a capo, così i numeri di riga restano giusti
        testo = re.sub(r"/\*.*?(\*/|$)", lambda m: "\n" * m.group().count("\n"), testo, flags=re.S)
        self.testo = testo
        self.leggi_blocco(0, len(testo))

    def riga(self, posizione):
        return self.testo.count("\n", 0, posizione) + 1

    def chiusura(self, aperta, fine):
        """Posizione della } che chiude la { in posizione aperta, oppure None."""
        profondita = 0
        for i in range(aperta, fine):
            if self.testo[i] == "{":
                profondita += 1
            elif self.testo[i] == "}":
                profondita -= 1
                if profondita == 0:
                    return i
        return None

    def leggi_blocco(self, inizio, fine):
        i = inizio
        while i < fine:
            aperta = self.testo.find("{", i, fine)
            chiusa_sola = self.testo.find("}", i, fine)
            if chiusa_sola != -1 and (aperta == -1 or chiusa_sola < aperta):
                self.problemi.append("%s, riga %d: c'è una } in più." % (self.nome, self.riga(chiusa_sola)))
                i = chiusa_sola + 1
                continue
            if aperta == -1:
                resto = self.testo[i:fine].strip()
                # @import e @charset finiscono con ; e non hanno graffe
                resto = re.sub(r"@(import|charset)[^;]*;", "", resto).strip()
                if resto:
                    self.problemi.append("%s, riga %d: «%s» sta fuori da una regola (mancano le graffe?)."
                                         % (self.nome, self.riga(i + self.testo[i:fine].find(resto[:1])),
                                            resto[:40]))
                return
            intestazione = self.testo[i:aperta].strip()
            intestazione = re.sub(r"^(@(import|charset)[^;]*;\s*)+", "", intestazione).strip()
            chiusa = self.chiusura(aperta, fine)
            riga = self.riga(aperta)
            if chiusa is None:
                # se dopo c'è un'altra regola, l'errore lo segnala leggi_regola in modo più preciso
                if "{" not in self.testo[aperta + 1:fine]:
                    self.problemi.append("%s, riga %d: la regola «%s» non è chiusa con }."
                                         % (self.nome, riga, intestazione[:40]))
                chiusa = fine
            if intestazione.startswith(("@media", "@supports")):
                self.leggi_blocco(aperta + 1, chiusa)
            elif intestazione.startswith("@"):
                pass          # @font-face, @keyframes...: non si controllano
            elif not intestazione:
                self.problemi.append("%s, riga %d: una regola senza selettore prima della {." % (self.nome, riga))
            else:
                self.leggi_regola(intestazione, self.testo[aperta + 1:chiusa], riga)
            i = chiusa + 1

    def leggi_regola(self, intestazione, corpo, riga):
        if "{" in corpo:
            self.problemi.append("%s, riga %d: nella regola «%s» manca la } prima della regola successiva."
                                 % (self.nome, riga, intestazione[:40]))
            # si tiene solo la parte prima della riga in cui comincia la regola successiva
            corpo = corpo[:max(corpo.rfind("\n", 0, corpo.index("{")), 0)]
        dichiarazioni = []
        for pezzo in corpo.split(";"):
            if not pezzo.strip():
                continue
            if ":" not in pezzo:
                self.problemi.append("%s, regola «%s» (riga %d): «%s» non è nella forma proprietà: valore."
                                     % (self.nome, intestazione, riga, " ".join(pezzo.split())[:40]))
                continue
            proprieta, valore = pezzo.split(":", 1)
            proprieta = proprieta.strip().lower()
            valore = " ".join(valore.split())
            valida = True     # il browser ignora le dichiarazioni scritte male
            if "url(" not in valore and re.search(r"\s[a-z-]+\s*:", " " + valore):
                self.problemi.append("%s, regola «%s» (riga %d): manca il ; dopo «%s: %s»."
                                     % (self.nome, intestazione, riga, proprieta,
                                        re.split(r"\s[a-z-]+\s*:", " " + valore)[0].strip()))
                valida = False
            if not valore:
                self.problemi.append("%s, regola «%s» (riga %d): la proprietà %s non ha un valore."
                                     % (self.nome, intestazione, riga, proprieta))
                valida = False
            if valida:
                dichiarazioni.append((proprieta, valore))
            else:
                self.scritte_male.append((proprieta, intestazione))
        selettori = [normalizza_selettore(x) for x in intestazione.split(",")]
        self.regole.append({"selettori": selettori, "dichiarazioni": dichiarazioni, "riga": riga,
                            "testo_selettore": intestazione})


def normalizza_selettore(selettore):
    selettore = " ".join(selettore.split())
    return re.sub(r"\s*([>+~])\s*", r" \1 ", selettore).lower()


def fogli_della_pagina():
    """I fogli di stile collegati dalla pagina con <link rel="stylesheet"> che esistono nella consegna."""
    if PAGINA_SCELTA and PAGINA_SCELTA.lower().endswith(".css"):
        # prototipo css_con_test: il foglio è la risposta scritta nella casella
        return [FoglioDiStile(dal_sito(PAGINA_SCELTA), leggi_testo(os.path.join(CARTELLA, PAGINA_SCELTA)))]
    fogli = []
    for e in trova("link"):
        if "stylesheet" in e.attributi.get("rel", "").lower():
            indirizzo = e.attributi.get("href", "")
            if problema_indirizzo(indirizzo) is None and not indirizzo.lower().startswith(("http:", "https:")):
                percorso = risolvi(indirizzo)
                fogli.append(FoglioDiStile(dal_sito(percorso), leggi_testo(os.path.join(CARTELLA, percorso))))
    return fogli


def avviso_errori(fogli):
    """Se il CSS ha errori di scrittura, una regola può sparire: lo si dice allo studente."""
    if any(f.problemi for f in fogli):
        return ["Nel CSS ci sono errori di scrittura, che possono far sparire le regole: "
                "guarda il controllo degli errori del CSS."]
    return []


def senza_fogli():
    """Il messaggio quando non c'è un foglio di stile da leggere, con il motivo più probabile."""
    for e in trova("link"):
        indirizzo = e.attributi.get("href", "")
        if "stylesheet" in e.attributi.get("rel", "").lower():
            return ['Non riesco ad aprire il foglio di stile collegato alla riga %d: href="%s" %s.'
                    % (e.riga, indirizzo, problema_indirizzo(indirizzo) or "non si legge")]
        if indirizzo.lower().endswith(".css"):
            return ['Riga %d: il <link> al foglio di stile non ha rel="stylesheet", quindi il browser '
                    'non lo usa.' % e.riga]
    if trova("style"):
        return ["Lo stile è scritto dentro <style> nella pagina, non in un file CSS collegato."]
    return ['La pagina non collega nessun foglio di stile (manca il <link rel="stylesheet"> nel <head>).']


def css_collegato(percorso):
    """La pagina collega il foglio di stile indicato (percorso dalla cartella del sito)."""
    for e in trova("link"):
        indirizzo = e.attributi.get("href", "")
        if problema_indirizzo(indirizzo) is None and risolvi(indirizzo) == nel_sito(percorso):
            if "stylesheet" not in e.attributi.get("rel", "").lower():
                esito(['Riga %d: il <link> a %s non ha rel="stylesheet".' % (e.riga, percorso)])
            elif not any(a.tag == "head" for a in e.antenati()):
                esito(["Riga %d: il <link> al foglio di stile deve stare dentro <head>." % e.riga])
            else:
                esito([])
            return
    esito(["La pagina non collega il foglio di stile %s." % percorso] + quasi_giusti("link", "href", percorso))


def css_senza_errori():
    """Nei fogli di stile collegati non ci sono errori di scrittura (graffe, due punti, punto e virgola)."""
    fogli = fogli_della_pagina()
    if not fogli:
        esito(senza_fogli())
        return
    esito([p for foglio in fogli for p in foglio.problemi])


def css_regola(selettore, proprieta=None, valore=None):
    """Nei fogli collegati c'è una regola per il selettore; se indicate, con la proprietà e il valore."""
    fogli = fogli_della_pagina()
    if not fogli:
        esito(senza_fogli())
        return
    regola_nei_fogli(fogli, selettore, proprieta, valore)


def regola_nei_fogli(fogli, selettore, proprieta=None, valore=None):
    """Il controllo di css_regola sui fogli indicati (file collegati, oppure lo stile scritto nella pagina)."""
    cercato = normalizza_selettore(selettore)
    regole = [r for f in fogli for r in f.regole if cercato in r["selettori"]]
    if not regole:
        esito(["Nel CSS non c'è una regola per %s." % selettore] + avviso_errori(fogli))
        return
    if proprieta is None:
        esito([])
        return
    valori = [v for r in regole for p, v in r["dichiarazioni"] if p == proprieta.lower()]
    scritta_male = any(p == proprieta.lower() and normalizza_selettore(x) == cercato
                       for f in fogli for p, sel in f.scritte_male for x in sel.split(","))
    if not valori and scritta_male:
        esito(["Nella regola per %s la proprietà %s è scritta male, quindi il browser la ignora: "
               "guarda il controllo degli errori del CSS." % (selettore, proprieta)])
    elif not valori:
        esito(["La regola per %s non ha la proprietà %s." % (selettore, proprieta)] + avviso_errori(fogli))
    elif valore is not None and " ".join(valore.lower().split()) not in [v.lower() for v in valori]:
        esito(['Nella regola per %s, %s vale "%s": qui serve "%s".' % (selettore, proprieta, valori[-1], valore)])
    else:
        esito([])


def classi_nel_css(fogli):
    """Nome della classe -> riga e file della prima regola che la definisce."""
    definite = {}
    for f in fogli:
        for r in f.regole:
            for nome in re.findall(r"\.([A-Za-z_][\w-]*)", r["testo_selettore"]):
                definite.setdefault(nome, "%s, riga %d" % (f.nome, r["riga"]))
    return definite


def classe(nome):
    """La classe è usata da almeno un elemento della pagina ed è definita nel CSS collegato."""
    problemi = []
    if not any(nome in e.attributi.get("class", "").split() for e in ELEMENTI):
        problemi.append('Nessun elemento della pagina ha class="%s".' % nome)
    fogli = fogli_della_pagina()
    if not fogli:
        problemi += senza_fogli()
    elif nome not in classi_nel_css(fogli):
        problemi.append("Nel CSS non c'è una regola per la classe .%s." % nome)
        problemi += avviso_errori(fogli)
    esito(problemi)


def classi_coerenti(*pagine):
    """Ogni classe usata nelle pagine è definita nel CSS, e ogni classe del CSS è usata in una pagina:
    trova i nomi scritti in modo diverso. Senza argomenti controlla la pagina principale."""
    usate = {}
    definite = {}
    for pagina in (pagine or [dal_sito(PAGINA_PRINCIPALE)]):
        usa_pagina(pagina)
        for e in ELEMENTI:
            for nome in e.attributi.get("class", "").split():
                usate.setdefault(nome, "%s, riga %d" % (pagina, e.riga))
        definite.update(classi_nel_css(fogli_della_pagina()))
    problemi = []
    for nome, dove in usate.items():
        if nome not in definite:
            problemi.append('%s: la classe "%s" non è definita nel CSS. Controlla come l\'hai scritta, '
                            'anche maiuscole e minuscole.' % (dove, nome))
    for nome, dove in definite.items():
        if nome not in usate:
            problemi.append("%s: la classe .%s è nel CSS ma nessun elemento la usa." % (dove, nome))
    esito(problemi)


def nessuno_stile_interno():
    """Tutto lo stile sta nel file CSS: niente <style> nella pagina e niente attributi style."""
    problemi = ["Riga %d: c'è un <style> nella pagina: lo stile va nel file CSS." % e.riga for e in trova("style")]
    problemi += ['Riga %d: <%s> ha l\'attributo style: lo stile va nel file CSS.' % (e.riga, e.tag)
                 for e in ELEMENTI if "style" in e.attributi]
    esito(problemi)


# ------------------------------------------------------------ CSS nella pagina: <style> e attributo style

def fogli_interni():
    """Lo stile scritto nei <style> della pagina, letto come un foglio di stile (righe come nella pagina)."""
    fogli = []
    for e in trova("style"):
        testo_style = "".join(e.pezzi_di_testo)
        fogli.append(FoglioDiStile("<style>", "\n" * (e.riga - 1) + testo_style))
    return fogli


def senza_style():
    """Il messaggio quando la pagina non ha un <style>, con il motivo più probabile."""
    if any("style" in e.attributi for e in ELEMENTI):
        return ["Nella pagina non c'è un <style>: lo stile è scritto con l'attributo style dentro i tag."]
    if any("stylesheet" in e.attributi.get("rel", "").lower() for e in trova("link")):
        return ["Nella pagina non c'è un <style>: lo stile è in un file CSS collegato con <link>."]
    return ["Nella pagina non c'è un <style> con le regole CSS (va dentro <head>)."]


def stile_interno():
    """C'è un <style> con almeno una regola, dentro <head>."""
    elementi_style = trova("style")
    if not elementi_style:
        esito(senza_style())
        return
    problemi = ["Riga %d: il <style> deve stare dentro <head>." % e.riga
                for e in elementi_style if not any(a.tag == "head" for a in e.antenati())]
    if not problemi and not any(f.regole for f in fogli_interni()):
        problemi = ["Riga %d: il <style> è vuoto: scrivi dentro le regole CSS." % elementi_style[0].riga]
    esito(problemi)


def stile_interno_senza_errori():
    """Nello stile scritto nel <style> della pagina non ci sono errori di scrittura."""
    fogli = fogli_interni()
    if not fogli:
        esito(senza_style())
        return
    esito([p for foglio in fogli for p in foglio.problemi])


def stile_interno_regola(selettore, proprieta=None, valore=None):
    """Nel <style> della pagina c'è una regola per il selettore; se indicate, con la proprietà e il valore."""
    fogli = fogli_interni()
    if not fogli:
        esito(senza_style())
        return
    regola_nei_fogli(fogli, selettore, proprieta, valore)


def leggi_style(e):
    """Le dichiarazioni dell'attributo style di un elemento: (dichiarazioni valide, problemi, proprietà scritte male)."""
    testo_style = e.attributi.get("style", "")
    dichiarazioni, problemi, scritte_male = [], [], []
    dove = "Riga %d, attributo style di <%s>" % (e.riga, e.tag)
    if "{" in testo_style or "}" in testo_style:
        problemi.append("%s: nell'attributo style non ci vanno le graffe, solo proprietà: valore;" % dove)
        testo_style = testo_style.replace("{", " ").replace("}", " ")
    if not testo_style.strip():
        problemi.append("%s: è vuoto." % dove)
    for pezzo in testo_style.split(";"):
        if not pezzo.strip():
            continue
        if ":" not in pezzo:
            problemi.append("%s: «%s» non è nella forma proprietà: valore." % (dove, " ".join(pezzo.split())[:40]))
            continue
        proprieta, valore = pezzo.split(":", 1)
        proprieta = proprieta.strip().lower()
        valore = " ".join(valore.split())
        valida = True
        if "url(" not in valore and re.search(r"\s[a-z-]+\s*:", " " + valore):
            problemi.append("%s: manca il ; dopo «%s: %s»." % (dove, proprieta,
                                                              re.split(r"\s[a-z-]+\s*:", " " + valore)[0].strip()))
            valida = False
        if not valore:
            problemi.append("%s: la proprietà %s non ha un valore." % (dove, proprieta))
            valida = False
        if valida:
            dichiarazioni.append((proprieta, valore))
        else:
            scritte_male.append(proprieta)
    return dichiarazioni, problemi, scritte_male


def in_linea_senza_errori():
    """Gli attributi style della pagina sono scritti bene: proprietà: valore, separate da ;."""
    con_style = [e for e in ELEMENTI if "style" in e.attributi]
    if not con_style:
        esito(["Nella pagina nessun tag ha l'attributo style."])
        return
    esito([p for e in con_style for p in leggi_style(e)[1]])


def in_linea(tag, proprieta=None, valore=None):
    """Un elemento del tipo indicato ha l'attributo style; se indicate, con la proprietà e il valore."""
    elementi_tag = trova(tag)
    if not elementi_tag:
        esito(["Nella pagina non c'è nessun <%s>." % tag])
        return
    con_style = [e for e in elementi_tag if "style" in e.attributi]
    if not con_style:
        esito(["Nessun <%s> ha l'attributo style." % tag])
        return
    if proprieta is None:
        esito([])
        return
    letti = [(e, leggi_style(e)) for e in con_style]
    valori = [(e, v) for e, (dich, _, _) in letti for p, v in dich if p == proprieta.lower()]
    scritta_male = [e for e, (_, _, male) in letti if proprieta.lower() in male]
    if not valori and scritta_male:
        esito(["Riga %d: nell'attributo style di <%s> la proprietà %s è scritta male, quindi il browser "
               "la ignora: guarda il controllo degli errori." % (scritta_male[0].riga, tag, proprieta)])
    elif not valori:
        esito(["L'attributo style di <%s> non ha la proprietà %s." % (tag, proprieta)])
    elif valore is not None and " ".join(valore.lower().split()) not in [v.lower() for _, v in valori]:
        e, v = valori[-1]
        esito(['Riga %d: nell\'attributo style di <%s>, %s vale "%s": qui serve "%s".'
               % (e.riga, tag, proprieta, v, valore)])
    else:
        esito([])



# ------------------------------------------------------------ JavaScript

def togli_commenti_js(codice):
    """Il codice senza commenti (// e /* */), con gli a capo al loro posto; le stringhe restano."""
    risultato = []
    i, n = 0, len(codice)
    while i < n:
        c = codice[i]
        if c in "\"'`":
            fine = i + 1
            while fine < n and codice[fine] != c and not (c != "`" and codice[fine] == "\n"):
                fine += 2 if codice[fine] == "\\" else 1
            risultato.append(codice[i:fine + 1])
            i = fine + 1
        elif codice.startswith("//", i):
            fine = codice.find("\n", i)
            i = n if fine == -1 else fine
        elif codice.startswith("/*", i):
            fine = codice.find("*/", i + 2)
            fine = n if fine == -1 else fine + 2
            risultato.append("\n" * codice.count("\n", i, fine))
            i = fine
        else:
            risultato.append(c)
            i += 1
    return "".join(risultato)


def script_della_pagina():
    """Gli script della pagina: [(nome per i messaggi, codice, percorso del file o None, riga di partenza)]."""
    script = []
    for e in trova("script"):
        indirizzo = e.attributi.get("src")
        if indirizzo is not None:
            if problema_indirizzo(indirizzo) is None and not indirizzo.lower().startswith(("http:", "https:")):
                percorso = risolvi(indirizzo)
                script.append((dal_sito(percorso), leggi_testo(os.path.join(CARTELLA, percorso)),
                               os.path.join(CARTELLA, percorso), 1))
        elif e.testo().strip():
            codice = "".join(e.pezzi_di_testo)
            # il codice comincia sulla riga del tag <script>: i numeri di riga diventano quelli della pagina
            script.append((dal_sito(PAGINA_SCELTA), codice, None, e.riga))
    return script


def senza_script():
    for e in trova("script"):
        if "src" in e.attributi:
            return ['Non riesco ad aprire lo script collegato alla riga %d: src="%s" %s.'
                    % (e.riga, e.attributi["src"], problema_indirizzo(e.attributi["src"]) or "non si legge")]
    return ["La pagina non collega nessuno script (manca <script src=\"...\">)."]


def js_collegato(percorso):
    """La pagina collega lo script indicato (percorso dalla cartella del sito)."""
    for e in trova("script"):
        indirizzo = e.attributi.get("src", "")
        if problema_indirizzo(indirizzo) is None and risolvi(indirizzo) == nel_sito(percorso):
            if e.testo().strip():
                esito(["Riga %d: un <script> con src deve essere vuoto: il codice scritto dentro viene "
                       "ignorato." % e.riga])
            else:
                esito([])
            return
    esito(["La pagina non collega lo script %s." % percorso] + quasi_giusti("script", "src", percorso))


def js_caricato_dopo_la_pagina():
    """Gli script collegati partono dopo che la pagina è caricata: in fondo al body, oppure con defer."""
    problemi = []
    for e in trova("script"):
        if "src" not in e.attributi or "defer" in e.attributi or e.attributi.get("type") == "module":
            continue
        if any(a.tag == "head" for a in e.antenati()):
            problemi.append("Riga %d: lo script è nel <head> senza defer, quindi parte prima che la pagina sia "
                            "caricata e non trova gli elementi. Mettilo in fondo al <body> oppure aggiungi "
                            "defer." % e.riga)
    esito(problemi)


TRADUZIONI_NODE = [
    (r"missing \) after argument list", "manca una ) dopo gli argomenti della funzione"),
    (r"missing \) after condition", "manca una ) dopo la condizione"),
    (r"Unexpected end of input", "il codice finisce prima del previsto: probabilmente manca una } o una )"),
    (r"Invalid or unexpected token", "c'è un carattere non valido, oppure una stringa senza le virgolette di chiusura"),
    (r"Unexpected identifier '?([^']*)'?", r"la parola \1 non va bene in questo punto: forse manca un operatore, "
                                          r"una virgola o un punto e virgola"),
    (r"Unexpected string", "una stringa non va bene in questo punto: forse manca un + o una virgola"),
    (r"Unexpected number", "un numero non va bene in questo punto: forse manca un operatore o una virgola"),
    (r"Unexpected token '?([^']*)'?", r"il simbolo \1 non va bene in questo punto"),
    (r"Identifier '([^']*)' has already been declared", r"la variabile \1 è dichiarata due volte"),
    (r"Unexpected token", "c'è un simbolo che non va bene in questo punto"),
]


def traduci_errore(messaggio):
    for inglese, italiano in TRADUZIONI_NODE:
        if re.fullmatch(inglese, messaggio):
            return re.sub(inglese, italiano, messaggio)
    return messaggio


def trova_node():
    for comando in ("node", "nodejs", "/usr/bin/node", "/usr/local/bin/node", "/usr/bin/nodejs"):
        if shutil.which(comando) or os.path.exists(comando):
            return shutil.which(comando) or comando
    return None


def controlla_con_node(nome, codice, riga_partenza):
    """Errore di sintassi trovato da node --check: messaggio, '' se il codice è giusto, None se node non va."""
    node = trova_node()
    if not node:
        return None
    with open("__controllo__.js", "w", encoding="utf-8") as f:
        f.write(codice)
    try:
        r = subprocess.run([node, "--check", "__controllo__.js"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode == 0:
        return ""
    errore = re.search(r"^SyntaxError: (.*)$", r.stderr, re.M)
    riga = re.search(r"__controllo__\.js:(\d+)", r.stderr)
    if not errore or not riga:
        return None          # node non è partito (per esempio per il limite di memoria): si usa il ripiego
    numero = int(riga.group(1)) + riga_partenza - 1
    righe = codice.split("\n")
    testo_riga = righe[int(riga.group(1)) - 1].strip() if int(riga.group(1)) <= len(righe) else ""
    return "%s, riga %d: %s.%s (%s)" % (nome, numero, traduci_errore(errore.group(1)),
                                        " Nella riga c'è: %s" % testo_riga if testo_riga else "",
                                        "SyntaxError: " + errore.group(1))


def controlla_parentesi(nome, codice, riga_partenza):
    """Ripiego senza node: parentesi, graffe e quadre che si chiudono, stringhe chiuse sulla stessa riga."""
    coppie = {")": "(", "]": "[", "}": "{"}
    aperte = []
    riga = 1
    i, n = 0, len(codice)
    while i < n:
        c = codice[i]
        if c == "\n":
            riga += 1
        elif c in "\"'`":
            fine = i + 1
            while fine < n and codice[fine] != c and not (c != "`" and codice[fine] == "\n"):
                fine += 2 if codice[fine] == "\\" else 1
            if fine >= n or codice[fine] != c:
                return "%s, riga %d: una stringa non ha le virgolette di chiusura." % (nome, riga + riga_partenza - 1)
            riga += codice.count("\n", i, fine)
            i = fine
        elif codice.startswith("//", i):
            fine = codice.find("\n", i)
            i = n if fine == -1 else fine
            continue
        elif codice.startswith("/*", i):
            fine = codice.find("*/", i + 2)
            fine = n if fine == -1 else fine + 2
            riga += codice.count("\n", i, fine)
            i = fine
            continue
        elif c in "([{":
            aperte.append((c, riga))
        elif c in ")]}":
            if not aperte or aperte[-1][0] != coppie[c]:
                return ("%s, riga %d: la %s non chiude niente, oppure prima manca una chiusura."
                        % (nome, riga + riga_partenza - 1, c))
            aperte.pop()
        i += 1
    if aperte:
        simbolo, dove = aperte[-1]
        return "%s, riga %d: la %s aperta qui non è mai chiusa." % (nome, dove + riga_partenza - 1, simbolo)
    return ""


def js_senza_errori():
    """Gli script della pagina non hanno errori di sintassi (con node --check se c'è, altrimenti un ripiego)."""
    script = script_della_pagina()
    if not script:
        esito(senza_script())
        return
    problemi = []
    for nome, codice, _, riga_partenza in script:
        messaggio = controlla_con_node(nome, codice, riga_partenza)
        if messaggio is None:
            messaggio = controlla_parentesi(nome, codice, riga_partenza)
        elif "Unexpected end of input" in messaggio:
            # node dice solo che il codice finisce prima: le parentesi dicono dove si apre quella non chiusa
            dove = controlla_parentesi(nome, codice, riga_partenza)
            if dove:
                messaggio += " " + dove
        if messaggio:
            problemi.append(messaggio)
    esito(problemi)


def diagnosi_node():
    """Solo per il docente: dice se node funziona su Jobe (in una domanda di prova, output atteso qualsiasi)."""
    node = trova_node()
    if not node:
        print("node non trovato: js_senza_errori() usa il controllo delle parentesi")
        return
    r = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=20)
    print("node %s (%s), codice di uscita %d %s" % (r.stdout.strip(), node, r.returncode, r.stderr.strip()[:200]))


def js_funzione(nome):
    """Nel JavaScript della pagina c'è una funzione con quel nome (function, function anonima o freccia)."""
    script = script_della_pagina()
    if not script:
        esito(senza_script())
        return
    codice = "\n".join(togli_commenti_js(c) for _, c, _, _ in script)
    n = re.escape(nome)
    modelli = [r"\bfunction\s+%s\s*\(" % n,
               r"\b%s\s*=\s*(async\s+)?function\b" % n,
               r"\b%s\s*=\s*(async\s*)?(\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>" % n]
    if any(re.search(m, codice) for m in modelli):
        esito([])
        return
    simili = sorted({m.group(1) for m in re.finditer(r"\bfunction\s+([A-Za-z_$][\w$]*)", codice)
                     if m.group(1).lower() == nome.lower()})
    esito(["Nel JavaScript non c'è una funzione chiamata %s." % nome]
          + ["C'è %s: maiuscole e minuscole contano." % x for x in simili])


def js_contiene(testo, messaggio=None):
    """Il JavaScript della pagina contiene il testo indicato (senza contare i commenti).
    Con messaggio= si sceglie la frase che vede lo studente se manca."""
    script = script_della_pagina()
    if not script:
        esito(senza_script())
        return
    if any(testo in togli_commenti_js(c) for _, c, _, _ in script):
        esito([])
    else:
        esito([messaggio or "Nel JavaScript non c'è «%s»." % testo])


def id_coerenti():
    """Ogni id cercato dal JavaScript (getElementById, querySelector con #) esiste nella pagina."""
    script = script_della_pagina()
    if not script:
        esito(senza_script())
        return
    id_pagina = {e.attributi["id"] for e in ELEMENTI if "id" in e.attributi}
    problemi = []
    for nome, codice, _, riga_partenza in script:
        pulito = togli_commenti_js(codice)
        cercati = [(m.start(), m.group(1), 'getElementById("%s")' % m.group(1))
                   for m in re.finditer(r"getElementById\(\s*[\"'`]([^\"'`]+)[\"'`]\s*\)", pulito)]
        for m in re.finditer(r"querySelector(?:All)?\(\s*[\"'`]([^\"'`]+)[\"'`]\s*\)", pulito):
            for identificatore in re.findall(r"#([A-Za-z_][\w-]*)", m.group(1)):
                cercati.append((m.start(), identificatore, 'querySelector("%s")' % m.group(1)))
        for posizione, identificatore, chiamata in cercati:
            if identificatore in id_pagina:
                continue
            riga = pulito.count("\n", 0, posizione) + riga_partenza
            simili = [x for x in id_pagina if x.lower() == identificatore.lower()]
            problemi.append("%s, riga %d: %s cerca l'id %s, che nella pagina non c'è%s."
                            % (nome, riga, chiamata, identificatore,
                               " (c'è %s: maiuscole e minuscole contano)" % simili[0] if simili else ""))
    esito(problemi)


def nessuno_script_interno():
    """Tutto il JavaScript sta nei file .js: niente codice dentro <script> e niente attributi onclick, onload..."""
    problemi = ["Riga %d: c'è del codice dentro <script> nella pagina: il JavaScript va nel file .js." % e.riga
                for e in trova("script") if "src" not in e.attributi and e.testo().strip()]
    for e in ELEMENTI:
        for nome in e.attributi:
            if nome.startswith("on"):
                problemi.append("Riga %d: <%s> ha l'attributo %s: gli eventi si collegano nel file .js "
                                "(addEventListener)." % (e.riga, e.tag, nome))
    esito(problemi)



# Confronto con la soluzione: riprende il prototipo html_test_semantica del collega.
def struttura_come_soluzione(ignora=("div", "span", "br", "hr"),
                             valore_libero=("action", "method", "id", "for", "placeholder", "alt")):
    """I tag (tranne quelli in ignora) sono gli stessi della soluzione, nello stesso ordine; il testo non conta."""
    def sequenza(lettore):
        risultato = []
        for e in lettore.elementi:
            if e.tag in ignora:
                continue
            attributi = " ".join(
                '%s="%s"' % (n, "*" if n in valore_libero else v) for n, v in sorted(e.attributi.items()))
            risultato.append(("<%s %s>" % (e.tag, attributi)).replace(" >", ">"))
        return risultato
    lettore_soluzione = Lettore()
    lettore_soluzione.feed(SOLUZIONE)
    lettore_soluzione.close()
    attesa, data = sequenza(lettore_soluzione), sequenza(LETTORE)
    for i, (a, d) in enumerate(zip(attesa, data)):
        if a != d:
            esito(["Il tag numero %d della pagina è %s, ma qui ci vuole %s." % (i + 1, d, a)])
            return
    if len(data) < len(attesa):
        esito(["Dopo %s mancano altri tag: il prossimo è %s." % (data[-1] if data else "l'inizio", attesa[len(data)])])
    elif len(data) > len(attesa):
        esito(["Ci sono tag in più: dal tag %s in poi la soluzione non ne ha altri." % data[len(attesa)]])
    else:
        esito([])



# ------------------------------------------------------------ eseguire la pagina (browser simulato in Node)
# I controlli sopra leggono il codice; questi lo eseguono. Un test è un elenco di passi, uno per riga:
# prima le azioni (scrivi, clic…), poi che cosa si deve vedere (mostra…). Ogni test riapre la pagina da capo.

# DOM_FINTO è una copia di dom_finto.js: si modifica solo l'originale (facciata.py la ricopia).
DOM_FINTO = r'''
/* Il browser simulato dei controlli che eseguono lo script (scrivi, clic, mostra…: «eseguire la pagina»).
   Gira in Node, su Jobe, dove il browser non c'è: legge __pagina__.json, costruisce la pagina, esegue gli script
   nell'ordine del browser, ripete i passi del test e scrive su __esito__.json che cosa ha trovato.
   Si modifica qui: crea_prototipo.py lo copia in template.py (facciata.py). Dopo ogni modifica: python3 prove.py
   e python3 confronto_browser.py, che ripete le stesse prove in Chromium.
   Regola: quello che nel browser funziona deve funzionare anche qui; quello che nel browser non fa niente
   (un clic non collegato, style.color = "rosso") non deve fare niente anche qui.
   Mai due graffe aperte di fila, né graffa e percento, né graffa e cancelletto: nel template le leggerebbe Twig. */
"use strict";
const fs = require("fs"), vm = require("vm");
const D = JSON.parse(fs.readFileSync("__pagina__.json", "utf8"));
const TEMPO = D.tempo || 1500;
const errori = [], esiti = [];
const stato = { fase: "lettura", avvisi: [], domande: 0, ricarica: "", riscritta: false, sordi: [], timer: [], ora: 0, contaTimer: 0 };

/* ------------------------------------------------------------------ testo, entità, colori */
const pulito = s => String(s == null ? "" : s).replace(/[\s\u00a0]+/g, " ").trim();
const entita = s => s.replace(/&(#x[0-9a-f]+|#\d+|\w+);?/gi, (tutto, n) => {
  if (n[0] === "#") {
    const c = /^#x/i.test(n) ? parseInt(n.slice(2), 16) : parseInt(n.slice(1), 10);
    return c > 0 && c < 0x110000 ? String.fromCodePoint(c) : tutto;
  }
  return Object.prototype.hasOwnProperty.call(D.entita, n) ? D.entita[n] : tutto;
});
const scappa = s => s.replace(/&/g, "&amp;").replace(/\u00a0/g, "&nbsp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const COLORI = {"aliceblue":"#f0f8ff","antiquewhite":"#faebd7","aqua":"#00ffff","aquamarine":"#7fffd4","azure":"#f0ffff","beige":"#f5f5dc","bisque":"#ffe4c4","black":"#000000","blanchedalmond":"#ffebcd","blue":"#0000ff","blueviolet":"#8a2be2","brown":"#a52a2a","burlywood":"#deb887","cadetblue":"#5f9ea0","chartreuse":"#7fff00","chocolate":"#d2691e","coral":"#ff7f50","cornflowerblue":"#6495ed","cornsilk":"#fff8dc","crimson":"#dc143c","cyan":"#00ffff","darkblue":"#00008b","darkcyan":"#008b8b","darkgoldenrod":"#b8860b","darkgray":"#a9a9a9","darkgrey":"#a9a9a9","darkgreen":"#006400","darkkhaki":"#bdb76b","darkmagenta":"#8b008b","darkolivegreen":"#556b2f","darkorange":"#ff8c00","darkorchid":"#9932cc","darkred":"#8b0000","darksalmon":"#e9967a","darkseagreen":"#8fbc8f","darkslateblue":"#483d8b","darkslategray":"#2f4f4f","darkslategrey":"#2f4f4f","darkturquoise":"#00ced1","darkviolet":"#9400d3","deeppink":"#ff1493","deepskyblue":"#00bfff","dimgray":"#696969","dimgrey":"#696969","dodgerblue":"#1e90ff","firebrick":"#b22222","floralwhite":"#fffaf0","forestgreen":"#228b22","fuchsia":"#ff00ff","gainsboro":"#dcdcdc","ghostwhite":"#f8f8ff","gold":"#ffd700","goldenrod":"#daa520","gray":"#808080","grey":"#808080","green":"#008000","greenyellow":"#adff2f","honeydew":"#f0fff0","hotpink":"#ff69b4","indianred":"#cd5c5c","indigo":"#4b0082","ivory":"#fffff0","khaki":"#f0e68c","lavender":"#e6e6fa","lavenderblush":"#fff0f5","lawngreen":"#7cfc00","lemonchiffon":"#fffacd","lightblue":"#add8e6","lightcoral":"#f08080","lightcyan":"#e0ffff","lightgoldenrodyellow":"#fafad2","lightgreen":"#90ee90","lightgray":"#d3d3d3","lightgrey":"#d3d3d3","lightpink":"#ffb6c1","lightsalmon":"#ffa07a","lightseagreen":"#20b2aa","lightskyblue":"#87cefa","lightslategray":"#778899","lightslategrey":"#778899","lightsteelblue":"#b0c4de","lightyellow":"#ffffe0","lime":"#00ff00","limegreen":"#32cd32","linen":"#faf0e6","magenta":"#ff00ff","maroon":"#800000","mediumaquamarine":"#66cdaa","mediumblue":"#0000cd","mediumorchid":"#ba55d3","mediumpurple":"#9370db","mediumseagreen":"#3cb371","mediumslateblue":"#7b68ee","mediumspringgreen":"#00fa9a","mediumturquoise":"#48d1cc","mediumvioletred":"#c71585","midnightblue":"#191970","mintcream":"#f5fffa","mistyrose":"#ffe4e1","moccasin":"#ffe4b5","navajowhite":"#ffdead","navy":"#000080","oldlace":"#fdf5e6","olive":"#808000","olivedrab":"#6b8e23","orange":"#ffa500","orangered":"#ff4500","orchid":"#da70d6","palegoldenrod":"#eee8aa","palegreen":"#98fb98","paleturquoise":"#afeeee","palevioletred":"#db7093","papayawhip":"#ffefd5","peachpuff":"#ffdab9","peru":"#cd853f","pink":"#ffc0cb","plum":"#dda0dd","powderblue":"#b0e0e6","purple":"#800080","rebeccapurple":"#663399","red":"#ff0000","rosybrown":"#bc8f8f","royalblue":"#4169e1","saddlebrown":"#8b4513","salmon":"#fa8072","sandybrown":"#f4a460","seagreen":"#2e8b57","seashell":"#fff5ee","sienna":"#a0522d","silver":"#c0c0c0","skyblue":"#87ceeb","slateblue":"#6a5acd","slategray":"#708090","slategrey":"#708090","snow":"#fffafa","springgreen":"#00ff7f","steelblue":"#4682b4","tan":"#d2b48c","teal":"#008080","thistle":"#d8bfd8","tomato":"#ff6347","turquoise":"#40e0d0","violet":"#ee82ee","wheat":"#f5deb3","white":"#ffffff","whitesmoke":"#f5f5f5","yellow":"#ffff00","yellowgreen":"#9acd32"};
function rgb(v) {
  v = String(v).trim().toLowerCase();
  if (v === "transparent") return "0,0,0,0";
  if (Object.prototype.hasOwnProperty.call(COLORI, v)) v = COLORI[v];
  let m = /^#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/.exec(v);
  if (m) {
    let h = m[1];
    if (h.length < 6) h = h.replace(/./g, "$&$&");
    const n = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
    return n.join(",") + (h.length === 8 && h.slice(6) !== "ff" ? "," + parseInt(h.slice(6), 16) / 255 : "");
  }
  m = /^rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)(?:[\s,/]+([\d.]+))?\s*\)$/.exec(v);
  return m ? [m[1], m[2], m[3]].map(x => Math.min(255, +x)).join(",") + (m[4] && +m[4] !== 1 ? "," + +m[4] : "") : null;
}

/* ------------------------------------------------------------------ stile */
const cammello = p => p.replace(/-([a-z])/g, (_, c) => c.toUpperCase());
const trattini = p => p === "cssFloat" ? "float" : p.replace(/[A-Z]/g, c => "-" + c.toLowerCase());
const CON_UNITA = /^(width|height|(min|max)-(width|height)|font-size|(margin|padding)(-(top|right|bottom|left))?|top|right|bottom|left|border(-(top|right|bottom|left))?-width|border-radius|gap|letter-spacing|text-indent)$/;
/* il browser ignora i valori sbagliati: un colore che non esiste, una misura senza unità */
function valido(p, v) {
  if (/^(inherit|initial|unset|revert)$/.test(v) || /^(var|calc|min|max|clamp)\(/.test(v)) return true;
  if (/^(color|background-color|border(-\w+)?-color)$/.test(p)) return rgb(v) !== null || v === "currentcolor" || /^(hsla?|hwb|lab|lch|oklch|oklab|color|color-mix)\(/.test(v);
  if (CON_UNITA.test(p)) return !/^[+-]?[\d.]+$/.test(v) || +v === 0;
  if (p === "display") return /^(none|block|inline|inline-block|flex|inline-flex|grid|inline-grid|table|table-row|table-cell|list-item|contents|flow-root)$/.test(v);
  if (p === "visibility") return /^(visible|hidden|collapse)$/.test(v);
  return true;
}
function leggiStile(testo) {
  const m = new Map();
  for (const d of String(testo || "").split(/;(?![^(]*\))/)) {
    const i = d.indexOf(":");
    if (i > 0) mettiStile(m, d.slice(0, i).trim().toLowerCase(), d.slice(i + 1).replace(/!\s*important/i, "").trim());
  }
  return m;
}
function mettiStile(m, p, v) {
  v = String(v == null ? "" : v).trim();
  if (v === "") { m.delete(p); return; }
  const basso = /url\(|["']/.test(v) ? v : v.toLowerCase();
  if (valido(p, basso)) { m.delete(p); m.set(p, basso); }
}
function stileDi(el) {
  const m = el._stile;
  const metodi = {
    setProperty(p, v) { mettiStile(m, String(p).toLowerCase(), v); }, getPropertyValue(p) { return m.get(p) || ""; },
    removeProperty(p) { const v = m.get(p) || ""; m.delete(p); return v; }
  };
  return new Proxy(metodi, {
    get(t, p) {
      if (typeof p !== "string" || p in t) return t[p];
      if (p === "cssText") return [...m].map(x => x[0] + ": " + x[1] + ";").join(" ");
      if (p === "length") return m.size;
      return leggiDaMappa(m, trattini(p));
    },
    set(t, p, v) {
      if (p === "cssText") { m.clear(); for (const [k, x] of leggiStile(v)) m.set(k, x); }
      else mettiStile(m, trattini(String(p)), v);
      return true;
    }
  });
}
/* background: yellow vale anche come background-color, e viceversa in lettura */
function leggiDaMappa(m, p) {
  if (p === "background-color" && m.has("background")) {
    const chiavi = [...m.keys()];
    if (chiavi.indexOf("background") > chiavi.indexOf("background-color")) return m.get("background").split(/\s+/).find(x => rgb(x) !== null) || "";
  }
  if (p === "background" && !m.has("background") && m.has("background-color")) return m.get("background-color");
  return m.get(p) || "";
}
const IN_LINEA = /^(a|abbr|b|button|code|em|i|img|input|label|mark|q|s|select|small|span|strong|sub|sup|textarea|u)$/;
const EREDITA = /^(color|font.*|text-align|visibility|line-height|cursor|list-style.*)$/;
function calcolato(el, p) {
  const proprio = leggiDaMappa(el._stile, p);
  if (proprio) return proprio;
  let meglio = null;
  D.css.forEach((r, i) => {
    const m = leggiDaMappa(new Map(r.dichiarazioni.filter(d => valido(d[0], d[1].toLowerCase()))), p);
    if (!m) return;
    let sel; try { sel = leggiSelettore(r.selettore); } catch (e) { return; }
    for (const uno of sel) if (corrisponde(el, uno)) {
      const forza = peso(uno) * 10000 + i;
      if (!meglio || forza >= meglio[0]) meglio = [forza, m];
    }
  });
  if (meglio) return meglio[1].replace(/\s*!important/i, "");
  if (p === "display") {
    if (el.hasAttribute("hidden") || el.localName === "dialog" && !el.open || /^(script|style|head|title|meta|link)$/.test(el.localName)) return "none";
    return el.localName === "li" ? "list-item" : IN_LINEA.test(el.localName) ? (/^(button|input|select|textarea)$/.test(el.localName) ? "inline-block" : "inline") : "block";
  }
  const campo = /^(button|input|select|textarea)$/.test(el.localName);
  if (campo && el.disabled && p === "color") return "rgba(16,16,16,0.3)";
  if (campo && el.disabled && p === "background-color" && el.type !== "checkbox" && el.type !== "radio") return "rgba(239,239,239,0.3)";
  if (el.localName === "dialog" && p === "background-color") return "white";
  if (campo && p === "background-color" && !/^(checkbox|radio|range)$/.test(el.type)) return el.localName === "button" || /^(button|submit|reset)$/.test(el.type) || el.localName === "select" ? "#efefef" : "white";
  if (campo && p === "color") return "black";
  if (p === "color" && el.localName === "a" && el.hasAttribute("href")) return "#0000ee";
  if (EREDITA.test(p) && el.parentElement) return calcolato(el.parentElement, p);
  return { visibility: "visible", color: "#000000", "background-color": "transparent", opacity: "1" }[p] || "";
}
function nascosto(el) {
  if (calcolato(el, "visibility") === "hidden") return true;
  for (let e = el; e; e = e.parentElement) if (calcolato(e, "display") === "none") return true;
  return !document.contains(el);
}

/* ------------------------------------------------------------------ selettori */
class ErroreSelettore extends Error {}
function leggiSelettore(testo) {
  return dividi(String(testo), ",").map(uno => {
    const pezzi = [];
    let s = uno.trim(), legame = " ";
    if (!s) throw new ErroreSelettore("'" + testo + "' is not a valid selector.");
    while (s) {
      const c = { tag: null, prove: [], forza: 0 };
      let m, letto = false;
      while (s) {
        if (!letto && (m = /^(\*|[a-z][\w-]*)/i.exec(s))) { if (m[1] !== "*") { c.tag = m[1].toLowerCase(); c.forza += 1; } }
        else if ((m = /^#([\w\u00a0-\uffff-]+)/.exec(s))) { const v = m[1]; c.prove.push(e => e.id === v); c.forza += 100; }
        else if ((m = /^\.([\w\u00a0-\uffff-]+)/.exec(s))) { const v = m[1]; c.prove.push(e => e.classList.contains(v)); c.forza += 10; }
        else if ((m = /^\[\s*([\w-]+)\s*(?:([~|^$*]?=)\s*("[^"]*"|'[^']*'|[\w-]+)\s*)?\]/.exec(s))) {
          const n = m[1].toLowerCase(), op = m[2], v = m[3] ? m[3].replace(/^["']|["']$/g, "") : "";
          c.prove.push(e => {
            const a = e.getAttribute(n);
            if (a === null) return false;
            return !op || (op === "=" ? a === v : op === "^=" ? a.startsWith(v) : op === "$=" ? a.endsWith(v) : op === "*=" ? a.includes(v) : a.split(/\s+/).includes(v));
          });
          c.forza += 10;
        } else if ((m = /^::?([\w-]+)(?:\(((?:[^()]|\([^()]*\))*)\))?/.exec(s))) { c.prove.push(pseudo(m[1], m[2])); c.forza += 10; }
        else break;
        letto = true; s = s.slice(m[0].length);
      }
      if (!letto) throw new ErroreSelettore("'" + testo + "' is not a valid selector.");
      pezzi.push([legame, c]);
      const l = /^\s*([>+~])\s*|^\s+/.exec(s);
      if (!l) { if (s) throw new ErroreSelettore("'" + testo + "' is not a valid selector."); break; }
      legame = l[1] || " "; s = s.slice(l[0].length);
      if (!s && l[1]) throw new ErroreSelettore("'" + testo + "' is not a valid selector.");
    }
    return pezzi;
  });
}
function dividi(s, sep) {
  const v = [""]; let dentro = 0;
  for (const c of s) { if ("([".includes(c)) dentro++; if (")]".includes(c)) dentro--; if (c === sep && !dentro) v.push(""); else v[v.length - 1] += c; }
  return v;
}
function pseudo(nome, arg) {
  const posto = e => fratelli(e).indexOf(e) + 1, fratelli = e => e.parentNode ? [...e.parentNode.children] : [e];
  switch (nome) {
    case "first-child": return e => posto(e) === 1;
    case "last-child": return e => posto(e) === fratelli(e).length;
    case "only-child": return e => fratelli(e).length === 1;
    case "first-of-type": return e => fratelli(e).filter(x => x.localName === e.localName)[0] === e;
    case "last-of-type": return e => fratelli(e).filter(x => x.localName === e.localName).pop() === e;
    case "nth-child": case "nth-of-type": {
      const t = arg.trim().replace(/^odd$/, "2n+1").replace(/^even$/, "2n").replace(/\s+/g, ""), m = /^([+-]?\d*)n([+-]\d+)?$/.exec(t);
      const a = m ? (/^[+-]?$/.test(m[1]) ? +(m[1] + "1") : +m[1]) : 0, b = m ? +(m[2] || 0) : +t;
      return e => {
        const i = nome === "nth-child" ? posto(e) : fratelli(e).filter(x => x.localName === e.localName).indexOf(e) + 1;
        return a ? (i - b) / a >= 0 && (i - b) % a === 0 : i === b;
      };
    }
    case "checked": return e => !!e.checked || (e.localName === "option" && e.selected);
    case "disabled": return e => e.disabled === true;
    case "enabled": return e => /^(button|input|select|textarea)$/.test(e.localName) && !e.disabled;
    case "empty": return e => !e.childNodes.length;
    case "root": return e => e.localName === "html";
    case "not": { const s = leggiSelettore(arg); return e => !s.some(x => corrisponde(e, x)); }
    case "is": case "where": { const s = leggiSelettore(arg); return e => s.some(x => corrisponde(e, x)); }
    default: return () => false;             // :hover, ::before…: qui non succedono mai
  }
}
const provaPezzo = (e, c) => (!c.tag || c.tag === e.localName) && c.prove.every(f => f(e));
function corrisponde(el, pezzi, i = pezzi.length - 1) {
  if (!provaPezzo(el, pezzi[i][1])) return false;
  if (i === 0) return true;
  const l = pezzi[i][0];
  if (l === ">") return !!el.parentElement && corrisponde(el.parentElement, pezzi, i - 1);
  if (l === "+") return !!el.previousElementSibling && corrisponde(el.previousElementSibling, pezzi, i - 1);
  if (l === "~") { for (let e = el.previousElementSibling; e; e = e.previousElementSibling) if (corrisponde(e, pezzi, i - 1)) return true; return false; }
  for (let e = el.parentElement; e; e = e.parentElement) if (corrisponde(e, pezzi, i - 1)) return true;
  return false;
}
const peso = pezzi => pezzi.reduce((s, p) => s + p[1].forza, 0);

/* ------------------------------------------------------------------ nodi */
/* gli elenchi del DOM non sono array: NodeList ha forEach, HTMLCollection no, nessuno dei due ha map o filter */
class HTMLCollection {
  constructor(v) { v.forEach((e, i) => { this[i] = e; }); Object.defineProperty(this, "length", { value: v.length }); }
  item(i) { return this[i] || null; }
  namedItem(n) { return [...this].find(e => e.id === n || e.getAttribute("name") === n) || null; }
  [Symbol.iterator]() { let i = 0; return { next: () => i < this.length ? { value: this[i++], done: false } : { value: undefined, done: true } }; }
}
class NodeList extends HTMLCollection {
  forEach(f, io) { [...this].forEach((e, i) => f.call(io, e, i, this)); }
  entries() { return [...this].entries(); }
  keys() { return [...this].keys(); }
  values() { return [...this].values(); }
}
delete NodeList.prototype.namedItem;

const nascondi = (o, campi) => { for (const k in campi) Object.defineProperty(o, k, { value: campi[k], writable: true, configurable: true, enumerable: false }); };
class EventTarget {
  constructor() { nascondi(this, { _ascolta: {}, _su: {} }); }
  addEventListener(tipo, f, opz) {
    if (f != null && typeof f !== "function" && typeof f !== "object") throw new TypeError("Failed to execute 'addEventListener' on 'EventTarget': parameter 2 is not of type 'Object'.");
    if (f == null) { stato.sordi.push([this, tipo]); return; }
    const l = this._ascolta[tipo] = this._ascolta[tipo] || [], cattura = opz === true || !!(opz && opz.capture);
    if (!l.some(x => x.f === f && x.cattura === cattura)) l.push({ f, cattura, unaVolta: !!(opz && opz.once) });
  }
  removeEventListener(tipo, f) { this._ascolta[tipo] = (this._ascolta[tipo] || []).filter(x => x.f !== f); }
  dispatchEvent(ev) { return lancia(this, ev); }
}
class Event {
  constructor(tipo, opz) {
    opz = opz || {};
    Object.assign(this, opz);
    this.type = String(tipo); this.bubbles = !!opz.bubbles; this.cancelable = !!opz.cancelable;
    this.defaultPrevented = false; this.target = null; this.currentTarget = null; this.timeStamp = stato.ora;
    nascondi(this, { _ferma: false, _fermaSubito: false });
  }
  preventDefault() { if (this.cancelable) this.defaultPrevented = true; }
  stopPropagation() { this._ferma = true; }
  stopImmediatePropagation() { this._ferma = this._fermaSubito = true; }
}
class CustomEvent extends Event { constructor(t, o) { super(t, o); this.detail = o && o.detail !== undefined ? o.detail : null; } }
function lancia(dove, ev) {
  const via = [];
  ev.target = dove;
  for (let n = dove; n; n = n.parentNode) via.push(n);
  if (via[via.length - 1] === document && dove !== document || dove === document) via.push(finestra);
  const chiama = (n, cattura) => {
    ev.currentTarget = n === finestra ? globale : n;
    const io = ev.currentTarget;
    const lista = (n._ascolta[ev.type] || []).filter(x => x.cattura === cattura);
    if (!cattura) {
      const f = n === finestra ? globale["on" + ev.type] : n._su[ev.type];
      if (typeof f === "function") lista.unshift({ f, su: true });
    }
    for (const x of lista) {
      if (ev._fermaSubito) return;
      if (x.unaVolta) n._ascolta[ev.type] = n._ascolta[ev.type].filter(y => y !== x);
      stato.sentito = true;
      const primaEvento = ambiente.event;
      Object.defineProperty(ambiente, "event", { value: ev, writable: true, configurable: true, enumerable: false });
      protetto(() => {
        const r = typeof x.f === "function" ? x.f.call(io, ev) : x.f.handleEvent(ev);
        if (x.su && r === false) ev.preventDefault();
      });
      ambiente.event = primaEvento;
    }
  };
  for (let i = via.length - 1; i > 0 && !ev._ferma; i--) chiama(via[i], true);
  if (!ev._ferma) { chiama(dove, true); if (!ev._fermaSubito) chiama(dove, false); }
  for (let i = 1; ev.bubbles && i < via.length && !ev._ferma; i++) chiama(via[i], false);
  return !ev.defaultPrevented;
}

class Node extends EventTarget {
  constructor() { super(); nascondi(this, { parentNode: null, _figli: [] }); }
  get childNodes() { return new NodeList(this._figli); }
  get children() { return new HTMLCollection(this._figli.filter(x => x instanceof Element)); }
  get childElementCount() { return this.children.length; }
  get firstChild() { return this._figli[0] || null; }
  get lastChild() { return this._figli[this._figli.length - 1] || null; }
  get firstElementChild() { return this.children[0] || null; }
  get lastElementChild() { const c = this.children; return c[c.length - 1] || null; }
  get parentElement() { return this.parentNode instanceof Element ? this.parentNode : null; }
  get ownerDocument() { return document; }
  get isConnected() { return document.contains(this); }
  _vicino(passo, soloElementi) {
    if (!this.parentNode) return null;
    const f = this.parentNode._figli;
    for (let i = f.indexOf(this) + passo; i >= 0 && i < f.length; i += passo) if (!soloElementi || f[i] instanceof Element) return f[i];
    return null;
  }
  get nextSibling() { return this._vicino(1); }
  get previousSibling() { return this._vicino(-1); }
  get nextElementSibling() { return this._vicino(1, true); }
  get previousElementSibling() { return this._vicino(-1, true); }
  hasChildNodes() { return this._figli.length > 0; }
  contains(n) { for (; n; n = n.parentNode) if (n === this) return true; return false; }
  _metti(nodi, posto) {
    for (let n of nodi) {
      if (!(n instanceof Node)) n = new Text(String(n));
      if (n.contains(this)) throw new Error("Failed to execute 'appendChild' on 'Node': The new child element contains the parent.");
      if (n instanceof DocumentFragment) { const v = n._figli.slice(); this._metti(v, posto); posto += v.length; continue; }
      if (n.parentNode) { const p = n.parentNode._figli, i = p.indexOf(n); p.splice(i, 1); if (n.parentNode === this && i < posto) posto--; }
      this._figli.splice(posto++, 0, n); n.parentNode = this;
    }
  }
  appendChild(n) {
    if (!(n instanceof Node)) throw new TypeError("Failed to execute 'appendChild' on 'Node': parameter 1 is not of type 'Node'.");
    this._metti([n], this._figli.length); return n;
  }
  insertBefore(n, prima) {
    if (!(n instanceof Node)) throw new TypeError("Failed to execute 'insertBefore' on 'Node': parameter 1 is not of type 'Node'.");
    this._metti([n], prima ? this._figli.indexOf(prima) : this._figli.length); return n;
  }
  append(...v) { this._metti(v, this._figli.length); }
  prepend(...v) { this._metti(v, 0); }
  before(...v) { this.parentNode._metti(v, this.parentNode._figli.indexOf(this)); }
  after(...v) { this.parentNode._metti(v, this.parentNode._figli.indexOf(this) + 1); }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  removeChild(n) {
    const i = this._figli.indexOf(n);
    if (!(n instanceof Node)) throw new TypeError("Failed to execute 'removeChild' on 'Node': parameter 1 is not of type 'Node'.");
    if (i < 0) throw new Error("Failed to execute 'removeChild' on 'Node': The node to be removed is not a child of this node.");
    this._figli.splice(i, 1); n.parentNode = null; return n;
  }
  replaceChild(nuovo, vecchio) { this.insertBefore(nuovo, vecchio); return this.removeChild(vecchio); }
  replaceWith(...v) { this.before(...v); this.remove(); }
  replaceChildren(...v) { this._svuota(); this.append(...v); }
  _svuota() { for (const n of this._figli) n.parentNode = null; this._figli.length = 0; }
  get textContent() { return this._figli.map(n => n instanceof Comment ? "" : n.textContent).join(""); }
  set textContent(v) { this._svuota(); if (v != null && String(v) !== "") this._metti([new Text(String(v))], 0); }
  get nodeValue() { return null; }
  cloneNode(tutto) {
    const c = this._copia();
    if (tutto) for (const n of this._figli) c._metti([n.cloneNode(true)], c._figli.length);
    return c;
  }
  _tutti() { const v = []; for (const n of this._figli) if (n instanceof Element) v.push(n, ...n._tutti()); return v; }
  querySelectorAll(s) { const sel = leggiSelettore(s); return new NodeList(this._tutti().filter(e => sel.some(x => corrisponde(e, x)))); }
  querySelector(s) { const sel = leggiSelettore(s); return this._tutti().find(e => sel.some(x => corrisponde(e, x))) || null; }
  getElementsByTagName(t) { t = String(t).toLowerCase(); return new HTMLCollection(this._tutti().filter(e => t === "*" || e.localName === t)); }
  getElementsByClassName(c) { const v = String(c).split(/\s+/).filter(Boolean); return new HTMLCollection(v.length ? this._tutti().filter(e => v.every(x => e.classList.contains(x))) : []); }
}
class Text extends Node {
  constructor(t) { super(); nascondi(this, { data: String(t) }); }
  get nodeType() { return 3; } get nodeName() { return "#text"; }
  get textContent() { return this.data; } set textContent(v) { this.data = String(v); }
  get nodeValue() { return this.data; } set nodeValue(v) { this.data = String(v); }
  _copia() { return new Text(this.data); }
}
class Comment extends Text { get nodeType() { return 8; } get nodeName() { return "#comment"; } _copia() { return new Comment(this.data); } }
class DocumentFragment extends Node { get nodeType() { return 11; } _copia() { return new DocumentFragment(); } }

const VUOTI = /^(area|base|br|col|embed|hr|img|input|link|meta|param|source|track|wbr)$/;
const EVENTI = ["click", "dblclick", "input", "change", "submit", "reset", "keydown", "keyup", "keypress", "mouseover", "mouseout", "mouseenter",
  "mouseleave", "mousedown", "mouseup", "mousemove", "focus", "blur", "load", "error", "contextmenu", "invalid", "select", "scroll", "toggle"];
class Element extends Node {
  constructor(tag) {
    super();
    nascondi(this, { localName: tag, _attr: new Map(), _stile: new Map(), _valore: null, _spuntato: null, _scelta: null, _libero: undefined, _riga: 1 });
  }
  get nodeType() { return 1; }
  get tagName() { return this.localName.toUpperCase(); }
  get nodeName() { return this.tagName; }
  _copia() { const c = new Element(this.localName); for (const [k, v] of this._attr) c.setAttribute(k, v); c._valore = this._valore; c._spuntato = this._spuntato; return c; }
  getAttribute(n) {
    n = String(n).toLowerCase();
    if (n === "style" && this._stile.size) return this.style.cssText;
    return this._attr.has(n) ? this._attr.get(n) : null;
  }
  setAttribute(n, v) {
    n = String(n).toLowerCase(); v = String(v);
    this._attr.set(n, v);
    if (n === "style") { this._stile.clear(); for (const [k, x] of leggiStile(v)) this._stile.set(k, x); }
    else if (n === "id") nomeGlobale(v);
    else if (n.startsWith("on") && EVENTI.includes(n.slice(2))) this._su[n.slice(2)] = daAttributo(n, v);
  }
  removeAttribute(n) { n = String(n).toLowerCase(); this._attr.delete(n); if (n === "style") this._stile.clear(); if (n.startsWith("on")) delete this._su[n.slice(2)]; }
  hasAttribute(n) { return this._attr.has(String(n).toLowerCase()); }
  toggleAttribute(n, si) { const c = si === undefined ? !this.hasAttribute(n) : si; if (c) this.setAttribute(n, this.getAttribute(n) || ""); else this.removeAttribute(n); return c; }
  getAttributeNames() { return [...this._attr.keys()]; }
  get id() { return this.getAttribute("id") || ""; } set id(v) { this.setAttribute("id", v); }
  get className() { return this.getAttribute("class") || ""; } set className(v) { this.setAttribute("class", v); }
  get htmlFor() { return this.getAttribute("for") || ""; } set htmlFor(v) { this.setAttribute("for", v); }
  get classList() {
    const el = this, leggi = () => el.className.split(/\s+/).filter(Boolean);
    const scrivi = v => el.setAttribute("class", [...new Set(v)].join(" "));
    const prova = c => { if (c === "" || /\s/.test(c)) throw new Error("Failed to execute on 'DOMTokenList': The token provided ('" + c + "') must not be empty or contain spaces."); return String(c); };
    return {
      add(...c) { scrivi(leggi().concat(c.map(prova))); }, remove(...c) { c.map(prova); if (leggi().some(x => c.includes(x))) scrivi(leggi().filter(x => !c.includes(x))); },
      contains(c) { return leggi().includes(String(c)); },
      toggle(c, si) { prova(c); const v = si === undefined ? !leggi().includes(c) : !!si; if (v) this.add(c); else this.remove(c); return v; },
      replace(a, b) { const v = leggi(), i = v.indexOf(a); if (i < 0) return false; v[i] = b; scrivi(v); return true; },
      item(i) { return leggi()[i] || null; }, forEach(f) { leggi().forEach(f); }, entries: () => leggi().entries(), keys: () => leggi().keys(), values: () => leggi().values(), get length() { return leggi().length; }, get value() { return el.className; },
      toString() { return el.className; }, [Symbol.iterator]() { return leggi()[Symbol.iterator](); }
    };
  }
  get style() { return stileDi(this); } set style(v) { this.setAttribute("style", v); }
  get dataset() {
    const el = this;
    return new Proxy({}, {
      get: (_, p) => typeof p === "string" && el.hasAttribute("data-" + trattini(p)) ? el.getAttribute("data-" + trattini(p)) : undefined,
      set: (_, p, v) => { el.setAttribute("data-" + trattini(p), v); return true; }, deleteProperty: (_, p) => { el.removeAttribute("data-" + trattini(p)); return true; },
      has: (_, p) => el.hasAttribute("data-" + trattini(String(p)))
    });
  }
  get innerHTML() { return /^(script|style)$/.test(this.localName) ? this.textContent : this._figli.map(inHTML).join(""); }
  set innerHTML(v) { this._svuota(); leggiHTML(v == null ? "" : String(v), this); }
  get outerHTML() { return inHTML(this); }
  set outerHTML(v) { const f = new DocumentFragment(); leggiHTML(String(v), f); this.replaceWith(f); }
  get innerText() { return testoVisibile(this, "\n"); }
  set innerText(v) { this._svuota(); String(v == null ? "" : v).split("\n").forEach((r, i) => { if (i) this.append(new Element("br")); if (r) this.append(r); }); }
  insertAdjacentHTML(dove, h) { const f = new DocumentFragment(); leggiHTML(String(h), f); this._accanto(dove, f); }
  insertAdjacentText(dove, t) { this._accanto(dove, new Text(t)); }
  insertAdjacentElement(dove, e) { this._accanto(dove, e); return e; }
  _accanto(dove, n) {
    switch (String(dove).toLowerCase()) {
      case "beforebegin": this.before(n); break; case "afterbegin": this.prepend(n); break;
      case "beforeend": this.append(n); break; case "afterend": this.after(n); break;
      default: throw new Error("Failed to execute 'insertAdjacentHTML' on 'Element': The value provided ('" + dove + "') is not one of 'beforebegin', 'afterbegin', 'beforeend', or 'afterend'.");
    }
  }
  matches(s) { return leggiSelettore(s).some(x => corrisponde(this, x)); }
  closest(s) { const sel = leggiSelettore(s); for (let e = this; e; e = e.parentElement) if (sel.some(x => corrisponde(e, x))) return e; return null; }

  /* ------ campi dei moduli */
  get type() { const t = (this.getAttribute("type") || "").toLowerCase(); return this.localName === "button" ? (/^(button|reset)$/.test(t) ? t : "submit") : this.localName === "input" ? t || "text" : this.localName === "select" ? "select-one" : this.localName === "textarea" ? "textarea" : t; }
  set type(v) { this.setAttribute("type", v); }
  _sana(v) {
    v = String(v == null ? "" : v);
    if (this.localName !== "input") return v;
    if (this.type === "number") return /^\s*-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?\s*$/i.test(v) && !/\.$/.test(v.trim()) ? v.trim() : "";
    if (this.type === "range") {
      const min = +(this.getAttribute("min") || 0), max = +(this.getAttribute("max") || 100);
      return String(Math.max(min, Math.min(max, v === "" || isNaN(v) ? min + (max - min) / 2 : +v)));
    }
    if (this.type === "date") return /^\d{4}-\d\d-\d\d$/.test(v) ? v : "";
    if (this.type === "color") return /^#[0-9a-f]{6}$/i.test(v) ? v.toLowerCase() : "#000000";
    return v.replace(/[\r\n]/g, "");
  }
  get value() {
    if (/^(input|textarea|select)$/.test(this.localName)) { if (stato.fase === "passi") this._lettoDopo = true; else nascondi(this, { _lettoPrima: true }); }
    return this._leggiValore();
  }
  _leggiValore() {
    switch (this.localName) {
      case "input":
        if (/^(checkbox|radio)$/.test(this.type)) return this.hasAttribute("value") ? this.getAttribute("value") : "on";
        return this._sana(this._valore !== null ? this._valore : this.getAttribute("value"));
      case "textarea": return this._valore !== null ? this._valore : this.textContent.replace(/^\n/, "");
      case "select": { const o = this.selectedOptions[0]; return o ? o.value : ""; }
      case "option": return this.hasAttribute("value") ? this.getAttribute("value") : pulito(this.textContent);
      case "button": case "param": case "data": return this.getAttribute("value") || "";
      default: return this._libero;            // un paragrafo non ha value: è una proprietà qualsiasi
    }
  }
  set value(v) {
    switch (this.localName) {
      case "input": if (/^(checkbox|radio|submit|button|reset|hidden)$/.test(this.type)) this.setAttribute("value", v); else this._valore = this._sana(v); break;
      case "textarea": this._valore = String(v == null ? "" : v); break;
      case "select": this._scelta = [...this.options].find(o => o.value === String(v)) || false; break;
      case "option": case "button": case "param": case "data": this.setAttribute("value", v); break;
      default: this._libero = v;
    }
  }
  get valueAsNumber() { const v = this._leggiValore(); return v === "" ? NaN : +v; }
  set valueAsNumber(v) { this.value = v; }
  get defaultValue() { return this.getAttribute("value") || ""; }
  get options() { return this.localName === "select" ? new HTMLCollection(this._tutti().filter(e => e.localName === "option")) : undefined; }
  get selectedOptions() {
    const o = [...this.options], c = this._scelta;
    if (c === false) return [];
    if (c && o.includes(c)) return [c];
    const p = o.filter(x => x.hasAttribute("selected")).pop() || o.find(x => !x.hasAttribute("disabled"));
    return p ? [p] : [];
  }
  get selectedIndex() { return this.localName === "select" ? [...this.options].indexOf(this.selectedOptions[0]) : undefined; }
  set selectedIndex(i) { this._scelta = this.options[i] || false; }
  get selected() { const s = this.closest("select"); return s ? s.selectedOptions[0] === this : this.hasAttribute("selected"); }
  set selected(v) { const s = this.closest("select"); if (s && v) s._scelta = this; }
  add(o) { this.append(o); }
  get checked() { return this.localName === "input" ? (this._spuntato !== null ? this._spuntato : this.hasAttribute("checked")) : this._spuntato === null ? undefined : this._spuntato; }
  set checked(v) {
    if (stato.fase !== "passi") nascondi(this, { _lettoPrima: false });
    if (v && this.type === "radio") for (const r of gruppo(this)) r._spuntato = false;
    this._spuntato = this.localName === "input" ? !!v : v;
  }
  get form() { return this.closest("form"); }
  get elements() { return new HTMLCollection(this._tutti().filter(e => /^(input|select|textarea|button)$/.test(e.localName))); }
  get labels() { return new NodeList(document._tutti().filter(e => e.localName === "label" && (e.htmlFor === this.id && this.id || e.contains(this)))); }
  checkValidity() { return !campoNonValido(this); }
  reportValidity() { return this.checkValidity(); }
  setCustomValidity(t) { nascondi(this, { _personale: String(t) }); }
  reset() {
    if (!lancia(this, new Event("reset", { bubbles: true, cancelable: true }))) return;
    for (const e of this.elements) { e._valore = null; e._spuntato = null; e._scelta = null; }
  }
  submit() { ricarica(this); }
  requestSubmit() { inviaModulo(this); }
  click() { if (!this.disabled) premi(this); }
  focus() { document.activeElement = this; lancia(this, new Event("focus")); }
  blur() { lancia(this, new Event("blur")); }
  get attributes() { return [...this._attr].map(([name, value]) => ({ name, value })); }
  hasAttributes() { return this._attr.size > 0; }
  get outerText() { return this.innerText; }
  item(i) { return this.options ? this.options.item(i) : undefined; }
  isSameNode(n) { return n === this; } isEqualNode(n) { return !!n && inHTML(n) === inHTML(this); } getRootNode() { return document; } normalize() {}
  scrollTo() {} scrollBy() {} scroll() {} getClientRects() { return []; }
  checkVisibility() { return !nascosto(this); }
  select() {} scrollIntoView() {} setSelectionRange() {} setPointerCapture() {} play() { return Promise.resolve(); } pause() {} load() {}
  animate() { return { cancel() {}, finish() {}, play() {}, pause() {} }; }
  getBoundingClientRect() { return { x: 0, y: 0, top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0 }; }
  get offsetWidth() { return 0; } get offsetHeight() { return 0; } get clientWidth() { return 0; } get clientHeight() { return 0; } get offsetTop() { return 0; } get offsetLeft() { return 0; }

  /* ------ tabelle */
  get rows() { return this.localName === "textarea" ? +(this.getAttribute("rows") || 2) : new HTMLCollection(this._tutti().filter(e => e.localName === "tr")); }
  get cells() { return new HTMLCollection(this._figli.filter(e => /^(td|th)$/.test(e.localName))); }
  get tBodies() { return new HTMLCollection(this._figli.filter(e => e.localName === "tbody")); }
  insertRow(i = -1) {
    const r = [...this.rows], tr = new Element("tr");
    if (i === -1 || i === r.length) {
      if (this.localName === "table") { let b = [...this.tBodies].pop(); if (!b && !r.length) { b = new Element("tbody"); this.append(b); } (r.length ? r[r.length - 1].parentNode : b).append(tr); }
      else this.append(tr);
    } else r[i].before(tr);
    return tr;
  }
  deleteRow(i) { const r = [...this.rows]; r[i === -1 ? r.length - 1 : i].remove(); }
  insertCell(i = -1) { const c = [...this.cells], td = new Element("td"); if (i === -1 || i === c.length) this.append(td); else c[i].before(td); return td; }
  deleteCell(i) { const c = [...this.cells]; c[i === -1 ? c.length - 1 : i].remove(); }
}
for (const p of ["title", "name", "alt", "placeholder", "min", "max", "step", "target", "action", "method", "lang", "rel", "src", "href", "pattern"])
  Object.defineProperty(Element.prototype, p, { get() { return this.getAttribute(p) || ""; }, set(v) { this.setAttribute(p, v); }, configurable: true });
for (const p of ["disabled", "hidden", "required", "multiple", "autofocus", "open", "readOnly"])
  Object.defineProperty(Element.prototype, p, { get() { return this.hasAttribute(p); }, set(v) { this.toggleAttribute(p, !!v); }, configurable: true });
for (const t of EVENTI)
  Object.defineProperty(Element.prototype, "on" + t, {
    get() { return this._su[t] || null; }, configurable: true,
    set(f) { if (f == null) stato.sordi.push([this, t]); this._su[t] = typeof f === "function" ? f : null; }
  });
/* proprietà che hanno solo alcuni elementi: negli altri sono una proprietà qualsiasi, come nel browser */
function soloPer(tag, nome, leggi, scrivi) {
  Object.defineProperty(Element.prototype, nome, {
    get() { return tag.test(this.localName) ? leggi.call(this) : undefined; }, configurable: true,
    set(v) { if (!tag.test(this.localName)) Object.defineProperty(this, nome, { value: v, writable: true, configurable: true, enumerable: true }); else if (scrivi) scrivi.call(this, v); }
  });
}
const CAMPI = /^(input|select|textarea|button)$/;
soloPer(/^(option|a|title|script)$/, "text", function () { return this.localName === "option" ? pulito(this.textContent) : this.textContent; }, function (v) { this.textContent = v; });
soloPer(/^option$/, "label", function () { return this.getAttribute("label") || pulito(this.textContent); }, function (v) { this.setAttribute("label", v); });
soloPer(/^option$/, "index", function () { const c = this.closest("select"); return c ? [...c.options].indexOf(this) : 0; });
soloPer(/^(select|form)$/, "length", function () { return this.localName === "select" ? this.options.length : this.elements.length; });
soloPer(/^tr$/, "rowIndex", function () { const t = this.closest("table"); return t ? [...t.rows].indexOf(this) : -1; });
soloPer(/^(td|th)$/, "cellIndex", function () { return [...this.parentNode.cells].indexOf(this); });
soloPer(/^table$/, "tHead", function () { return this._figli.find(e => e.localName === "thead") || null; });
soloPer(/^table$/, "tFoot", function () { return this._figli.find(e => e.localName === "tfoot") || null; });
for (const [p, a] of [["colSpan", "colspan"], ["rowSpan", "rowspan"]]) soloPer(/^(td|th)$/, p, function () { return +(this.getAttribute(a) || 1); }, function (v) { this.setAttribute(a, v); });
for (const [p, a] of [["maxLength", "maxlength"], ["minLength", "minlength"]]) soloPer(CAMPI, p, function () { return this.hasAttribute(a) ? +this.getAttribute(a) : -1; }, function (v) { this.setAttribute(a, v); });
for (const p of ["width", "height"]) soloPer(/^(img|canvas|video|iframe)$/, p, function () { return +(this.getAttribute(p) || (this.localName === "canvas" ? { width: 300, height: 150 }[p] : 0)); }, function (v) { this.setAttribute(p, v); });
soloPer(/^input$/, "defaultChecked", function () { return this.hasAttribute("checked"); }, function (v) { this.toggleAttribute("checked", !!v); });
soloPer(CAMPI, "validity", function () { return { valid: !campoNonValido(this), valueMissing: this.required && this._leggiValore() === "" }; });
soloPer(CAMPI, "validationMessage", function () { return campoNonValido(this) ? this._personale || "Valore non valido" : ""; });
for (const [p, segno] of [["stepUp", 1], ["stepDown", -1]]) soloPer(/^input$/, p, function () { return n => { this._valore = this._sana(+this._leggiValore() + segno * (n || 1) * +(this.step || 1)); }; });
for (const p of ["selectionStart", "selectionEnd"]) soloPer(/^(input|textarea)$/, p, function () { return this._leggiValore().length; }, function () {});
soloPer(/^(dialog)$/, "show", function () { return () => { this.open = true; }; });
soloPer(/^(dialog)$/, "showModal", function () { return () => { this.open = true; }; });
soloPer(/^(dialog)$/, "close", function () { return () => { this.open = false; lancia(this, new Event("close")); }; });
soloPer(/^canvas$/, "getContext", function () { return () => new Proxy({}, { get: (t, p) => p in t ? t[p] : p === "measureText" ? () => ({ width: 0 }) : p === "canvas" ? this : () => undefined, set: (t, p, v) => { t[p] = v; return true; } }); });
for (const [p, v] of [["scrollTop", 0], ["scrollLeft", 0], ["scrollHeight", 0], ["scrollWidth", 0], ["tabIndex", 0], ["contentEditable", "inherit"], ["draggable", false], ["spellcheck", true], ["dir", ""], ["currentTime", 0], ["volume", 1], ["paused", true], ["muted", false]])
  Object.defineProperty(Element.prototype, p, { get() { return v; }, set(x) { Object.defineProperty(this, p, { value: x, writable: true, configurable: true, enumerable: true }); }, configurable: true });
const gruppo = r => document._tutti().filter(e => e.localName === "input" && e.type === "radio" && r.name && e.name === r.name && e.form === r.form);

function inHTML(n) {
  if (n instanceof Comment) return "<!--" + n.data + "-->";
  if (n instanceof Text) return scappa(n.data);
  const a = n.getAttributeNames().map(k => " " + k + '="' + n.getAttribute(k).replace(/&/g, "&amp;").replace(/"/g, "&quot;") + '"').join("");
  const s = !n._attr.has("style") && n._stile.size ? ' style="' + n.style.cssText + '"' : "";
  return "<" + n.localName + a + s + ">" + (VUOTI.test(n.localName) ? "" : n.innerHTML + "</" + n.localName + ">");
}
const BLOCCHI = /^(address|article|aside|blockquote|div|dl|dd|dt|fieldset|figure|footer|form|h[1-6]|header|hr|li|main|nav|ol|p|pre|section|table|tr|ul)$/;
function testoVisibile(n, acapo) {
  if (n instanceof Comment) return "";
  if (n instanceof Text) return n.data.replace(/\s+/g, " ");
  if (n.localName === "br") return acapo;
  if (/^(script|style|head)$/.test(n.localName)) return "";
  const cella = f => /^(td|th)$/.test(f.localName) && f.previousElementSibling ? (acapo === " " ? " " : "\t") : "";
  return n._figli.map(f => f instanceof Element && calcolato(f, "display") === "none" ? "" : f instanceof Element && cella(f) ? cella(f) + testoVisibile(f, acapo) : (f instanceof Element && BLOCCHI.test(f.localName) ? acapo + testoVisibile(f, acapo) + acapo : testoVisibile(f, acapo)))
    .join("").replace(/\n[ \n]*\n/g, "\n").replace(/^\n|\n$/g, "");
}

/* ------------------------------------------------------------------ lettura dell'HTML */
const CHIUDE = { li: /^li$/, dt: /^(dt|dd)$/, dd: /^(dt|dd)$/, option: /^option$/, tr: /^(tr|td|th)$/, td: /^(td|th)$/, th: /^(td|th)$/, tbody: /^(tr|td|th|thead|tbody)$/, tfoot: /^(tr|td|th|tbody)$/ };
const LIMITE = { li: /^(ul|ol)$/, dt: /^dl$/, dd: /^dl$/, option: /^(select|datalist)$/, tr: /^table$/, td: /^(table|tr)$/, th: /^(table|tr)$/, tbody: /^table$/, tfoot: /^table$/ };
/* il tag che comincia in posizione i, letto carattere per carattere come fa il browser: anche con le virgolette
   dimenticate. null se lì non c'è un tag. */
function leggiTag(t, i) {
  if (t.startsWith("<!--", i)) { const f = t.indexOf("-->", i + 4); return { commento: t.slice(i + 4, f < 0 ? t.length : f), fine: f < 0 ? t.length : f + 3 }; }
  if (/^<[!?]/.test(t.substr(i, 2))) { const f = t.indexOf(">", i); return { niente: true, fine: f < 0 ? t.length : f + 1 }; }
  const nome = /<(\/?)([a-z][^\s\/>]*)/iy;
  nome.lastIndex = i;
  const m = nome.exec(t);
  if (!m) return null;
  const attr = [], n = t.length;
  let p = nome.lastIndex;
  while (true) {
    while (p < n && /[\s\/]/.test(t[p])) p++;
    if (p >= n) return { niente: true, fine: n };                    // tag mai chiuso: il browser lo butta
    if (t[p] === ">") break;
    let q = p + 1;
    while (q < n && !/[\s\/>=]/.test(t[q])) q++;
    const chiave = t.slice(p, q).toLowerCase();
    let v = "";
    p = q;
    while (p < n && /\s/.test(t[p])) p++;
    if (t[p] === "=") {
      p++;
      while (p < n && /\s/.test(t[p])) p++;
      if (t[p] === '"' || t[p] === "'") {
        q = t.indexOf(t[p], p + 1);
        if (q < 0) return { niente: true, fine: n };
        v = t.slice(p + 1, q); p = q + 1;
      } else { q = p; while (q < n && !/[\s>]/.test(t[q])) q++; v = t.slice(p, q); p = q; }
    }
    attr.push([chiave, entita(v)]);
  }
  return m[1] ? { chiude: m[2].toLowerCase(), fine: p + 1 } : { apre: m[2].toLowerCase(), attr, fine: p + 1 };
}
function leggiHTML(testo, dove, pagina) {
  let i = 0, qui = pagina ? document.documentElement : dove;
  const metti = n => { qui._metti([n], qui._figli.length); return n; };
  const inBody = () => { if (pagina && (qui === document.head || qui === document.documentElement)) qui = document.body; };
  while (i < testo.length) {
    if (pagina) stato.scritto = "";
    const m = leggiTag(testo, i);
    if (!m) {
      let j = testo.indexOf("<", i + 1);
      if (j < 0) j = testo.length;
      const t = entita(testo.slice(i, j));
      if (t.trim()) inBody();
      metti(new Text(t)); i = j; continue;
    }
    i = m.fine;
    if (m.commento !== undefined) { metti(new Comment(m.commento)); continue; }
    if (m.niente) continue;
    if (m.chiude) {
      const t = m.chiude;
      if (pagina && t === "head") { qui = document.documentElement; continue; }
      if (pagina && (t === "body" || t === "html")) continue;
      let e = qui;
      while (e && e !== dove && e.localName !== t) e = e.parentNode;
      if (e && e !== dove && e.localName === t) qui = e.parentNode;
      continue;
    }
    const tag = m.apre, attr = m.attr;
    if (pagina && /^(html|head|body)$/.test(tag)) {
      const e = tag === "html" ? document.documentElement : document[tag];
      for (const [k, v] of attr) if (!e.hasAttribute(k)) e.setAttribute(k, v);
      if (tag === "body" && e._su.load) { globale.onload = e._su.load; delete e._su.load; }
      qui = e; continue;
    }
    if (pagina && qui === document.documentElement) qui = /^(title|meta|link|style|script|base)$/.test(tag) && !document.body._figli.length ? document.head : document.body;
    else if (pagina && qui === document.head && !/^(title|meta|link|style|script|base|noscript)$/.test(tag)) qui = document.body;
    if (CHIUDE[tag]) {
      for (let e = qui; e && e !== dove && !LIMITE[tag].test(e.localName || ""); e = e.parentNode) if (CHIUDE[tag].test(e.localName || "")) qui = e.parentNode;
    } else if (BLOCCHI.test(tag)) for (let e = qui; e && e !== dove; e = e.parentNode) { if (e.localName === "p") { qui = e.parentNode; break; } if (/^(button|td|th|table)$/.test(e.localName || "")) break; }
    if (tag === "tr" && qui.localName === "table") qui = metti(new Element("tbody"));
    const e = new Element(tag);
    for (const [k, v] of attr) if (!e._attr.has(k)) e.setAttribute(k, v);
    metti(e);
    if (/^(input|select|textarea|button)$/.test(tag)) nomeNelModulo(e);
    if (VUOTI.test(tag)) continue;
    if (/^(script|style|textarea|title)$/.test(tag)) {
      const f = new RegExp("</" + tag + "\\s*>", "i").exec(testo.slice(i));
      const dentro = f ? testo.slice(i, i + f.index) : testo.slice(i);
      i = f ? i + f.index + f[0].length : testo.length;
      if (dentro) e._metti([new Text(/^(script|style)$/.test(tag) ? dentro : entita(dentro))], 0);
      if (pagina && tag === "script") {
        e._riga = testo.slice(0, i - (f ? f[0].length : 0) - dentro.length).split("\n").length;
        stato.scritto = ""; eseguiScript(e);
        if (stato.scritto) testo = testo.slice(0, i) + stato.scritto + testo.slice(i);    // document.write
      }
      continue;
    }
    qui = e;
  }
}
/* modulo.email è il campo con name="email" */
function nomeNelModulo(e) {
  const f = e.closest("form");
  for (const n of [e.name, e.id]) if (f && n && !(n in f)) Object.defineProperty(f, n, { get: () => [...f.elements].find(x => x.name === n || x.id === n), configurable: true, enumerable: false });
}

/* ------------------------------------------------------------------ moduli e azioni del browser */
function campoNonValido(e) {
  if (e.localName === "form") return [...e.elements].find(campoNonValido) || null;
  if (e.disabled || !/^(input|select|textarea)$/.test(e.localName)) return null;
  const v = e._leggiValore();
  if (e._personale) return e;
  if (e.required && (e.type === "checkbox" ? !e.checked : e.type === "radio" ? !gruppo(e).concat(e).some(r => r.checked) : v === "")) return e;
  if (v === "" || e.localName !== "input") return null;
  if (e.type === "email" && !/^[^\s@]+@[^\s@]+$/.test(v)) return e;
  if (/^(number|range|date)$/.test(e.type)) {
    const n = x => e.type === "date" ? x : +x;
    if (e.min !== "" && n(v) < n(e.min) || e.max !== "" && n(v) > n(e.max)) return e;
    if (e.type === "number" && e.step !== "any") { const s = +(e.step || 1), r = (+v - +(e.min || 0)) / s; if (Math.abs(r - Math.round(r)) > 1e-6) return e; }
  }
  if (e.pattern && !new RegExp("^(?:" + e.pattern + ")$").test(v)) return e;
  if (e.hasAttribute("minlength") && v.length < +e.getAttribute("minlength")) return e;
  return null;
}
function ricarica(f) { stato.ricarica = f ? "modulo" : "pagina"; }
function inviaModulo(f) {
  const no = f.hasAttribute("novalidate") ? null : campoNonValido(f);
  if (no) { stato.nonValido = no; lancia(no, new Event("invalid", { cancelable: true })); return; }
  if (lancia(f, new Event("submit", { bubbles: true, cancelable: true }))) ricarica(f);
}
function premi(el, tipo = "click") {
  let prima = null;
  const spunta = el.localName === "input" && /^(checkbox|radio)$/.test(el.type);
  if (spunta) { prima = [el, ...gruppo(el)].map(r => [r, r._spuntato]); el.checked = el.type === "radio" ? true : !el.checked; }
  const cambiato = spunta && prima[0][1] !== el._spuntato;
  const va = lancia(el, new Event(tipo, { bubbles: true, cancelable: true, button: 0, clientX: 0, clientY: 0 }));
  if (!va) { if (prima) for (const [r, v] of prima) r._spuntato = v; return; }
  if (spunta) { if (cambiato) { lancia(el, new Event("input", { bubbles: true })); lancia(el, new Event("change", { bubbles: true })); } return; }
  const b = el.closest("button, input"), f = b && b.form;
  if (b && !b.disabled && f && (b.type === "submit" || b.type === "image")) return inviaModulo(f);
  if (b && f && b.type === "reset") return f.reset();
  const et = !b && el.closest("label");
  if (et) { const c = et.htmlFor ? document.getElementById(et.htmlFor) : et.querySelector("input, select, textarea"); if (c && c !== el) premi(c); return; }
  const a = el.closest("a");
  if (a && a.hasAttribute("href") && a.target !== "_blank" && !/^(#|javascript:|mailto:|tel:)/i.test(a.getAttribute("href"))) stato.ricarica = "link";
}

/* ------------------------------------------------------------------ document e window */
class Document extends Node {
  constructor() { super(); nascondi(this, { readyState: "loading", activeElement: null, cookie: "" }); }
  get nodeType() { return 9; }
  get documentElement() { return this._figli.find(e => e.localName === "html"); }
  get head() { return this.documentElement._figli.find(e => e.localName === "head"); }
  get body() { return this.documentElement._figli.find(e => e.localName === "body") || null; }
  get title() { const t = this.querySelector("title"); return t ? pulito(t.textContent) : ""; }
  set title(v) { let t = this.querySelector("title"); if (!t) { t = new Element("title"); this.head.append(t); } t.textContent = v; }
  get forms() { return this.getElementsByTagName("form"); }
  get images() { return this.getElementsByTagName("img"); }
  get links() { return this.querySelectorAll("a[href]"); }
  get defaultView() { return globale; }
  get location() { return luogo; } set location(u) { stato.ricarica = "link"; }
  get scripts() { return this.getElementsByTagName("script"); }
  get hidden() { return false; } get visibilityState() { return "visible"; } get URL() { return luogo.href; } get referrer() { return ""; }
  createComment(t) { return new Comment(t); }
  open() { return this; } close() {} execCommand() { return false; } getSelection() { return ""; }
  getElementById(id) { id = String(id); return this._tutti().find(e => e.id === id) || null; }
  getElementsByName(n) { return new NodeList(this._tutti().filter(e => e.getAttribute("name") === String(n))); }
  createElement(t) {
    if (!/^[a-z][\w-]*$/i.test(String(t))) throw new Error("Failed to execute 'createElement' on 'Document': The tag name provided ('" + t + "') is not a valid name.");
    return new Element(String(t).toLowerCase());
  }
  createTextNode(t) { return new Text(t); }
  createDocumentFragment() { return new DocumentFragment(); }
  createEvent() { const e = new Event(""); e.initEvent = (t, b, c) => { e.type = t; e.bubbles = b; e.cancelable = c; }; return e; }
  write(...t) {
    if (stato.fase === "lettura") { stato.scritto = (stato.scritto || "") + t.join(""); return; }
    if (!stato.riscritta) { stato.riscritta = true; this.head._svuota(); this.body._svuota(); }
    leggiHTML(t.join(""), this.body);
  }
  writeln(...t) { this.write(...t, "\n"); }
  hasFocus() { return true; }
}
for (const t of EVENTI) Object.defineProperty(Document.prototype, "on" + t, { get() { return this._su[t] || null; }, set(f) { this._su[t] = f; }, configurable: true });
const document = new Document();
const html = new Element("html");
document._metti([html], 0); html._metti([new Element("head"), new Element("body")], 0);

const finestra = new EventTarget();
/* un elemento con un id è anche una variabile globale con quel nome, se lo script non ne dichiara una uguale */
const nomi = {};
function nomeGlobale(id) {
  if (!id || id in nomi || id in Object.prototype) return;
  Object.defineProperty(nomi, id, {
    get: () => document.getElementById(id) || undefined, configurable: true,
    set(v) { Object.defineProperty(ambiente, id, { value: v, writable: true, configurable: true, enumerable: true }); }
  });
}
const ambiente = Object.create(nomi);
const magazzino = () => {
  const m = new Map(), metodi = {
    getItem: k => m.has(String(k)) ? m.get(String(k)) : null, setItem: (k, v) => { m.set(String(k), String(v)); }, removeItem: k => { m.delete(String(k)); }, clear: () => m.clear(), key: i => [...m.keys()][i] || null
  };
  return new Proxy(metodi, { get: (t, p) => p === "length" ? m.size : p in t ? t[p] : m.get(p), set: (t, p, v) => { m.set(String(p), String(v)); return true; }, deleteProperty: (t, p) => { m.delete(p); return true; } });
};
const metti = (f, ms, a, ogni) => {
  if (typeof f !== "function") { const c = String(f); f = () => vm.runInContext(c, contesto, { filename: "setTimeout" }); }
  stato.timer.push({ id: ++stato.contaTimer, f, a, quando: stato.ora + Math.max(+ms || 0, ogni ? 4 : 0), ogni: ogni ? Math.max(+ms || 0, 4) : 0 });
  return stato.contaTimer;
};
const togli = id => { stato.timer = stato.timer.filter(t => t.id !== id); };
const muto = () => {};
const luogo = { href: "http://localhost/" + D.nome, pathname: "/" + D.nome, hash: "", search: "", host: "localhost", hostname: "localhost", protocol: "http:", origin: "http://localhost", reload: () => ricarica(null), assign: () => { stato.ricarica = "link"; }, replace: () => { stato.ricarica = "link"; }, toString() { return this.href; } };
const rispondi = () => { const v = D.risposte; return stato.domande < v.length ? v[stato.domande++] : undefined; };
const suGlobale = {
  document, console: { log: muto, error: muto, warn: muto, info: muto, debug: muto, table: muto, clear: muto, dir: muto, group: muto, groupEnd: muto, assert: muto, time: muto, timeEnd: muto, count: muto, trace: muto },
  alert: t => { stato.avvisi.push(t === undefined ? "" : String(t)); },
  confirm: () => { const r = rispondi(); return r === undefined ? true : !!r; },
  prompt: (t, d) => { const r = rispondi(); return r === undefined ? (d === undefined ? "" : String(d)) : r === null || r === false ? null : String(r); },
  setTimeout: (f, ms, ...a) => metti(f, ms, a, false), setInterval: (f, ms, ...a) => metti(f, ms, a, true), clearTimeout: togli, clearInterval: togli,
  requestAnimationFrame: f => metti(f, 16, [stato.ora + 16], false), cancelAnimationFrame: togli, queueMicrotask: f => metti(f, 0, [], false),
  addEventListener: (...a) => finestra.addEventListener(...a), removeEventListener: (...a) => finestra.removeEventListener(...a), dispatchEvent: e => lancia(finestra, e),
  localStorage: magazzino(), sessionStorage: magazzino(), navigator: { language: "it-IT", userAgent: "browser simulato", onLine: true }, history: { back: muto, forward: muto, pushState: muto, length: 1 },
  screen: { width: 1920, height: 1080 }, innerWidth: 1280, innerHeight: 720, scrollX: 0, scrollY: 0, scrollTo: muto, scrollBy: muto, focus: muto, print: muto, close: muto, open: muto,
  getComputedStyle: el => new Proxy({ getPropertyValue: p => perScript(el, p) }, { get: (t, p) => p in t || typeof p !== "string" ? t[p] : perScript(el, trattini(p)) }),
  matchMedia: () => ({ matches: false, addEventListener: muto, addListener: muto }), structuredClone, TextEncoder, URL, URLSearchParams, performance: { now: () => stato.ora },
  Event, CustomEvent, MouseEvent: Event, KeyboardEvent: Event, InputEvent: Event, SubmitEvent: Event, EventTarget, Node, Text, Element, HTMLElement: Element, HTMLInputElement: Element, HTMLButtonElement: Element, HTMLFormElement: Element, Document, NodeList, HTMLCollection,
  Option: function (t, v) { const o = new Element("option"); if (t !== undefined) o.textContent = t; if (v !== undefined) o.setAttribute("value", v); return o; },
  Image: function () { return new Element("img"); }, Audio: function () { return new Element("audio"); }, btoa, atob, crypto: { randomUUID: () => "00000000-0000-4000-8000-" + String(++stato.contaTimer).padStart(12, "0"), getRandomValues: a => a.map(() => Math.floor(Math.random() * 256)) },
  getSelection: () => "", devicePixelRatio: 1, pageXOffset: 0, pageYOffset: 0, scroll: muto, blur: muto, moveTo: muto, resizeTo: muto, stop: muto, name: "", closed: false, isSecureContext: true, speechSynthesis: { speak: muto, cancel: muto }
};
function perScript(el, p) {
  const v = calcolato(el, p), c = /color$/.test(p) ? rgb(v) : null;
  return c ? (c.split(",").length > 3 ? "rgba(" : "rgb(") + c.split(",").join(", ") + ")" : v;
}
for (const k in suGlobale) Object.defineProperty(ambiente, k, { value: suGlobale[k], writable: true, configurable: true, enumerable: false });
Object.defineProperty(ambiente, "location", { get: () => luogo, set: () => { stato.ricarica = "link"; }, configurable: true });
const contesto = vm.createContext(ambiente, { microtaskMode: "afterEvaluate" });
const globale = vm.runInContext("this", contesto);
for (const k of ["window", "self", "top", "parent", "frames"]) Object.defineProperty(ambiente, k, { value: globale, writable: k !== "window", configurable: true, enumerable: false });
if (D.casuali.length) { let i = 0; vm.runInContext("Math", contesto).random = () => D.casuali[i++ % D.casuali.length]; }
/* gli elementi mancanti danno null nel mondo dello script: un instanceof Array degli studenti funziona da solo */

/* ------------------------------------------------------------------ esecuzione protetta */
class Bloccato extends Error {}
function registra(e, sintassi) {
  if (errori.length >= 20) return;
  const pila = String(e && e.stack || ""), nomiFile = Object.values(D.script).map(x => x.nome).concat(D.nome);
  let posto = null;
  for (const r of pila.split("\n")) {
    const m = /(?:\(|at |^)([^()]*?):(\d+)(?::\d+)?\)?$/.exec(r.trim());
    if (m && nomiFile.includes(m[1])) { posto = [m[1], +m[2]]; break; }
  }
  errori.push({ sintassi: !!sintassi, fase: stato.fase, tipo: e && e.name || "", messaggio: e && e.message !== undefined ? String(e.message) : String(e), nome: posto && posto[0], riga: posto && posto[1], simile: simile(e) });
}
/* il nome giusto quando cambiano solo le maiuscole: getElementByID, innerHtml, addeventlistener */
const CONOSCIUTI = (() => {
  const v = new Set();
  for (const o of [Element.prototype, Node.prototype, EventTarget.prototype, Document.prototype, Event.prototype, String.prototype, Array.prototype, Math, NodeList.prototype]) for (const n of Object.getOwnPropertyNames(o)) if (n[0] !== "_") v.add(n);
  return [...v, ...Object.keys(suGlobale), "Math", "Number", "String", "parseInt", "parseFloat", "isNaN", "JSON"];
})();
const giusto = n => { const b = String(n).toLowerCase(), c = CONOSCIUTI.find(x => x.toLowerCase() === b); return c && c !== n ? c : null; };
function simile(e) {
  const m = /([\w$]+) is not (?:a function|defined|a constructor)/.exec(e && e.message || "");
  return m ? giusto(m[1]) : null;
}
function protetto(f) {
  try { return f(); } catch (e) { if (e && e.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") throw e; registra(e); }
}
function dentro(f) {                    // ogni ingresso nel codice dello studente ha un tempo massimo
  Object.defineProperty(ambiente, "__passo__", { value: f, writable: true, configurable: true, enumerable: false });
  try { return vm.runInContext("__passo__()", contesto, { timeout: TEMPO }); }
  catch (e) { if (e && e.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") throw new Bloccato(); throw e; }
}
function daAttributo(nome, codice) {
  let f;
  try { f = vm.runInContext("(function(event){" + codice + "\n})", contesto, { filename: nome }); }
  catch (e) { errori.push({ sintassi: true, fase: stato.fase, tipo: "SyntaxError", messaggio: e.message, nome: "l'attributo " + nome, riga: null, simile: null }); return null; }
  return f;
}
const rimandati = [];
function eseguiScript(e, adesso) {
  const tipo = (e.getAttribute("type") || "").toLowerCase();
  if (tipo && !/javascript|^module$/.test(tipo)) return;
  const conSrc = e.hasAttribute("src");
  if (!adesso && (tipo === "module" || conSrc && e.hasAttribute("defer"))) { rimandati.push(e); return; }
  const s = conSrc ? D.script[e.getAttribute("src")] : { nome: D.nome, codice: e.textContent, riga: e._riga };
  if (!s) return;                       // file che manca o di un altro sito: il browser va avanti
  const codice = tipo === "module" ? '"use strict";(()=>{' + s.codice + "\n})()" : s.codice;
  let pronto;
  try { pronto = new vm.Script(codice, { filename: s.nome, lineOffset: s.riga - 1 }); }
  catch (x) { registra(x, true); return; }
  try { pronto.runInContext(contesto, { timeout: TEMPO }); }
  catch (x) { if (x && x.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") throw new Bloccato(); registra(x); }
}
function passaTempo(ms) {
  const fine = stato.ora + ms;
  for (let giri = 0; giri < 5000; giri++) {
    const t = stato.timer.filter(x => x.quando <= fine).sort((a, b) => a.quando - b.quando || a.id - b.id)[0];
    if (!t) break;
    stato.ora = Math.max(stato.ora, t.quando);
    if (t.ogni) t.quando += t.ogni; else togli(t.id);
    dentro(() => protetto(() => t.f.apply(globale, t.a)));
  }
  stato.ora = fine;
}

/* ------------------------------------------------------------------ i passi del test */
const fatti = [];
class Manca extends Error {}
function trovaElemento(chi) {
  let e = document.getElementById(chi);
  if (!e && /[#.\[\s>:]/.test(chi) || !e && document._tutti().every(x => x.id !== chi) && /^[a-z][a-z0-9]*$/.test(chi) && document.querySelector(chi)) e = document.querySelector(chi);
  if (!e) {
    const s = document._tutti().find(x => x.id && x.id.toLowerCase() === chi.toLowerCase());
    throw new Manca("nella pagina non c'è l'elemento " + (/^[\w-]+$/.test(chi) ? 'con id="' + chi + '"' : chi) + (s ? ' (c\'è id="' + s.id + '": maiuscole e minuscole contano)' : ""));
  }
  return e;
}
const corto = (s, n = 160) => s.length > n ? s.slice(0, n) + "…" : s;
const nomeDi = e => { const t = pulito(e.localName === "input" ? (/^(submit|button|reset)$/.test(e.type) ? e._leggiValore() : "") : e.localName === "select" ? "" : e.textContent); return t && t.length < 40 ? "«" + t + "»" : e.id ? e.id : "<" + e.localName + ">"; };
const chiama = chi => /^[\w-]+$/.test(chi) ? (document.getElementById(chi) ? 'l\'elemento con id="' + chi + '"' : "l'elemento <" + chi + ">") : "l'elemento " + chi;
const testoDi = e => pulito(/^(input|textarea)$/.test(e.localName) ? e._leggiValore() : e.localName === "select" ? (e.selectedOptions[0] ? e.selectedOptions[0].textContent : "") : testoVisibile(e, " "));
function numeri(t) {
  const v = [];
  for (const m of t.matchAll(/(^|[^\d.,])([-\u2212]\s?)?(\d+(?:[.,]\d+)*)|(?<=[\d.,])-(\d+(?:[.,]\d+)*)/g)) {
    const s = m[3] || m[4], segno = m[2] ? -1 : 1, letture = new Set();
    if (/^\d+$/.test(s)) letture.add(+s);
    if (/^\d+[.,]\d+$/.test(s)) letture.add(+s.replace(",", "."));
    if (/^\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) letture.add(+s.replace(/\./g, "").replace(",", "."));
    if (/^\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) letture.add(+s.replace(/,/g, ""));
    for (const n of letture) v.push(segno * n);
  }
  return v;
}
/* un numero si confronta come numero (180 va bene anche in «180.00 euro», non in «1800»), il resto come testo */
function contiene(t, atteso) {
  const a = pulito(atteso);
  if (/^-?\d+(\.\d+)?$/.test(a)) return numeri(t).some(n => Math.abs(n - +a) < 1e-6);
  const basso = t.toLowerCase(), b = a.toLowerCase();
  for (let i = basso.indexOf(b); i >= 0; i = basso.indexOf(b, i + 1))
    if (!(/^\d/.test(b) && /\d/.test(basso[i - 1] || "")) && !(/\d$/.test(b) && /^([.,]?\d)/.test(basso.slice(i + b.length)))) return true;
  return false;
}
function consigli(e) {
  const v = [];
  if (stato.riscritta) v.push("document.write, usato quando la pagina è già aperta, la cancella tutta.");
  if (stato.ricarica === "modulo") v.push('Il modulo è stato inviato e la pagina si è ricaricata, quindi il risultato è sparito: usa type="button" sul pulsante, oppure event.preventDefault() nella funzione.');
  if (stato.ricarica === "link") v.push("Il clic ha portato a un'altra pagina, quindi il risultato è sparito: usa event.preventDefault() nella funzione, o un pulsante al posto del link.");
  if (stato.ricarica === "pagina") v.push("Lo script ricarica la pagina (reload), quindi il risultato è sparito.");
  if (stato.nonValido) v.push("Il browser non ha inviato il modulo: il valore del campo " + (stato.nonValido.id || stato.nonValido.name) + " non rispetta le sue regole (required, min, max, type…).");
  if (stato.sordo) v.push(stato.sordo);
  if (e) for (const k of Object.keys(e)) { const g = giusto(k); if (g) v.push("Lo script usa ." + k + ": si scrive ." + g + "."); }
  if (e && /^(input|textarea|select)$/.test(e.localName) && e._figli.some(n => n instanceof Text && n.data.trim()) && e.localName === "input") v.push("Il testo di un campo si cambia con .value, non con .textContent o .innerHTML.");
  if (e && e._libero !== undefined) v.push("Un elemento <" + e.localName + "> non ha .value: il suo testo si cambia con .textContent.");
  if (!errori.length) for (const c of scritti) if (c._lettoPrima && !c._lettoDopo) { v.push("Lo script legge il valore del campo " + (c.id || c.name) + " una volta sola, quando la pagina si apre e il campo non è ancora compilato: va letto dentro la funzione."); break; }
  return [...new Set(v)];
}
const scritti = [];
function verifica(ok, testo, e, nudo) { if (!ok) esiti.push({ passi: nudo ? [] : fatti.slice(-6), nudo: !!nudo, testo, consigli: consigli(e) }); }
/* dopo un invio non fermato, o un link, la pagina non è più quella: quello che lo script ha scritto non si vede */
function sparita(e, chi) { if (stato.ricarica) verifica(false, chiama(chi) + " non mostra il risultato, perché la pagina non è più quella di prima", e); return !!stato.ricarica; }
const paragona = (p, a, b) => { const x = rgb(a), y = rgb(b); return x && y ? x === y : pulito(a).toLowerCase() === pulito(b).toLowerCase(); };
const PASSI = {
  scrivi(chi, v) {
    const e = trovaElemento(chi);
    if (!/^(input|textarea|select)$/.test(e.localName)) throw new Manca(chiama(chi) + " è un <" + e.localName + ">, non un campo da compilare");
    fatti.push(v === "" ? "svuoto " + (e.id || chi) : "scrivo «" + v + "» in " + (e.id || chi));
    if (!scritti.includes(e)) scritti.push(e);
    nascondi(e, { _lettoDopo: false });
    if (e.localName === "select") {
      const o = [...e.options].find(x => x.value === v) || [...e.options].find(x => pulito(x.textContent).toLowerCase() === v.toLowerCase());
      if (!o) throw new Manca("nel menù " + (e.id || chi) + " non c'è l'opzione «" + v + "»");
      fatti[fatti.length - 1] = "scelgo «" + pulito(o.textContent) + "» in " + (e.id || chi);
      e._scelta = o;
    } else e._valore = e._sana(v);
    const tasto = v.slice(-1);
    dentro(() => {
      lancia(e, new Event("focus")); 
      lancia(e, new Event("keydown", { bubbles: true, cancelable: true, key: tasto })); lancia(e, new Event("input", { bubbles: true, data: tasto }));
      lancia(e, new Event("keyup", { bubbles: true, cancelable: true, key: tasto })); lancia(e, new Event("change", { bubbles: true })); lancia(e, new Event("blur"));
    });
  },
  spunta(chi, si) {
    const e = trovaElemento(chi);
    if (e.localName !== "input" || !/^(checkbox|radio)$/.test(e.type)) throw new Manca(chiama(chi) + " non è una casella da spuntare");
    fatti.push((si ? "spunto " : "tolgo la spunta a ") + (e.id || chi));
    if (e.checked !== si) dentro(() => premi(e));
  },
  clic(chi, tipo) {
    const e = trovaElemento(chi);
    fatti.push((tipo === "dblclick" ? "faccio doppio clic su " : tipo === "click" ? "premo " : "arriva l'evento " + tipo + " su ") + nomeDi(e));
    if (e.disabled) { stato.sordo = "L'elemento " + nomeDi(e) + " è disabilitato."; return; }
    stato.sentito = false; stato.sordo = "";
    dentro(() => tipo === "click" || tipo === "dblclick" ? (premi(e), tipo === "dblclick" && (premi(e), lancia(e, new Event(tipo, { bubbles: true, cancelable: true })))) :
      lancia(e, new Event(tipo, { bubbles: !/^(mouseenter|mouseleave|focus|blur)$/.test(tipo), cancelable: true })));
    if (!stato.sentito) {
      const s = stato.sordi.find(x => x[0] === e), male = Object.keys(e._ascolta).find(t => /^on/i.test(t) || t.toLowerCase() === tipo && t !== tipo);
      stato.sordo = "L'evento " + tipo + " su " + nomeDi(e) + " non è collegato a nessuna funzione." + (s ? " Nel collegamento la funzione va scritta senza parentesi: con le parentesi viene eseguita subito, quando la pagina si apre." : male ? " Lo script usa «" + male + "»: il nome dell'evento è «" + tipo + "»." : "");
    }
  },
  tasto(chi, t) {
    const e = trovaElemento(chi);
    fatti.push("premo il tasto " + t + " in " + (e.id || chi));
    dentro(() => {
      const o = () => ({ bubbles: true, cancelable: true, key: t, code: t, keyCode: { Enter: 13, Escape: 27, " ": 32 }[t] || t.toUpperCase().charCodeAt(0) });
      if (lancia(e, new Event("keydown", o())) && t === "Enter" && e.localName === "input" && e.form && e.form.querySelector("button:not([type=button]):not([type=reset]), input[type=submit]")) inviaModulo(e.form);
      lancia(e, new Event("keyup", o()));
    });
  },
  aspetta(ms) { fatti.push("aspetto " + (ms >= 1000 ? ms / 1000 + (ms === 1000 ? " secondo" : " secondi") : ms + " millisecondi")); passaTempo(ms); },
  mostra(chi, voci) {
    const e = trovaElemento(chi), t = testoDi(e), no = voci.filter(v => !contiene(t, v));
    if (sparita(e, chi)) return;
    if (nascosto(e) && !no.length) return verifica(false, chiama(chi) + " ha il testo giusto, ma è nascosto", e);
    verifica(!no.length, chiama(chi) + (t ? " mostra «" + corto(t) + "»" : " è vuoto") + ", invece deve mostrare " + no.map(v => "«" + v + "»").join(" e "), e);
  },
  non_mostra(chi, voci) {
    const e = trovaElemento(chi), t = testoDi(e), si = nascosto(e) ? [] : voci.filter(v => contiene(t, v));
    verifica(!si.length, chiama(chi) + " mostra «" + corto(t) + "», invece non deve mostrare " + si.map(v => "«" + v + "»").join(" né "), e);
  },
  vuoto(chi) { const e = trovaElemento(chi), t = testoDi(e); verifica(!t, chiama(chi) + " contiene «" + corto(t) + "», invece deve essere vuoto", e); },
  visibile(chi) { const e = trovaElemento(chi); if (sparita(e, chi)) return; verifica(!nascosto(e), chiama(chi) + " è nascosto, invece si deve vedere", e); },
  nascosto(chi) { let e; try { e = trovaElemento(chi); } catch (x) { return; } verifica(nascosto(e), chiama(chi) + " si vede, invece deve essere nascosto", e); },
  quanti(sel, n) { const c = document.querySelectorAll(sel).length; verifica(c === n, "nella pagina " + (c === 1 ? "c'è 1 elemento «" : "ci sono " + c + " elementi «") + sel + "», invece " + (n === 1 ? "deve essercene 1" : "devono essercene " + n), null); },
  ha_classe(chi, c, si) { const e = trovaElemento(chi); if (sparita(e, chi)) return; verifica(e.classList.contains(c) === si, chiama(chi) + (si ? " non ha la classe " + c : " ha la classe " + c + ", invece non deve averla"), e); },
  ha_stile(chi, p, v) {
    const e = trovaElemento(chi), a = calcolato(e, p);
    if (sparita(e, chi)) return;
    verifica(v.some(x => paragona(p, a, x)), chiama(chi) + " ha " + p + " " + (a ? "«" + a + "»" : "non impostato") + ", invece deve essere «" + v[0] + "»", e);
  },
  ha_attributo(chi, n, v) {
    const e = trovaElemento(chi), a = n === "value" ? e._leggiValore() : e.getAttribute(n), via = x => pulito(x).replace(/^\.\//, "");
    if (sparita(e, chi)) return;
    verifica(v === null ? a !== null : a !== null && via(a) === via(v), chiama(chi) + (a === null ? " non ha l'attributo " + n : " ha " + n + '="' + a + '"') + (v === null ? "" : ', invece deve avere ' + n + '="' + v + '"'), e);
  },
  avviso(voci) {
    const t = stato.avvisi.map(pulito), no = voci.filter(v => !t.some(x => contiene(x, v)));
    verifica(t.length && !no.length, t.length ? "la finestra di avviso (alert) dice «" + corto(t[t.length - 1]) + "», invece deve dire " + no.map(v => "«" + v + "»").join(" e ") : "non si apre nessuna finestra di avviso (alert)", null);
    stato.avvisi = [];
  },
  nessun_avviso() { verifica(!stato.avvisi.length, "si apre una finestra di avviso (alert) con «" + corto(pulito(stato.avvisi[0])) + "», invece non deve aprirsi", null); stato.avvisi = []; },
  restituisce(espr, v) {
    let r, prima = errori.length;
    dentro(() => protetto(() => { r = vm.runInContext("(" + espr + ")", contesto, { filename: "controllo" }); }));
    if (errori.length > prima) return verifica(false, espr + " non si può calcolare", null, true);
    const scrivi = x => { try { const j = JSON.stringify(x); return j === undefined ? String(x) : typeof x === "number" ? String(x) : j; } catch (e) { return String(x); } };
    const uguali = typeof v === "number" && typeof r === "number" ? Math.abs(v - r) < 1e-6 : scrivi(r) === scrivi(v);
    verifica(uguali, espr + (r === undefined ? " non restituisce niente (manca return?)" : " restituisce " + corto(scrivi(r))) + ", invece deve restituire " + scrivi(v), null, true);
  },
  js_si_avvia() {}
};

/* ------------------------------------------------------------------ via */
let blocco = null, manca = null;
try {
  leggiHTML(D.html, document, true);
  stato.fase = "apertura";
  document.readyState = "interactive";
  for (const e of rimandati) eseguiScript(e, true);
  dentro(() => lancia(document, new Event("DOMContentLoaded", { bubbles: true })));
  document.readyState = "complete";
  dentro(() => { const ev = new Event("load"); lancia(finestra, ev); });
  passaTempo(20);
  stato.ricarica = "";
  stato.fase = "passi";
  for (const [nome, ...arg] of D.passi) { PASSI[nome](...arg); if (!/^(aspetta|js_si_avvia)$/.test(nome) && stato.timer.length) passaTempo(20); }
} catch (e) {
  if (e instanceof Bloccato) blocco = { fase: stato.fase, passi: fatti.slice(-6) };
  else if (e instanceof Manca) manca = { testo: e.message, passi: fatti.slice(-6), consigli: consigli(null) };
  else throw e;
}
const foto = !D.fotografia ? undefined : document._tutti().filter(e => e.id).map(e => [e.id, { testo: testoDi(e), nascosto: nascosto(e), classe: e.className, colore: rgb(calcolato(e, "color")), sfondo: rgb(calcolato(e, "background-color")), spuntato: e.checked === true }]);
fs.writeFileSync("__esito__.json", JSON.stringify({ errori, esiti, blocco, manca, foto }));
process.exit(0);
'''

PASSI = []                  # i passi del test in corso
PAGINA_DEI_PASSI = None     # la pagina su cui si fanno: quella scelta quando comincia il primo passo
RISPOSTE_PROMPT, CASUALI = [], []
SCRIPT_BLOCCATI = 0         # quante volte lo script non si è fermato: dopo due non si riprova (tempo di Jobe)


def passo(nome, *argomenti):
    global PAGINA_DEI_PASSI
    if PAGINA_DEI_PASSI is None:
        PAGINA_DEI_PASSI = PAGINA_SCELTA
    PASSI.append([nome] + list(argomenti))


def scrivi(campo, valore):
    """Scrive il valore nel campo con quell'id (input, textarea) o sceglie l'opzione di un menù select."""
    passo("scrivi", campo, str(valore))


def spunta(campo, si=True):
    """Spunta una casella o un pallino (con False toglie la spunta)."""
    passo("spunta", campo, bool(si))


def clic(elemento, volte=1):
    """Fa clic sull'elemento con quell'id."""
    for _ in range(volte):
        passo("clic", elemento, "click")


def evento(elemento, tipo):
    """Fa arrivare all'elemento un altro evento: dblclick, mouseover, mouseout…"""
    passo("clic", elemento, tipo)


def tasto(campo, nome):
    """Preme un tasto (Enter, Escape, a…) mentre si è nel campo."""
    passo("tasto", campo, nome)


def aspetta(secondi):
    """Fa passare il tempo, per setTimeout e setInterval (non si aspetta davvero)."""
    passo("aspetta", int(round(secondi * 1000)))


def rispondi(*risposte):
    """Le risposte a prompt e confirm, nell'ordine; None è Annulla. Senza, prompt riceve un testo vuoto."""
    RISPOSTE_PROMPT.extend(r if r is None or isinstance(r, bool) else str(r) for r in risposte)


def casuali(*valori):
    """I valori che dà Math.random(), nell'ordine (da 0 a 1, 1 escluso); finiti, ricominciano."""
    CASUALI.extend(valori)


def mostra(elemento, *testi):
    """L'elemento contiene i testi indicati. Un numero si confronta come numero: 180 va bene in «180.00 euro»."""
    passo("mostra", elemento, [str(t) for t in testi])


def non_mostra(elemento, *testi):
    """L'elemento non contiene i testi indicati."""
    passo("non_mostra", elemento, [str(t) for t in testi])


def vuoto(elemento):
    """L'elemento (o il campo) non contiene testo."""
    passo("vuoto", elemento)


def visibile(elemento):
    """L'elemento si vede (display, visibility, hidden, anche con una classe del CSS)."""
    passo("visibile", elemento)


def nascosto(elemento):
    """L'elemento non si vede, oppure non c'è più."""
    passo("nascosto", elemento)


def quanti(selettore, numero):
    """Nella pagina ci sono tanti elementi per quel selettore, per esempio quanti("#lista li", 3)."""
    passo("quanti", selettore, numero)


def ha_classe(elemento, nome, si=True):
    """L'elemento ha la classe in questo momento (con False, non ce l'ha)."""
    passo("ha_classe", elemento, nome, bool(si))


def ha_stile(elemento, proprieta, *valori):
    """La proprietà CSS vale uno dei valori. I colori si confrontano come colori: red e #ff0000 sono uguali."""
    passo("ha_stile", elemento, proprieta.lower(), [str(v) for v in valori])


def ha_attributo(elemento, nome, valore=None):
    """L'attributo ha quel valore in questo momento, per esempio ha_attributo("foto", "src", "img/2.jpg")."""
    passo("ha_attributo", elemento, nome.lower(), None if valore is None else str(valore))


def avviso(*testi):
    """Si è aperta una finestra alert con i testi indicati."""
    passo("avviso", [str(t) for t in testi])


def nessun_avviso():
    """Non si è aperta nessuna finestra alert."""
    passo("nessun_avviso")


def restituisce(chiamata, valore):
    """La chiamata di una funzione della pagina restituisce il valore: restituisce("sconto(200)", 180)."""
    passo("restituisce", chiamata, valore)


def js_si_avvia():
    """Aprendo la pagina lo script parte senza errori, di scrittura e di esecuzione."""
    passo("js_si_avvia")


TRADUZIONI_ESECUZIONE = [
    (r"Cannot read properties of null \(reading '(.*)'\)",
     r"lo script usa .\1 su un elemento che non ha trovato (null): controlla l'id, e che lo script parta dopo la pagina"),
    (r"Cannot set properties of null \(setting '(.*)'\)",
     r"lo script cambia .\1 a un elemento che non ha trovato (null): controlla l'id, e che lo script parta dopo la pagina"),
    (r"Cannot (?:read|set) properties of undefined \((?:reading|setting) '(.*)'\)",
     r"lo script usa .\1 su un valore che non esiste (undefined)"),
    (r"(\S+) is not defined", r"\1 non esiste: il nome è scritto male, manca la dichiarazione o mancano le virgolette"),
    (r"(.*(?:getElementsBy\w+|querySelectorAll|children|options).*)\.(forEach|map|filter|reduce|find|push|join) is not a function",
     r"\1 è un elenco di elementi, non un array, e non ha \2: si scorre con un ciclo for"),
    (r"(.+) is not a function", r"\1 non è una funzione: controlla come è scritto il nome (se nel browser la pagina "
                                r"funziona, avvisa l'insegnante: questo controllo simula il browser)"),
    (r"(.+) is not iterable", r"\1 non è un elenco da scorrere"),
    (r"Assignment to constant variable\.", "si cambia il valore di una const: va dichiarata con let"),
    (r"Cannot access '(.*)' before initialization", r"la variabile \1 è usata prima della sua dichiarazione"),
    (r"Maximum call stack size exceeded", "una funzione continua a chiamare sé stessa"),
    (r"'(.*)' is not a valid selector\.", r"«\1» non è un selettore valido"),
]


def frase_errore_js(e):
    if e["sintassi"]:
        testo = traduci_errore(e["messaggio"]) + ". Con questo errore lo script non parte"
    else:
        testo = e["messaggio"]
        for inglese, italiano in TRADUZIONI_ESECUZIONE:
            if re.fullmatch(inglese, testo):
                testo = re.sub(inglese, italiano, testo)
                break
    if e["simile"]:
        testo = testo.split(" (se nel browser")[0]
        testo += " (si scrive %s: maiuscole e minuscole contano)" % e["simile"]
    dove = "" if not e["nome"] else "%s: " % e["nome"] if not e["riga"] else "%s, riga %d: " % (e["nome"], e["riga"])
    return "Errore nello script. %s%s." % (dove, testo)


def con_i_passi(passi, testo, nudo=False):
    if passi:
        return "Prova: %s. Risultato: %s." % (", ".join(passi), testo)
    return testo[:1].upper() + testo[1:] + "." if nudo else "Appena aperta la pagina, %s." % testo


def css_per_lo_schermo(testo):
    """Toglie i blocchi @media che su un computer non valgono (print, max-width)."""
    foglio = FoglioDiStile("", testo)
    for m in reversed(list(re.finditer(r"@media([^{]*)\{", foglio.testo))):
        fine = foglio.chiusura(m.end() - 1, len(foglio.testo))
        if fine is not None and re.search(r"print|max-width", m.group(1)):
            foglio.testo = foglio.testo[:m.start()] + foglio.testo[fine + 1:]
    return FoglioDiStile("", foglio.testo)


def esegui_passi():
    """Apre la pagina nel browser simulato, ripete i passi del test e raccoglie i problemi."""
    global SCRIPT_BLOCCATI
    if PAGINA_DEI_PASSI.lower().endswith((".php", ".css")):
        raise ValueError("i passi si fanno su una pagina .html")
    usa_pagina(dal_sito(PAGINA_DEI_PASSI))
    if not trova("script") and not any(n.startswith("on") for e in ELEMENTI for n in e.attributi):
        return senza_script()
    if SCRIPT_BLOCCATI >= 2:
        return ["Lo script non si ferma: guarda il messaggio dei controlli sopra."]
    node = trova_node()
    if not node:
        return ["Questo controllo esegue lo script con Node, che sul server non c'è: avvisa l'insegnante."]
    pagina = leggi_testo(os.path.join(CARTELLA, PAGINA_DEI_PASSI)).replace("\r\n", "\n")
    script = {}
    for e in trova("script"):
        indirizzo = e.attributi.get("src")
        if indirizzo is not None and problema_indirizzo(indirizzo) is None and not indirizzo.lower().startswith(("http:", "https:")):
            percorso = risolvi(indirizzo)
            script[indirizzo] = {"nome": dal_sito(percorso), "riga": 1,
                                 "codice": leggi_testo(os.path.join(CARTELLA, percorso)).replace("\r\n", "\n")}
    fogli = [css_per_lo_schermo(f.testo) for f in fogli_della_pagina() + fogli_interni()]
    tutto = pagina + "".join(s["codice"] for s in script.values())
    entita = {n: unescape("&%s;" % n) for n in set(re.findall(r"&([A-Za-z]\w*)", tutto)) if unescape("&%s;" % n) != "&%s;" % n}
    dati = {"html": pagina, "nome": dal_sito(PAGINA_DEI_PASSI), "script": script, "entita": entita, "passi": PASSI,
            "risposte": RISPOSTE_PROMPT, "casuali": CASUALI,
            "css": [{"selettore": r["testo_selettore"], "dichiarazioni": r["dichiarazioni"]} for f in fogli for r in f.regole]}
    with open("__pagina__.json", "w", encoding="utf-8") as f:
        json.dump(dati, f)
    with open("__dom__.js", "w", encoding="utf-8") as f:
        f.write(DOM_FINTO)
    if os.path.exists("__esito__.json"):
        os.remove("__esito__.json")
    try:
        r = subprocess.run([node, "__dom__.js"], capture_output=True, text=True, timeout=10)
        with open("__esito__.json", encoding="utf-8") as f:
            esiti = json.load(f)
    except subprocess.TimeoutExpired:
        esiti = {"errori": [], "esiti": [], "manca": None, "blocco": {"passi": []}}
    except (OSError, ValueError):
        return ["Il controllo che esegue lo script non è partito: avvisa l'insegnante. " + accorcia(r.stderr.strip()[-300:])]
    if esiti["blocco"]:
        SCRIPT_BLOCCATI += 1
        return [con_i_passi(esiti["blocco"]["passi"], "lo script non si ferma (c'è un ciclo che non finisce?)")]
    # i risultati sbagliati dopo gli stessi passi stanno in una frase sola
    gruppi = []
    for x in esiti["esiti"] + ([dict(esiti["manca"], nudo=not esiti["manca"]["passi"])] if esiti["manca"] else []):
        if gruppi and gruppi[-1][0] == x["passi"] and not x["nudo"] and not gruppi[-1][3]:
            gruppi[-1][1].append(x["testo"])
            gruppi[-1][2].extend(c for c in x["consigli"] if c not in gruppi[-1][2])
        else:
            gruppi.append([x["passi"], [x["testo"]], list(x["consigli"]), x["nudo"]])
    problemi = [" ".join([con_i_passi(p, "; ".join(testi), nudo)] + consigli) for p, testi, consigli, nudo in gruppi]
    # un errore si dice se il risultato non è giusto; se è giusto, lo segnala solo js_si_avvia()
    all_avvio = [e for e in esiti["errori"] if e["fase"] != "passi"]
    if problemi and esiti["errori"]:
        problemi.insert(0, frase_errore_js(esiti["errori"][0]))
    elif ["js_si_avvia"] in PASSI and all_avvio:
        problemi.append(frase_errore_js(all_avvio[0]))
    return problemi


# ------------------------------------------------------------ PHP: pagine eseguite davvero (prototipo php_sito)
# Ogni «richiesta» esegue una pagina .php con php, con i dati in $_GET o $_POST, come farebbe il server
# dopo un link o l'invio di un modulo. La stessa richiesta si esegue anche sulla soluzione dell'autore,
# e i controlli confrontano le due uscite.

AVVIO_PHP = r"""<?php
$__r = json_decode(file_get_contents($argv[1]), true);
$_GET = $__r["get"];
$_POST = $__r["post"];
$_REQUEST = array_merge($_GET, $_POST);
$_COOKIE = [];
$_FILES = [];
$_SERVER["REQUEST_METHOD"] = $__r["metodo"];
$_SERVER["QUERY_STRING"] = http_build_query($_GET);
$_SERVER["SCRIPT_NAME"] = $_SERVER["PHP_SELF"] = "/" . $__r["pagina"];
$_SERVER["REQUEST_URI"] = "/" . $__r["pagina"] . ($_GET ? "?" . http_build_query($_GET) : "");
$_SERVER["HTTP_HOST"] = $_SERVER["SERVER_NAME"] = "localhost";
if ($__r["db"] !== "") {
    // pagine con il database: la facciata di mysqli del prototipo php_mysqli_sqlite, sul database di lavoro
    require $__r["fakedb"];
    FakeDB::$file = $__r["db"];
    FakeDB::$database = $__r["nomedb"];
}
chdir($__r["cartella"]);
ini_set("open_basedir", $__r["radice"]);
$GLOBALS["__file_php_sito"] = $__r["file"];
unset($__r, $argv, $argc);
include $GLOBALS["__file_php_sito"];
"""
# fakedb: inizio (copia della facciata di mysqli di domande-php-mysqli-mock/assets/prototipo-sqlite-template.php:
# non modificarla qui, la ricopia crea_prototipo.py)
FAKEDB_PHP = r'''<?php
/* =====================================================================
 * Prototipo php_mysqli_sqlite per CodeRunner (PHP)
 * La facciata di mysqli (funzioni, classi, controllo delle credenziali) è
 * simulata; le query vengono ESEGUITE DAVVERO su un database SQLite creato
 * dal campo Test, con il client sqlite3 di Jobe (lo stesso delle domande SQL).
 * Gli errori delle query sono quelli di SQLite, così come escono.
 *
 * REQUISITI su Jobe: client sqlite3 nel PATH; proc_open consentito in PHP;
 * estensione PHP mysqli NON caricata (altrimenti "Cannot redeclare").
 *
 * Nota Twig: in questo codice non usare mai due graffe aperte di seguito,
 * né una graffa seguita da cancelletto o percento.
 * ===================================================================== */

define('MYSQLI_ASSOC', 1);
define('MYSQLI_NUM', 2);
define('MYSQLI_BOTH', 3);
define('MYSQLI_REPORT_OFF', 0);
define('MYSQLI_REPORT_ERROR', 1);
define('MYSQLI_REPORT_STRICT', 2);
define('MYSQLI_REPORT_ALL', 255);

class mysqli_sql_exception extends RuntimeException {}

final class FakeDB
{
    const SEP = '#@FAKEDB-SEPARATORE@#';

    // ---- configurazione (impostata dal campo Test con FakeDB::configure) ----
    public static $hosts = ['localhost', '127.0.0.1'];
    public static $port = null;          // null = accetta qualsiasi porta
    public static $user = 'root';
    public static $password = '';
    public static $database = '';       // '*' = qualsiasi nome (controllo tollerante del prototipo php_sito)
    public static $schema = '';          // SQL che crea e popola il database
    public static $dbfile = '';          // file .db allegato; se vuoto, l'unico .db allegato alla domanda
    public static $foreignKeys = true;   // PRAGMA foreign_keys = ON a ogni query
    public static $queries = [];         // facoltativo: query (o /regex/) => risultato forzato
    public static $exceptions = false;   // true = comportamento predefinito di PHP 8.1+
    public static $sqlite = 'sqlite3';   // comando del client

    // ---- stato interno ----
    public static $file = null;
    public static $log = [];
    public static $connectErrno = 0;
    public static $connectError = null;

    public static function configure(array $config)
    {
        foreach ($config as $key => $value) {
            if (!property_exists(self::class, $key) || in_array($key, ['file', 'log'], true)) {
                throw new InvalidArgumentException("FakeDB: opzione sconosciuta '$key'");
            }
            self::${$key} = $value;
        }
        self::prepareDatabase();
    }

    // Crea il database di lavoro: copia del file allegato e/o esecuzione dello schema
    private static function prepareDatabase()
    {
        self::$file = getcwd() . '/fakedb_lavoro.sqlite';
        if (file_exists(self::$file)) {
            unlink(self::$file);
        }
        $sorgente = self::$dbfile;
        if ($sorgente === '') {                       // nessun file indicato: l'unico .db allegato, se c'è
            $allegati = glob('*.db');
            if (count($allegati) > 1) {
                throw new RuntimeException("FakeDB: la domanda ha più file .db allegati, indica quale con 'dbfile'");
            }
            $sorgente = $allegati ? $allegati[0] : '';
        }
        if ($sorgente !== '') {
            if (!copy($sorgente, self::$file)) {
                throw new RuntimeException("FakeDB: file del database non trovato: " . $sorgente);
            }
        }
        if (trim(self::$schema) !== '') {
            $prefisso = self::$foreignKeys ? "PRAGMA foreign_keys = ON;\n" : '';
            $esito = self::cli($prefisso . self::$schema . "\n;\n");
            $errori = self::parseErrors($esito[1]);
            if ($errori) {
                throw new RuntimeException("FakeDB: errore nello schema del test: " . $errori[0][0]);
            }
        } elseif ($sorgente === '') {
            touch(self::$file);
        }
    }

    // Esegue uno script con il client sqlite3 sul database di lavoro: [stdout, stderr]
    public static function cli($script)
    {
        $descrittori = [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']];
        $processo = proc_open([self::$sqlite, self::$file], $descrittori, $pipes);
        if (!is_resource($processo)) {
            throw new RuntimeException('FakeDB: impossibile avviare ' . self::$sqlite);
        }
        fwrite($pipes[0], $script);
        fclose($pipes[0]);
        $uscita = stream_get_contents($pipes[1]);
        fclose($pipes[1]);
        $errori = stream_get_contents($pipes[2]);
        fclose($pipes[2]);
        proc_close($processo);
        return [$uscita, $errori];
    }

    // Righe "Parse error near line N: messaggio" -> [[messaggio, codice], ...]
    public static function parseErrors($stderr)
    {
        $errori = [];
        foreach (preg_split('/\R/', (string)$stderr) as $riga) {
            if (preg_match('/^(?:Parse error|Runtime error|Error)(?: near line \d+)?: (.*?)(?: \((\d+)\))?$/', $riga, $m)) {
                $errori[] = [$m[1], isset($m[2]) && $m[2] !== '' ? (int)$m[2] : 1];
            }
        }
        return $errori;
    }

    // true se apici, virgolette e commenti sono tutti chiusi
    private static function balanced($sql)
    {
        $n = strlen($sql);
        $i = 0;
        while ($i < $n) {
            $c = $sql[$i];
            if ($c === '-' && substr($sql, $i, 2) === '--') {
                $j = strpos($sql, "\n", $i);
                if ($j === false) {
                    return true;
                }
                $i = $j + 1;
                continue;
            }
            if ($c === '/' && substr($sql, $i, 2) === '/*') {
                $j = strpos($sql, '*/', $i + 2);
                if ($j === false) {
                    return false;
                }
                $i = $j + 2;
                continue;
            }
            if ($c === "'" || $c === '"' || $c === '`') {
                $j = strpos($sql, $c, $i + 1);
                if ($j === false) {
                    return false;
                }
                $i = $j + 1;
                continue;
            }
            $i++;
        }
        return true;
    }

    // Prima parola della query (select, insert, ...), saltando spazi e commenti
    public static function verb($sql)
    {
        $s = preg_replace('#^(\s+|--[^\n]*\n?|/\*.*?\*/)*#s', '', (string)$sql);
        return preg_match('/^([a-z]+)/i', $s, $m) ? strtolower($m[1]) : '';
    }

    private static function decodeRows($testo)
    {
        $testo = trim($testo);
        if ($testo === '') {
            return [];
        }
        $dati = json_decode($testo, true);
        if (!is_array($dati)) {                       // più risultati: si tiene il primo
            $pezzi = preg_split('/\]\s*\R\[/', $testo, 2);
            $dati = json_decode($pezzi[0] . ']', true);
        }
        return is_array($dati) ? $dati : [];
    }

    /* Esegue una query dello studente.
     * Restituisce ['error' => [messaggio, codice] o null, 'rows' => [...],
     *              'changes' => n, 'id' => n] */
    public static function execute($sql)
    {
        $script = ".mode json\n" . (self::$foreignKeys ? "PRAGMA foreign_keys = ON;\n" : '');
        $chiusa = self::balanced($sql);
        if ($chiusa) {
            $script .= $sql . "\n;\n.print " . self::SEP . "\nSELECT changes() AS c, last_insert_rowid() AS i;\n";
        } else {
            $script .= $sql . "\n";                   // l'errore lo segnala sqlite3
        }
        list($uscita, $stderr) = self::cli($script);
        $errori = self::parseErrors($stderr);
        $parti = preg_split('/^' . preg_quote(self::SEP, '/') . '\s*$/m', $uscita, 2);
        $meta = isset($parti[1]) ? self::decodeRows($parti[1]) : [];
        return [
            'error' => $errori ? $errori[0] : null,
            'rows' => self::decodeRows($parti[0]),
            'changes' => isset($meta[0]['c']) ? (int)$meta[0]['c'] : 0,
            'id' => isset($meta[0]['i']) ? (int)$meta[0]['i'] : 0,
        ];
    }

    // ---- funzioni di supporto per i test ----

    // Righe di una SELECT sul database di lavoro (valori come stringhe)
    public static function rows($sql)
    {
        $esito = self::execute($sql);
        if ($esito['error']) {
            throw new RuntimeException('FakeDB::rows: ' . $esito['error'][0]);
        }
        return array_map(function ($riga) {
            return array_map(function ($v) {
                return $v === null ? null : (string)$v;
            }, $riga);
        }, $esito['rows']);
    }

    public static function count($tabella)
    {
        $righe = self::rows("SELECT COUNT(*) AS n FROM $tabella");
        return (int)$righe[0]['n'];
    }

    public static function normalize($sql)
    {
        $sql = str_replace('`', '', strtolower(trim((string)$sql)));
        $sql = rtrim($sql, "; \t\r\n");
        $sql = preg_replace('/\s+/', ' ', $sql);
        return preg_replace('/\s*([,=()<>])\s*/', '$1', $sql);
    }

    // Risultato forzato dalla mappa 'queries', se la query vi compare
    public static function lookup($sql)
    {
        $normalized = self::normalize($sql);
        foreach (self::$queries as $pattern => $result) {
            $pattern = (string)$pattern;
            $isRegex = strlen($pattern) > 1 && $pattern[0] === '/';
            $match = $isRegex
                ? preg_match($pattern, $normalized) === 1
                : self::normalize($pattern) === $normalized;
            if ($match) {
                return [true, $result];
            }
        }
        return [false, null];
    }

    public static function checkConnection($host, $user, $password, $database, $port)
    {
        $host = $host ?? 'localhost';
        $user = (string)$user;
        $password = (string)$password;
        $database = (string)$database;

        if (!in_array($host, self::$hosts, true)) {
            return [2002, "php_network_getaddresses: getaddrinfo for $host failed: Name or service not known"];
        }
        if (self::$port !== null && $port !== null && (int)$port !== (int)self::$port) {
            return [2002, 'Connection refused'];
        }
        if ($user !== self::$user || $password !== self::$password) {
            $usingPassword = $password === '' ? 'NO' : 'YES';
            return [1045, "Access denied for user '$user'@'localhost' (using password: $usingPassword)"];
        }
        if ($database !== '' && self::$database !== '*' && $database !== self::$database) {
            return [1049, "Unknown database '$database'"];
        }
        return null;
    }

    public static function executedQueries()
    {
        $out = [];
        foreach (self::$log as $entry) {
            if ($entry[0] === 'query') {
                $out[] = $entry[1];
            }
        }
        return $out;
    }

    public static function connectionClosed()
    {
        foreach (self::$log as $entry) {
            if ($entry[0] === 'close') {
                return true;
            }
        }
        return false;
    }
}

class mysqli
{
    public $connect_errno = 0;
    public $connect_error = null;
    public $errno = 0;
    public $error = '';
    public $affected_rows = 0;
    public $insert_id = 0;
    private $db = '';
    private $connected = false;
    private $closed = false;

    public function __construct($hostname = null, $username = null, $password = null,
                                $database = '', $port = null, $socket = null)
    {
        FakeDB::$log[] = ['connect', $hostname, $username, $password, $database];
        $error = FakeDB::checkConnection($hostname, $username, $password, $database, $port);
        if ($error !== null) {
            $this->connect_errno = $error[0];
            $this->connect_error = $error[1];
            FakeDB::$connectErrno = $error[0];
            FakeDB::$connectError = $error[1];
            if (FakeDB::$exceptions) {
                throw new mysqli_sql_exception($error[1], $error[0]);
            }
            return;
        }
        FakeDB::$connectErrno = 0;
        FakeDB::$connectError = null;
        $this->connected = true;
        $this->db = (string)$database;
    }

    private function ensureUsable()
    {
        if ($this->closed) {
            throw new Error('mysqli object is already closed');
        }
        if (!$this->connected) {
            throw new Error('mysqli object is not fully initialized');
        }
    }

    private function fail($errno, $message)
    {
        $this->errno = $errno;
        $this->error = $message;
        if (FakeDB::$exceptions) {
            throw new mysqli_sql_exception($message, $errno);
        }
        return false;
    }

    public function query($query)
    {
        $this->ensureUsable();
        FakeDB::$log[] = ['query', $query];
        $this->errno = 0;
        $this->error = '';

        if ($this->db === '') {
            return $this->fail(1046, 'No database selected');
        }

        // 1. risultato forzato dal test, se previsto
        list($found, $result) = FakeDB::lookup($query);
        if ($found) {
            if ($result === true) {
                $this->affected_rows = 0;
                return true;
            }
            if (is_int($result)) {
                $this->affected_rows = $result;
                return true;
            }
            if (is_array($result) && isset($result['error'])) {
                return $this->fail($result['error'][0], $result['error'][1]);
            }
            if (is_array($result) && (isset($result['affected']) || isset($result['insert_id']))) {
                $this->affected_rows = $result['affected'] ?? 0;
                $this->insert_id = $result['insert_id'] ?? 0;
                return true;
            }
            $res = new mysqli_result($result);
            $this->affected_rows = $res->num_rows;
            return $res;
        }

        // 2. esecuzione vera su SQLite
        $esito = FakeDB::execute($query);
        if ($esito['error'] !== null) {
            return $this->fail($esito['error'][1], $esito['error'][0]);
        }
        $verbo = FakeDB::verb($query);
        if (in_array($verbo, ['select', 'with', 'values', 'pragma', 'explain'], true)) {
            $res = new mysqli_result($esito['rows']);
            $this->affected_rows = $res->num_rows;
            return $res;
        }
        $this->affected_rows = $esito['changes'];
        if (in_array($verbo, ['insert', 'replace'], true)) {
            $this->insert_id = $esito['id'];
        }
        return true;
    }

    public function select_db($database)
    {
        $this->ensureUsable();
        if (FakeDB::$database !== '*' && $database !== FakeDB::$database) {
            return $this->fail(1049, "Unknown database '$database'");
        }
        $this->db = $database;
        return true;
    }

    public function set_charset($charset)
    {
        $this->ensureUsable();
        return true;
    }

    public function real_escape_string($string)
    {
        $this->ensureUsable();
        return str_replace("'", "''", (string)$string);   // '' vale sia in SQLite sia in MySQL
    }

    public function close()
    {
        $this->ensureUsable();
        $this->closed = true;
        FakeDB::$log[] = ['close'];
        return true;
    }
}

class mysqli_result implements IteratorAggregate
{
    public $num_rows = 0;
    public $field_count = 0;
    private $rows = [];
    private $position = 0;

    public function __construct(array $rows)
    {
        // Come il vero mysqli (query non preparate): tutti i valori arrivano come stringhe
        foreach ($rows as $row) {
            $this->rows[] = array_map(function ($v) {
                return $v === null ? null : (string)$v;
            }, $row);
        }
        $this->num_rows = count($this->rows);
        $this->field_count = $this->num_rows ? count($this->rows[0]) : 0;
    }

    public function fetch_assoc()
    {
        return $this->position < $this->num_rows ? $this->rows[$this->position++] : null;
    }

    public function fetch_row()
    {
        $r = $this->fetch_assoc();
        return $r === null ? null : array_values($r);
    }

    public function fetch_object()
    {
        $r = $this->fetch_assoc();
        return $r === null ? null : (object)$r;
    }

    public function fetch_array($mode = MYSQLI_BOTH)
    {
        $r = $this->fetch_assoc();
        if ($r === null || $mode === MYSQLI_ASSOC) {
            return $r;
        }
        if ($mode === MYSQLI_NUM) {
            return array_values($r);
        }
        $both = [];
        $i = 0;
        foreach ($r as $k => $v) {
            $both[$i++] = $v;
            $both[$k] = $v;
        }
        return $both;
    }

    public function fetch_all($mode = MYSQLI_NUM)
    {
        $all = [];
        while (($r = $this->fetch_array($mode)) !== null) {
            $all[] = $r;
        }
        return $all;
    }

    public function data_seek($offset)
    {
        if ($offset < 0 || $offset >= $this->num_rows) {
            return false;
        }
        $this->position = $offset;
        return true;
    }

    public function free() {}

    public function getIterator(): Iterator
    {
        $rest = array_slice($this->rows, $this->position);
        $this->position = $this->num_rows;
        return new ArrayIterator($rest);
    }
}

// ---- Stile procedurale (i type hint producono gli stessi TypeError del vero mysqli) ----
function mysqli_connect($hostname = null, $username = null, $password = null,
                        $database = '', $port = null, $socket = null)
{
    $conn = new mysqli($hostname, $username, $password, $database, $port, $socket);
    return $conn->connect_errno ? false : $conn;
}
function mysqli_connect_errno() { return FakeDB::$connectErrno; }
function mysqli_connect_error() { return FakeDB::$connectError; }
function mysqli_query(mysqli $mysql, $query) { return $mysql->query($query); }
function mysqli_error(mysqli $mysql) { return $mysql->error; }
function mysqli_errno(mysqli $mysql) { return $mysql->errno; }
function mysqli_select_db(mysqli $mysql, $database) { return $mysql->select_db($database); }
function mysqli_set_charset(mysqli $mysql, $charset) { return $mysql->set_charset($charset); }
function mysqli_real_escape_string(mysqli $mysql, $string) { return $mysql->real_escape_string($string); }
function mysqli_affected_rows(mysqli $mysql) { return $mysql->affected_rows; }
function mysqli_insert_id(mysqli $mysql) { return $mysql->insert_id; }
function mysqli_close(mysqli $mysql) { return $mysql->close(); }
function mysqli_fetch_assoc(mysqli_result $result) { return $result->fetch_assoc(); }
function mysqli_fetch_row(mysqli_result $result) { return $result->fetch_row(); }
function mysqli_fetch_object(mysqli_result $result) { return $result->fetch_object(); }
function mysqli_fetch_array(mysqli_result $result, $mode = MYSQLI_BOTH) { return $result->fetch_array($mode); }
function mysqli_fetch_all(mysqli_result $result, $mode = MYSQLI_NUM) { return $result->fetch_all($mode); }
function mysqli_num_rows(mysqli_result $result) { return $result->num_rows; }
function mysqli_num_fields(mysqli_result $result) { return $result->field_count; }
function mysqli_data_seek(mysqli_result $result, $offset) { return $result->data_seek($offset); }
function mysqli_free_result(mysqli_result $result) { $result->free(); }
function mysqli_report($flags)
{
    FakeDB::$exceptions = (bool)($flags & MYSQLI_REPORT_STRICT);
    return true;
}

/* ======================= fine del mock ======================= */
'''
# fakedb: fine

ERRORE_PHP = re.compile(r"^(PHP )?(Parse error|Fatal error|Warning|Notice|Deprecated|Uncaught)\b.*$", re.M)
PHP_TROPPO_LENTO = "La pagina non finisce entro 5 secondi: c'è un ciclo che non si ferma?"


class ErrorePHP(Exception):
    pass


def radice_sito(soluzione=False):
    """La cartella del sito (dello studente o della soluzione) sul disco."""
    if soluzione:
        cartella = "soluzione"
        if not os.path.isdir(cartella) and SITO_SOLUZIONE is not None:
            for nome, contenuto in SITO_SOLUZIONE["files"].items():
                destinazione = os.path.join(cartella, *[p for p in str(nome).split("/") if p not in ("", ".", "..")])
                os.makedirs(os.path.dirname(destinazione) or cartella, exist_ok=True)
                with open(destinazione, "w", encoding="utf-8") as f:
                    f.write(contenuto)
            os.makedirs(cartella, exist_ok=True)
        return os.path.abspath(cartella)
    return os.path.abspath(os.path.join(CARTELLA, SITO))


USCITE_PHP = {}   # le richieste già eseguite: ogni test che rifà la stessa richiesta non riesegue php


def file_del_database():
    """Il file .db allegato alla domanda (DATABASE.db, oppure l'unico .db allegato)."""
    if os.path.isfile(DATABASE + ".db"):
        return DATABASE + ".db"
    allegati = [f for f in os.listdir(".") if f.lower().endswith(".db")]
    if len(allegati) != 1:
        raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): manca il file %s.db tra i file di supporto." % DATABASE)
    return allegati[0]


def database_di_lavoro(soluzione=False):
    return os.path.abspath("db_soluzione.sqlite" if soluzione else "db_studente.sqlite")


def ripristina_database():
    """All'inizio di ogni test lo studente e la soluzione ripartono dal database allegato; dentro lo stesso
    test le richieste si sommano (un'INSERT del modulo si vede poi nella pagina dell'elenco)."""
    USCITE_PHP.clear()
    if DATABASE:
        origine = file_del_database()
        for soluzione in (False, True):
            shutil.copy(origine, database_di_lavoro(soluzione))


def esegui_php(pagina, get=None, post=None, soluzione=False):
    """Esegue la pagina (percorso dalla cartella del sito) e restituisce quello che stampa,
    con i percorsi del server tolti dai messaggi di errore."""
    if DATABASE:   # con il database ogni richiesta può cambiare i dati: niente risultati riusati
        return esegui_php_davvero(pagina, get, post, soluzione)
    chiave = json.dumps([pagina, get, post, soluzione], sort_keys=True)
    if chiave not in USCITE_PHP:
        USCITE_PHP[chiave] = esegui_php_davvero(pagina, get, post, soluzione)
    return USCITE_PHP[chiave]


def esegui_php_davvero(pagina, get, post, soluzione):
    radice = radice_sito(soluzione)
    pagina = posixpath.normpath(pagina)
    completo = os.path.join(radice, *pagina.split("/"))
    if not os.path.isfile(completo):
        if soluzione:
            raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): la soluzione non ha la pagina %s." % pagina)
        raise ConsegnaIncompleta("Non trovo la pagina %s nel tuo sito." % pagina)
    with open("avvio_php_sito.php", "w", encoding="utf-8") as f:
        f.write(AVVIO_PHP)
    if DATABASE and not os.path.isfile("fakedb_php_sito.php"):
        with open("fakedb_php_sito.php", "w", encoding="utf-8") as f:
            f.write(FAKEDB_PHP)
    dati = {"get": {k: v for k, v in (get or {}).items()}, "post": {k: v for k, v in (post or {}).items()},
            "metodo": "POST" if post is not None else "GET", "pagina": pagina,
            "cartella": os.path.dirname(completo), "radice": radice, "file": os.path.basename(completo),
            "db": database_di_lavoro(soluzione) if DATABASE else "", "fakedb": os.path.abspath("fakedb_php_sito.php"),
            "nomedb": "*" if LASCO and not soluzione else DATABASE}
    with tempfile.NamedTemporaryFile("w", suffix=".json", dir=".", delete=False, encoding="utf-8") as f:
        json.dump(dati, f)
        nome_dati = f.name
    try:
        r = subprocess.run(["php", "-d", "display_errors=stdout", "-d", "html_errors=0", "-d", "log_errors=0",
                            "-d", "error_reporting=E_ALL", "-d", "max_execution_time=5",
                            os.path.abspath("avvio_php_sito.php"), nome_dati],
                           capture_output=True, text=True, timeout=10, cwd=radice)
        uscita = r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        uscita = PHP_TROPPO_LENTO
    finally:
        os.remove(nome_dati)
    uscita = uscita.replace(radice + os.sep, "").replace(radice, "").replace(os.getcwd() + os.sep, "")
    uscita = re.sub(r"(PHP )?Fatal error: +Maximum execution time of \d+ seconds? exceeded.*", PHP_TROPPO_LENTO, uscita)
    return re.sub(r" on line (\d+)", r" alla riga \1", uscita)


def errori_php(uscita):
    """Le righe con un errore o un avviso di PHP nell'uscita di una pagina."""
    errori = [m.group(0).strip() for m in ERRORE_PHP.finditer(uscita)]
    return errori + ([PHP_TROPPO_LENTO] if PHP_TROPPO_LENTO in uscita else [])


def solo_testo(uscita):
    """Il testo che si vede nel browser: senza tag e con gli spazi normalizzati."""
    lettore = Lettore()
    lettore.feed(uscita)
    lettore.close()
    return lettore.radice.testo()


def compatta(uscita):
    """L'uscita senza spazi né a capo, per i confronti (come in php_mysqli_sqlite)."""
    return re.sub(r"\s+", "", uscita)


def descrivi_dati(get=None, post=None):
    dati = post if post is not None else get
    if not dati:
        return "senza dati"
    coppie = []
    for k, v in dati.items():
        for x in (v if isinstance(v, list) else [v]):
            coppie.append("%s=%s" % (k, x))
    return ("con %s " % ("POST" if post is not None else "GET")) + ", ".join(coppie)


def accorcia(t, n=300):
    t = " ".join(t.split())
    return t if len(t) <= n else t[:n] + "…"


def parole(testo):
    """Le parole del testo, minuscole e senza punteggiatura, separate da uno spazio."""
    return " ".join(re.findall(r"\w+", testo.lower()))


def voci_da_cercare(cerca):
    return [str(v) for v in ([cerca] if isinstance(cerca, (str, int, float)) else list(cerca))]


def mancano(voci, uscita):
    """Le voci di cerca che non compaiono nel testo visibile (maiuscole, spazi e punteggiatura non contano)."""
    testo = " %s " % parole(solo_testo(uscita))
    return [v for v in voci if " %s " % parole(v) not in testo]


def confronta(uscita, attesa, come, solo_testo_visibile=False, cerca=None):
    """Problemi tra l'uscita dello studente e quella della soluzione (lista vuota se sono uguali).
    Con cerca si controlla solo che compaiano quei dati; con il controllo tollerante contano solo le parole."""
    errori = errori_php(uscita)
    if LASCO:   # gli avvisi su funzioni vecchie o variabili non usate non fermano la pagina
        errori = [e for e in errori if not e.startswith(("Deprecated", "PHP Deprecated", "Notice", "PHP Notice"))]
    mancanti = []
    if cerca is not None:
        voci = voci_da_cercare(cerca)
        if mancano(voci, attesa):
            raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): la soluzione non mostra %s."
                            % ", ".join("«%s»" % v for v in mancano(voci, attesa)))
        mancanti = mancano(voci, uscita)
        uguali = not mancanti
    elif LASCO:
        uguali = parole(solo_testo(uscita)) == parole(solo_testo(attesa))
    elif solo_testo_visibile:
        uguali = solo_testo(uscita).split() == solo_testo(attesa).split()
    else:
        uguali = compatta(uscita) == compatta(attesa)
    if uguali and not errori:
        return []
    problemi = ["%s la pagina mostra un errore di PHP:" % come] + errori if errori else []
    if mancanti:
        problemi.append("%s nella pagina che si apre non trovo %s." % (come, ", ".join("«%s»" % v for v in mancanti)))
        problemi.append("La tua pagina mostra: «%s»" % accorcia(solo_testo(uscita) or uscita or "(niente)"))
        problemi.append("Un esempio di pagina giusta: «%s»" % accorcia(solo_testo(attesa) or attesa))
    elif not uguali:
        problemi.append("%s la pagina doveva mostrare: «%s»" % (come, accorcia(solo_testo(attesa) or attesa)))
        problemi.append("invece mostra: «%s»" % accorcia(solo_testo(uscita) or uscita or "(niente)"))
        if solo_testo(uscita) == solo_testo(attesa):
            problemi.append("Il testo è lo stesso: cambiano i tag HTML intorno.")
    return problemi


def stessa_uscita(pagina, get=None, post=None, cerca=None):
    """La pagina PHP, eseguita con i dati indicati, stampa la stessa cosa della soluzione (spazi e a capo
    non contano). Esempio: stessa_uscita("risultato.php", post={"nome": "Mario"}).
    Con cerca (un testo o una lista) si controlla solo che compaiano quei dati, come nella soluzione."""
    uscita = esegui_php(file_dello_studente(pagina), *dati_dello_studente(pagina, get, post))
    attesa = esegui_php(pagina, get, post, soluzione=True)
    esito(confronta(uscita, attesa, "Aprendo %s %s" % (pagina, descrivi_dati(get, post)), cerca=cerca))


def stesso_testo(pagina, get=None, post=None, cerca=None):
    """Come stessa_uscita, ma confronta solo il testo visibile: i tag HTML possono essere diversi."""
    uscita = esegui_php(file_dello_studente(pagina), *dati_dello_studente(pagina, get, post))
    attesa = esegui_php(pagina, get, post, soluzione=True)
    esito(confronta(uscita, attesa, "Aprendo %s %s" % (pagina, descrivi_dati(get, post)), solo_testo_visibile=True,
                    cerca=cerca))


def php_senza_errori(pagina, get=None, post=None):
    """La pagina PHP, eseguita con i dati indicati, non stampa errori né avvisi di PHP."""
    errori = errori_php(esegui_php(file_dello_studente(pagina), *dati_dello_studente(pagina, get, post)))
    if DATABASE:   # la stessa richiesta sulla soluzione, perché i due database restino confrontabili
        esegui_php(pagina, get, post, soluzione=True)
    esito(["Aprendo %s %s PHP segnala:" % (pagina, descrivi_dati(get, post))] + errori if errori else [])


def righe_del_database(sql, soluzione=False):
    """Le righe di una SELECT sul database di lavoro (dello studente o della soluzione), come testi."""
    if not DATABASE:
        raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): stessa_tabella serve il parametro database.")
    r = subprocess.run(["sqlite3", database_di_lavoro(soluzione)], input=".mode json\n" + sql.strip().rstrip(";") + ";\n",
                       capture_output=True, text=True, timeout=10)
    if r.stderr.strip():
        raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): la query «%s» non va: %s" % (sql, r.stderr.strip()))
    righe = json.loads(r.stdout) if r.stdout.strip() else []
    return [["NULL" if v is None else str(v) for v in riga.values()] for riga in righe]


def stessa_tabella(sql):
    """Dopo le richieste dello stesso test (per esempio un invia che fa un'INSERT), la SELECT indicata dà le
    stesse righe sul database dello studente e su quello della soluzione: come guardare phpMyAdmin.
    Esempio: invia("iscrizione.html", {"nome": "Mario"}) e poi stessa_tabella("SELECT Nome FROM Iscritti ORDER BY Id")."""
    attese = righe_del_database(sql, soluzione=True)
    trovate = righe_del_database(sql)
    norma = (lambda v: " ".join(v.lower().split())) if LASCO else (lambda v: v)
    if [[norma(v) for v in r] for r in trovate] == [[norma(v) for v in r] for r in attese]:
        esito([])
        return
    mostra = lambda righe: " | ".join(", ".join(r) for r in righe[:6]) + (" | …" if len(righe) > 6 else "") if righe else "(nessuna riga)"
    quante = lambda n: "1 riga" if n == 1 else "%d righe" % n
    esito(["Nel database, «%s» doveva dare %s: %s" % (sql.strip(), quante(len(attese)), mostra(attese)),
           "invece dà %s: %s" % (quante(len(trovate)), mostra(trovate))])


def carica_uscita(uscita, pagina):
    """Rende l'uscita di una pagina PHP quella da controllare con le altre funzioni (testo, almeno, ...)."""
    global PAGINA_SCELTA, LETTORE, ELEMENTI
    fatali = [e for e in errori_php(uscita) if e.startswith(("Parse error", "Fatal error", "PHP Parse", "PHP Fatal",
                                                              "Uncaught", PHP_TROPPO_LENTO))]
    if fatali:
        raise ConsegnaIncompleta("La pagina %s si ferma con un errore di PHP: %s" % (pagina, fatali[0]))
    PAGINA_SCELTA = nel_sito(pagina)
    LETTORE = Lettore()
    LETTORE.feed(uscita)
    LETTORE.close()
    ELEMENTI = LETTORE.elementi


def usa_uscita(pagina, get=None, post=None):
    """Esegue la pagina PHP con i dati indicati: i controlli che seguono guardano quello che stampa.
    Esempio: usa_uscita("elenco.php", get={"genere": "giallo"}) e poi almeno(3, "li")."""
    if DATABASE:
        esegui_php(pagina, get, post, soluzione=True)
    get, post = dati_dello_studente(pagina, get, post)
    pagina = file_dello_studente(pagina)
    carica_uscita(esegui_php(pagina, get, post), pagina)


def contiene(*parole):
    """Il testo visibile della pagina che si sta controllando contiene tutte le parole indicate
    (maiuscole e spazi non contano)."""
    testo_pagina = " ".join(LETTORE.radice.testo().lower().split())
    mancanti = [p for p in parole if " ".join(str(p).lower().split()) not in testo_pagina]
    esito(["Nella pagina non c'è «%s»." % p for p in mancanti])


def campi_del_modulo(modulo, elementi=None):
    """I campi del modulo con il loro name: [(elemento, name)]."""
    return [(e, e.attributi.get("name", "")) for e in (ELEMENTI if elementi is None else elementi)
            if e.tag in ("input", "select", "textarea", "button") and modulo in e.antenati()]


def tipo_campo(e):
    if e.tag in ("select", "textarea"):
        return e.tag
    return (e.attributi.get("type") or ("submit" if e.tag == "button" else "text")).strip().lower()


def nomi_da_compilare(campi):
    """I name dei campi che si compilano (non i pulsanti né i campi nascosti), nell'ordine, senza doppi."""
    nomi = []
    for e, n in campi:
        if n and n not in nomi and tipo_campo(e) not in ("hidden", "submit", "button", "reset", "image", "file"):
            nomi.append(n)
    return nomi


def etichetta(nome, campi, elementi):
    """Il testo dell'etichetta del campo (label con for, label intorno o placeholder), in parole."""
    e = next((e for e, n in campi if n == nome), None)
    if e is None:
        return ""
    ident = e.attributi.get("id")
    for x in elementi:
        if x.tag == "label" and ((ident and x.attributi.get("for") == ident) or x in e.antenati()):
            if parole(x.testo()):
                return parole(x.testo())
    return parole(e.attributi.get("placeholder", ""))


def modulo_della_soluzione(pagina, numero):
    """(campi, elementi) del modulo della soluzione nella pagina, oppure None."""
    testo_pagina = SITO_SOLUZIONE["files"].get(pagina, "") if SITO_SOLUZIONE else ""
    if not testo_pagina:
        return None
    elementi = leggi_html(testo_pagina).elementi
    moduli = [e for e in elementi if e.tag == "form"]
    if len(moduli) < numero:
        return None
    return campi_del_modulo(moduli[numero - 1], elementi), elementi


def mappa_campi(nomi, campi_sol, el_sol, campi_stu, el_stu):
    """Controllo tollerante: per ogni name della traccia, il name che lo studente usa per lo stesso campo
    (lo stesso name, poi senza maiuscole, poi la stessa etichetta, poi la stessa posizione nel modulo)."""
    da_stu = nomi_da_compilare(campi_stu)
    tutti_stu = {n for _, n in campi_stu if n}
    mappa = {}
    for nome in nomi:
        if nome in tutti_stu:
            mappa[nome] = nome
    for nome in nomi:
        if nome in mappa:
            continue
        liberi = [n for n in da_stu if n not in mappa.values()]
        simile = next((n for n in liberi if n.lower() == nome.lower()), None)
        if simile is None:
            et = etichetta(nome, campi_sol, el_sol)
            simile = next((n for n in liberi if et and etichetta(n, campi_stu, el_stu) == et), None)
        if simile is not None:
            mappa[nome] = simile
    da_sol = nomi_da_compilare(campi_sol)
    rimasti_sol = [n for n in da_sol if n in nomi and n not in mappa]
    rimasti_stu = [n for n in da_stu if n not in mappa.values() and n not in nomi]
    for nome, suo in zip(rimasti_sol, rimasti_stu):
        mappa[nome] = suo
    return mappa


def valore_per_lo_studente(valore, nome_sol, campi_sol, nome_stu, campi_stu):
    """Il valore da inviare nel campo dello studente: per caselle, pulsanti di opzione e menù si sceglie la
    sua opzione che corrisponde a quella della traccia (stesso valore, stesso testo o stessa posizione)."""
    if isinstance(valore, list):
        return [valore_per_lo_studente(v, nome_sol, campi_sol, nome_stu, campi_stu) for v in valore]
    sol = [e for e, n in campi_sol if n == nome_sol]
    stu = [e for e, n in campi_stu if n == nome_stu]
    if not sol or not stu:
        return valore
    if tipo_campo(stu[0]) in ("checkbox", "radio"):
        valori_stu = [e.attributi.get("value", "on") for e in stu]
        if valore in valori_stu:
            return valore
        valori_sol = [e.attributi.get("value", "on") for e in sol]
        i = valori_sol.index(valore) if valore in valori_sol else 0
        return valori_stu[i] if i < len(valori_stu) else valori_stu[0]
    if stu[0].tag == "select" and sol[0].tag == "select":
        opz_stu = [o for o in stu[0].figli if o.tag == "option"]
        opz_sol = [o for o in sol[0].figli if o.tag == "option"]
        valore_di = lambda o: o.attributi.get("value", o.testo())
        if valore in [valore_di(o) for o in opz_stu]:
            return valore
        scelta = next((o for o in opz_sol if valore_di(o) == valore), None)
        if scelta is not None:
            stessa = next((o for o in opz_stu if parole(o.testo()) == parole(scelta.testo())), None)
            if stessa is not None:
                return valore_di(stessa)
            i = opz_sol.index(scelta)
            if i < len(opz_stu):
                return valore_di(opz_stu[i])
    return valore


def modulo_numero(numero):
    moduli = trova("form")
    if not moduli:
        raise ConsegnaIncompleta("Nella pagina %s non c'è nessun modulo (<form>)." % dal_sito(PAGINA_SCELTA))
    if len(moduli) < numero:
        raise ConsegnaIncompleta("Nella pagina %s ci sono solo %d moduli." % (dal_sito(PAGINA_SCELTA), len(moduli)))
    return moduli[numero - 1]


def richiesta_del_modulo(pagina, dati, numero=1, soluzione=False):
    """Compila il modulo della pagina come farebbe il browser e restituisce (pagina di arrivo, get, post,
    problemi). I campi indicati in dati prendono quei valori; gli altri quelli che il browser invierebbe."""
    global PAGINA_SCELTA, LETTORE, ELEMENTI
    if soluzione:
        testo_pagina = SITO_SOLUZIONE["files"].get(pagina, "") if SITO_SOLUZIONE else ""
        if not testo_pagina:
            raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): la soluzione non ha la pagina %s." % pagina)
        PAGINA_SCELTA = nel_sito(pagina)
        LETTORE = Lettore()
        LETTORE.feed(testo_pagina)
        LETTORE.close()
        ELEMENTI = LETTORE.elementi
    else:
        usa_pagina(pagina)
    modulo = modulo_numero(numero)
    metodo = (modulo.attributi.get("method") or "get").strip().lower()
    azione = (modulo.attributi.get("action") or "").strip()
    problemi = []
    if metodo not in ("get", "post"):
        problemi.append('Riga %d: method="%s" non esiste: si usa get o post.' % (modulo.riga, metodo))
        metodo = "get"
    if azione:
        problema = None if soluzione else problema_indirizzo(azione)   # la soluzione ha i suoi file
        if problema:
            problemi.append('Riga %d: action="%s" %s.' % (modulo.riga, azione, problema))
            return None, None, None, problemi
        arrivo = dal_sito(risolvi(azione))
    else:
        arrivo = pagina
    campi = campi_del_modulo(modulo)
    nomi = {n for _, n in campi if n}
    if LASCO and not soluzione:
        della_soluzione = modulo_della_soluzione(pagina, numero)
        if della_soluzione:
            campi_sol, el_sol = della_soluzione
            mappa = mappa_campi(list(dati), campi_sol, el_sol, campi, ELEMENTI)
            dati = {mappa.get(k, k): valore_per_lo_studente(v, k, campi_sol, mappa.get(k, k), campi)
                    for k, v in dati.items()}
    for nome in dati:
        if nome not in nomi:
            simili = [n for n in nomi if n.lower() == nome.lower()]
            problemi.append('Nel modulo non c\'è un campo con name="%s"%s.'
                            % (nome, " (c'è name=\"%s\": maiuscole e minuscole contano)" % simili[0] if simili else ""))
    if problemi:
        return None, None, None, problemi
    inviati = {}

    def aggiungi(nome, valore):
        if nome.endswith("[]"):
            inviati.setdefault(nome[:-2], []).append(valore)
        else:
            inviati[nome] = valore

    for e, nome in campi:
        if not nome or nome in dati or "disabled" in e.attributi:
            continue
        tipo = (e.attributi.get("type") or ("submit" if e.tag == "button" else "text")).lower()
        if tipo in ("submit", "button", "reset", "image", "file"):
            continue
        if tipo in ("checkbox", "radio"):
            if "checked" in e.attributi:
                aggiungi(nome, e.attributi.get("value", "on"))
        elif e.tag == "select":
            opzioni = [o for o in e.figli if o.tag == "option"]
            scelta = next((o for o in opzioni if "selected" in o.attributi), opzioni[0] if opzioni else None)
            if scelta is not None:
                aggiungi(nome, scelta.attributi.get("value", scelta.testo()))
        elif e.tag == "textarea":
            aggiungi(nome, e.testo())
        else:
            aggiungi(nome, e.attributi.get("value", ""))
    for nome, valore in dati.items():
        if nome.endswith("[]"):
            inviati[nome[:-2]] = valore if isinstance(valore, list) else [valore]
        else:
            inviati[nome] = valore
    if metodo == "post":
        return arrivo, {}, inviati, []
    return arrivo, inviati, None, []


def invio_del_modulo(pagina, dati, numero, soluzione):
    arrivo, get, post, problemi = richiesta_del_modulo(pagina, dati, numero, soluzione)
    if problemi:
        return None, None, problemi
    if not arrivo.lower().endswith(".php"):
        return arrivo, None, ["Il modulo invia i dati a %s, che non è una pagina PHP: nessuno li legge." % arrivo]
    return arrivo, esegui_php(arrivo, get, post, soluzione), []


def invia(pagina, dati, numero=1, cerca=None):
    """Compila il modulo della pagina con i dati (name -> valore), lo invia con il suo method alla pagina
    del suo action, e confronta quello che stampa con la stessa cosa fatta sulla soluzione.
    Esempio: invia("index.html", {"nome": "Mario", "eta": "17"}).
    Con cerca (un testo o una lista) si controlla solo che la pagina di arrivo mostri quei dati:
    invia("index.html", {"nome": "Mario", "eta": "17"}, cerca=["Mario", "minorenne"])."""
    arrivo, uscita, problemi = invio_del_modulo(pagina, dati, numero, soluzione=False)
    if problemi:
        esito(problemi)
        return
    arrivo_s, attesa, problemi_s = invio_del_modulo(pagina, dati, numero, soluzione=True)
    if problemi_s:
        raise ErrorePHP("Errore nella domanda (avvisa l'insegnante): " + " ".join(problemi_s))
    come = "Inviando il modulo di %s con %s" % (pagina, ", ".join("%s=%s" % kv for kv in dati.items()) or "i campi vuoti")
    esito(confronta(uscita, attesa, come, cerca=cerca))


def usa_invio(pagina, dati, numero=1):
    """Invia il modulo della pagina con i dati: i controlli che seguono guardano la pagina di arrivo."""
    arrivo, uscita, problemi = invio_del_modulo(pagina, dati, numero, soluzione=False)
    if problemi:
        raise ConsegnaIncompleta(" ".join(problemi))
    if DATABASE:
        invio_del_modulo(pagina, dati, numero, soluzione=True)
    carica_uscita(uscita, arrivo)


def modulo(azione=None, metodo=None, campi=(), numero=1):
    """Il modulo (il primo, o quello indicato da numero) invia i dati alla pagina azione con il metodo
    indicato e ha i campi con i name indicati. Esempio: modulo("risultato.php", "post", ["nome", "eta"])."""
    m = modulo_numero(numero)
    problemi = []
    if metodo:
        usato = (m.attributi.get("method") or "get").strip().lower()
        if usato != metodo.lower():
            if m.attributi.get("method"):
                problemi.append('Riga %d: il modulo usa method="%s", ma deve inviare i dati con %s.'
                                % (m.riga, usato, metodo.upper()))
            else:
                problemi.append("Riga %d: il modulo non ha method, quindi invia i dati con GET: qui ci vuole %s."
                                % (m.riga, metodo.upper()))
    if azione:
        scritta = (m.attributi.get("action") or "").strip()
        if not scritta:
            problemi.append("Riga %d: il modulo non ha action: deve inviare i dati a %s." % (m.riga, azione))
        else:
            problema = problema_indirizzo(scritta)
            if problema:
                problemi.append('Riga %d: action="%s" %s.' % (m.riga, scritta, problema))
            elif LASCO:
                if azione.lower().endswith(".php") and not risolvi(scritta).lower().endswith(".php"):
                    problemi.append('Riga %d: action="%s" porta a %s, che non è una pagina PHP: nessuno legge i dati.'
                                    % (m.riga, scritta, dal_sito(risolvi(scritta))))
            elif risolvi(scritta) != nel_sito(azione):
                problemi.append('Riga %d: action="%s" porta a %s, ma i dati vanno a %s.'
                                % (m.riga, scritta, dal_sito(risolvi(scritta)), azione))
    campi_stu = campi_del_modulo(m)
    nomi = [n for _, n in campi_stu]
    if LASCO and campi:
        della_soluzione = modulo_della_soluzione(PAGINA_TRACCIA or dal_sito(PAGINA_SCELTA), numero)
        if della_soluzione:
            mappa = mappa_campi(list(campi), della_soluzione[0], della_soluzione[1], campi_stu, ELEMENTI)
            campi = [mappa.get(n, n) for n in campi]
    for nome in campi:
        if nome not in nomi:
            simili = [n for n in nomi if n.lower() == nome.lower()]
            problemi.append('Nel modulo manca il campo con name="%s"%s.'
                            % (nome, " (c'è name=\"%s\": maiuscole e minuscole contano)" % simili[0] if simili else ""))
    esito(problemi)


def esegui_test(codice):
    global PROBLEMI_DEL_TEST, PAGINA_DEI_PASSI
    if ERRORE_CONSEGNA:
        print(ERRORE_CONSEGNA)
        return
    PROBLEMI_DEL_TEST = []
    PAGINA_DEI_PASSI = None
    for elenco in (PASSI, RISPOSTE_PROMPT, CASUALI):
        elenco.clear()
    try:
        ripristina_database()
        usa_pagina(dal_sito(PAGINA_PRINCIPALE))   # ogni test riparte dalla pagina principale
        exec(codice, globals())
        if PASSI:
            esito(esegui_passi())
        finale = ""
    except ConsegnaIncompleta as errore:
        finale = str(errore)
    except ErrorePHP as errore:
        finale = str(errore)
    except Exception as errore:
        finale = "Errore nel controllo (avvisa l'insegnante): %s" % errore
    problemi = PROBLEMI_DEL_TEST + ([finale] if finale else [])
    PROBLEMI_DEL_TEST = None
    print("\n".join(problemi) if problemi else "OK")


# ------------------------------------------------------------ i test della domanda
{% for TEST in TESTCASES %}
esegui_test("""{{ TEST.testcode | e('py') }}""")
{% if not loop.last %}print(SEPARATORE)
{% endif %}
{% endfor %}
