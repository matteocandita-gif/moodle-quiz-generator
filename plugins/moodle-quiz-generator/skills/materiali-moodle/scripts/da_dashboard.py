#!/usr/bin/env python3
"""Dal database della dashboard «Bozze dei quiz» alla specifica di crea_xml.py e
all'impaginazione di crea_mbz.py. Nessuna ritrascrizione a mano: tutto quello che
finisce in Moodle è scritto nella dashboard con le convenzioni di formato-consegna.md.

Uso:
    python3 da_dashboard.py EXPORT QUIZ_ID USCITA [--preset=esercitazione|verifica] [--salta-coderunner]
                            [--varianti=a[,b...]]

EXPORT   cartella con l'esportazione del database (su file: dati_dashboard.py, strumenti-dashboard.md):
         EXPORT/quiz/QUIZ_ID.json e EXPORT/quiz/QUIZ_ID/domande/*.json
USCITA   cartella dove scrivere specifica.txt e impaginazione.json

Le righe CodeRunner JavaScript vanno in USCITA/specifica-js.txt, nel formato della skill
domande-coderunner-js: le sezioni del campo «Soluzione e test» più nome, testo, punti e note.
Le righe CodeRunner SQL vanno in USCITA/specifica-sql.txt, nel formato della skill
domande-coderunner-sql, con i database del quiz (campo `database`: {nome: script SQL}) in testa.
Le righe CodeRunner PHP vanno in USCITA/specifica-php.txt, nel formato di domande-php-mysqli-mock (prototipo
php_mysqli_sqlite), con disclaimer, normalizzazione dell'output e FakeDB::configure aggiunti; gli output
attesi non scritti restano @@CALCOLA@@ e li calcola php_attesi.py.
Le consegne con controllo automatico e i siti con l'editor (CodeRunner html_con_file), gli esercizi con
controllo (CodeRunner css_con_test) e le corrispondenze, che crea_xml.py non gestisce, vanno direttamente in
USCITA/domande-dirette.xml.
Tutta la catena (XML, XML CodeRunner, unione, controllo, .mbz) la esegue genera_quiz.py.

Si ferma con l'elenco degli errori se una riga non rispetta le convenzioni.
--salta-coderunner  lascia fuori le righe CodeRunner di linguaggi non gestiti (si producono con le loro
                    skill e si uniscono con unisci_xml.py).
--varianti=a        verifiche ripetibili: converte solo le varianti indicate (lettera finale della posizione:
                    T1a, Q3a…); le righe senza tag restano tutte. Serve quando le altre varianti non sono ancora
                    scritte: la variante «a» si genera subito, la «b» e la «c» quando servono (recupero).

Nomi e categoria: con una lezione numerica «L<lezione> - <pos> - …» e «Lezione <lezione> - <argomento>»;
con una lezione non numerica (le verifiche, per esempio «V5R», o un codice automatico come «4K7») «V5R - <pos> - …» e «V5R - <argomento>».
"""
import base64
import glob
import json
import os
import re
import urllib.parse
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moodle_lib import CAMPO_RE, cdata, esc_xml, espandi_codice, xml_categoria, percorso_categoria  # noqa: E402

# ---------------------------------------------------------------- catalogo (stesso della dashboard)
# tipologia -> (tipo Moodle, prefisso del nome)
CATALOGO = {
    "istruzioni": ("description", ""), "comelavoriamo": ("description", ""),
    "paginablocco": ("description", "Spiegazione"),
    "vf": ("truefalse", ""), "multipla": ("multichoice", ""), "crocette": ("multichoice", ""),
    "breve": ("shortanswer", ""), "corrispondenza": ("matching", ""),
    "cloze_testo": ("cloze", ""), "ordine": ("cloze", ""), "teoria_aperta": ("essay", ""),
    "esempio_svolto": ("cloze", "Esempio svolto"), "tracciamento": ("cloze", "Tracciamento"),
    "lettura_output": ("cloze", "Tracciamento"), "trova_errore": ("multichoice", "Trova l'errore"),
    "compl_campi": ("cloze", "Completamento"), "guidato": ("cloze", "Esempio guidato"),
    "debug_motivazione": ("essay", "Debug"), "esercizio_libero": ("essay", "Esercizio libero"),
    "consegna_file": ("essay", "Consegna"),
}
# domande di lettura: lo studente risponde leggendo il codice, senza eseguirlo. Nella traccia
# il codice JavaScript, PHP, SQL e HTML diventa non eseguibile (rendi_non_eseguibile di moodle_lib);
# ```js esempio lo lascia com'è (codice di riferimento), ```js leggere lo chiede in ogni tipologia.
LETTURA = {"tracciamento", "lettura_output", "trova_errore", "teoria_aperta", "debug_motivazione"}
LINGUE_LETTURA = {"js", "javascript", "php", "sql", "html"}


def marca_lettura(tr):
    """Aggiunge «leggere» ai blocchi di codice della traccia di una domanda di lettura."""
    def sost(m):
        parole = m.group(1).split()
        if parole and parole[0].lower() in LINGUE_LETTURA and not (
                {"esempio", "leggere", "anteprima", "risultato", "semplice"} & set(parole)):
            return "```" + " ".join(parole + ["leggere"])
        return m.group(0)
    return re.sub(r"(?m)^```(\S.*)$", sost, tr)


# consegna di un file: domanda aperta senza testo da scrivere, con un file da caricare (correzione a mano)
CONSEGNA_FILE = {"responseformat": "noinline", "responserequired": "0", "attachments": "1",
                 "attachmentsrequired": "1", "filetypeslist": ".html .htm .css"}
CODERUNNER = {"compl_eseguito", "scrittura_scheletro", "debug_msg", "debug_silenzioso", "prog_completo",
              "funzione", "prog_dati", "prog_random", "query", "create_tabelle", "query_due_passi",
              "vincoli", "pagina_php", "campo_prova", "consegna_auto", "esercizio_controllo", "sito_html", "sito_php",
              "consegna_php"}
# consegna di un file con controllo automatico (prototipo html_con_file): la scrive direttamente questo script
CR_CONSEGNA = {"consegna_auto"}
# sito scritto con l'editor (prototipo html_con_file, interfaccia html_sito) o, per consegna_php, consegnato come
# .zip allegato (prototipo php_sito senza editor): li scrive direttamente questo script
CR_SITO = {"sito_html", "sito_php", "consegna_php"}
CR_SITO_PHP = {"sito_php", "consegna_php"}
# esercizio con controllo automatico del codice scritto nella casella (prototipo css_con_test, stesso template
# di html_con_file): la scrive direttamente questo script
CR_CONTROLLO = {"esercizio_controllo"}
# prefissi del nome per le tipologie CodeRunner (come nel catalogo della dashboard)
PREFISSI_CR = {"compl_eseguito": "Completamento", "scrittura_scheletro": "Scrivere", "debug_msg": "Debug",
               "debug_silenzioso": "Debug", "prog_completo": "Scrivere", "funzione": "Scrivere",
               "prog_dati": "Scrivere", "prog_random": "Scrivere", "query": "Scrivere",
               "create_tabelle": "Scrivere", "query_due_passi": "Scrivere", "vincoli": "Esercizio",
               "pagina_php": "Scrivere", "campo_prova": "Campo di prova",
               "consegna_auto": "Consegna", "esercizio_controllo": "Scrivere", "sito_html": "Sito", "sito_php": "Sito PHP",
               "consegna_php": "Consegna PHP"}
CR_SQL = {"query", "create_tabelle", "query_due_passi", "vincoli", "campo_prova"}
CR_PHP = {"pagina_php"}
# tipologie tolte dal plugin nella 0.15.0, che i quiz vecchi hanno ancora: che cosa usare al loro posto
TIPOLOGIE_TOLTE = {"libero_html": "«Sito con l'editor» (sito_html) o «Esercizio con controllo» (esercizio_controllo, risposta: html)",
                   "libero_css": "«Esercizio con controllo» (esercizio_controllo, risposta: css) o «Sito con l'editor» (sito_html)"}
# tipi di quiz in cui la pagina del blocco è un ripasso e non una spiegazione nuova
TIPI_RIPASSO = {"RT", "ER"}
# tipi di quiz in cui la pagina del blocco è teoria da studiare prima delle domande
TIPI_TEORIA = {"SD"}
PRESET_MBZ = {"ED": "esercitazione", "EDT": "esercitazione", "EP": "esercitazione", "ER": "esercitazione", "RT": "esercitazione",
              "V": "verifica", "VT": "verifica", "SD": "studio"}


def e_verifica(quiz):
    """Verifica con un preset: V, VT, oppure un tipo del docente («mio-…») con impostazioni da verifica (stessa regola
    della pagina, verificaPreset)."""
    tipo = str(quiz.get("tipoQuiz") or "")
    return tipo in ("V", "VT") or (tipo.startswith("mio-") and quiz.get("presetMbz") == "verifica")


# ---------------------------------------------------------------- stile HTML (materiali-moodle)
FONT = ("font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; max-width: 900px; "
        "margin: 0 auto; color: #333333; line-height: 1.6;")
H1S = "color: #2c3e50; border-bottom: 3px solid #e74c3c; padding-bottom: 10px;"
H2S = "color: #c0392b; margin-top: 30px;"
LISTS = "margin: 0 0 12px;"
BOX = {"blu": ("#c9daf8", "#6d9eeb", "#1c4587"), "giallo": ("#fff2cc", "#f1c232", "#7f6000"),
       "verde": ("#d9ead3", "#93c47d", "#274e13"), "arancio": ("#f9cb9c", "#e69138", "#783f04"),
       "rosso": ("#f4cccc", "#e06666", "#660000")}
TH = "border: 1px solid #999999; padding: 4px 8px; background-color: #eeeeee; text-align: left;"
TD = "border: 1px solid #999999; padding: 4px 8px; background-color: #ffffff;"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def img_html(alt, nome):
    """![testo alternativo](nome.png) -> immagine del testo della domanda. Il file lo incorpora nell'XML
    allega_immagini.py (cartella --immagini di genera_quiz.py); nell'XML si riferisce con @@PLUGINFILE@@."""
    if "/" in nome or "\\" in nome:
        raise ValueError("immagine «%s»: scrivere solo il nome del file, senza cartella" % nome)
    return ('<img src="@@PLUGINFILE@@/%s" alt="%s" style="max-width: 100%%; height: auto;">'
            % (urllib.parse.quote(nome), esc(alt).replace('"', "&quot;")))


# [testo](sito-scuola.zip): un file da scaricare allegato alla domanda (come le immagini); [testo](https://…): un sito
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
FILE_SCARICABILE_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.(zip|html|htm|css|js|txt|pdf|png|jpg|jpeg|gif|svg|docx|xlsx)")


def link_html(testo, destinazione):
    """[testo](file.zip) -> link per scaricare un file allegato al testo della domanda. Il file lo incorpora
    nell'XML allega_immagini.py (cartella --immagini di genera_quiz.py), come le immagini; forcedownload fa
    scaricare anche le pagine .html invece di aprirle. [testo](https://…) -> link a un sito, in una scheda nuova."""
    if re.match(r"https?://", destinazione):
        return '<a href="%s" target="_blank">%s</a>' % (esc(destinazione).replace('"', "&quot;"), esc(testo))
    if not FILE_SCARICABILE_RE.fullmatch(destinazione):
        raise ValueError("link «%s»: scrivere solo il nome del file da scaricare, senza cartelle né spazi "
                         "(es. sito-scuola.zip), oppure un indirizzo completo https://…" % destinazione)
    return '<a href="@@PLUGINFILE@@/%s?forcedownload=1">%s</a>' % (urllib.parse.quote(destinazione), esc(testo))


def inl(t):
    """Testo in linea: `codice`, **grassetto**, *corsivo*, ![immagine](file.png), [file da scaricare](file.zip).
    I campi Cloze restano così come sono."""
    campi = []

    def tieni(m):
        campi.append(m.group(0))
        return "\x00%d\x00" % (len(campi) - 1)

    def tieni_img(m):
        campi.append(img_html(m.group(1), m.group(2)))
        return "\x00%d\x00" % (len(campi) - 1)
    def tieni_link(m):
        campi.append(link_html(m.group(1), m.group(2)))
        return "\x00%d\x00" % (len(campi) - 1)
    t = CAMPO_RE.sub(tieni, t)
    t = IMG_RE.sub(tieni_img, t)
    t = LINK_RE.sub(tieni_link, t)
    # grassetto che contiene un codice in linea (**dentro `<body>`**): i segni ** diventano segnaposto prima di
    # separare il codice, così il grassetto può attraversarlo
    t = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", lambda m: "\x02" + m.group(1) + "\x03" if "`" in m.group(1) else m.group(0), t)
    out = ""
    for p in re.split(r"(`[^`]+`)", t):
        if len(p) > 2 and p[0] == "`" and p[-1] == "`":
            out += '<span style="font-family: monospace;">%s</span>' % esc(p[1:-1])
        else:
            s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc(p))
            s = re.sub(r"__(.+?)__", r"<u>\1</u>", s)
            out += re.sub(r"(?<![*\w])\*([^*\s][^*]*)\*(?![*\w])", r"<em>\1</em>", s)
    out = out.replace("\x02", "<strong>").replace("\x03", "</strong>")
    return re.sub(r"\x00(\d+)\x00", lambda m: campi[int(m.group(1))], out)


def P(t, style=""):
    # \x01 = a capo dentro il paragrafo (leggi_blocchi): diventa <br>, come nell'anteprima della dashboard
    return "<p%s>%s</p>" % (' style="%s"' % style if style else "", inl(t).replace("\x01", "<br>\n"))


# ---------------------------------------------------------------- Markdown -> blocchi
OPZ_RE = re.compile(r"^\s*([(\[])\s*(x)?\s*(-?\d+(?:[.,]\d+)?)?\s*%?\s*([)\]])\s+(.*)$")


class Elenco(list):
    """Le voci di un elenco. inizio: il numero della prima voce di un elenco numerato, così un elenco interrotto da un
    paragrafo, un codice o un titolo riprende dal numero scritto nella traccia (<ol start="…">)."""
    inizio = 1


def celle_tabella(riga):
    """Le celle di una riga di tabella «| a | b |». Una barra dentro un codice in linea (`a || b`) o dentro un campo
    Cloze non separa le celle."""
    tenute = []

    def tieni(m):
        tenute.append(m.group(0))
        return "\x04%d\x04" % (len(tenute) - 1)
    riga = re.sub(r"`[^`\n]+`", tieni, CAMPO_RE.sub(tieni, riga))
    celle = [c.strip() for c in riga.strip().strip("|").split("|")]
    # due giri: un campo Cloze può stare dentro un codice in linea
    for _ in range(2):
        celle = [re.sub(r"\x04(\d+)\x04", lambda m: tenute[int(m.group(1))], c) for c in celle]
    return celle


def leggi_blocchi(src):
    """Restituisce una lista di blocchi (tipo, dati). Tipi: h1 h2 h3 p ul ol code table box opzioni."""
    L = (src or "").replace("\r", "").split("\n")
    out, i = [], 0
    while i < len(L):
        ln = L[i]
        if ln.startswith("```"):
            lang = ln[3:].strip() or "html"
            buf = []
            i += 1
            while i < len(L) and not L[i].startswith("```"):
                buf.append(L[i])
                i += 1
            i += 1
            out.append(("code", (lang, "\n".join(buf))))
            continue
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^:::(\w+)\s*(.*)$", ln)
        if m:
            col, titolo, buf, livello = m.group(1), m.group(2).strip(), [], 1
            i += 1
            while i < len(L):
                if re.match(r"^:::\w", L[i]):
                    livello += 1
                elif L[i].strip() == ":::":
                    livello -= 1
                    if livello == 0:
                        break
                buf.append(L[i])
                i += 1
            i += 1
            out.append(("box", (col, titolo, leggi_blocchi("\n".join(buf)))))
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", ln)
        if m:
            out.append(("h%d" % len(m.group(1)), m.group(2)))
            i += 1
            continue
        if ln.strip().startswith("|") and i + 1 < len(L) and re.match(r"^\s*\|[\s:|-]+\|\s*$", L[i + 1]):
            head = celle_tabella(ln)
            i += 2
            rows = []
            while i < len(L) and L[i].strip().startswith("|"):
                rows.append(celle_tabella(L[i]))
                i += 1
            out.append(("table", (head, rows)))
            continue
        if OPZ_RE.match(ln):
            opz = []
            while i < len(L) and (OPZ_RE.match(L[i]) or re.match(r"^\s*>", L[i]) or
                                  (not L[i].strip() and i + 1 < len(L) and OPZ_RE.match(L[i + 1]))):
                if not L[i].strip():
                    i += 1
                    continue
                m = OPZ_RE.match(L[i])
                if m:
                    perc = m.group(3)
                    opz.append({"multi": m.group(1) == "[", "giusta": bool(m.group(2)),
                                "perc": float(perc.replace(",", ".")) if perc else None,
                                "testo": m.group(5).strip(), "feedback": ""})
                else:
                    fb = re.sub(r"^\s*>\s?", "", L[i]).strip()
                    opz[-1]["feedback"] = (opz[-1]["feedback"] + " " + fb).strip()
                i += 1
            out.append(("opzioni", opz))
            continue
        lista = re.match(r"^\s*([-*]|\d+[.)])\s+", ln)
        if lista:
            ordinata = lista.group(1)[0].isdigit()
            pat = r"^\s*\d+[.)]\s+" if ordinata else r"^\s*[-*]\s+"
            it = Elenco()
            if ordinata:
                it.inizio = int(re.match(r"\d+", lista.group(1)).group(0))
            while i < len(L) and re.match(pat, L[i]):
                it.append(re.sub(pat, "", L[i]))
                i += 1
            out.append(("ol" if ordinata else "ul", it))
            continue
        buf = [ln]
        i += 1
        while (i < len(L) and L[i].strip() and not L[i].startswith("```") and not L[i].startswith(":::")
               and not re.match(r"^\s*([-*]\s+|\d+[.)]\s+|\||#{1,3}\s)", L[i]) and not OPZ_RE.match(L[i])):
            buf.append(L[i])
            i += 1
        # ogni a capo dentro un paragrafo è un a capo vero (<br>), come nell'anteprima della dashboard;
        # i due spazi finali del Markdown non servono ma non disturbano
        out.append(("p", "\x01".join(r.rstrip() for r in buf)))
    return out


def html_blocchi(bl, in_box=False, pagina=False):
    out = []
    for n, (tipo, dati) in enumerate(bl):
        dopo = bl[n + 1][0] if n + 1 < len(bl) else None
        if tipo == "h1":
            out.append('<h1 style="%s">%s</h1>' % (H1S, inl(dati)))
        elif tipo == "h2":
            out.append('<h2 style="%s">%s</h2>' % (H2S, inl(dati)))
        elif tipo == "h3":
            out.append("<h3>%s</h3>" % inl(dati))
        elif tipo == "p":
            stile = ""
            if in_box:
                stile = "margin: 0;" if dopo is None else ("margin: 0 0 8px;" if dopo == "code" else "")
            elif pagina and dopo is None:
                stile = "margin-bottom: 0;"
            out.append(P(dati, stile))
        elif tipo in ("ul", "ol"):
            inizio = getattr(dati, "inizio", 1)
            out.append('<%s%s style="%s">\n%s\n</%s>' % (tipo, ' start="%d"' % inizio if tipo == "ol" and inizio != 1 else "",
                                                       LISTS, "\n".join("<li>%s</li>" % inl(x) for x in dati), tipo))
        elif tipo == "code":
            lang, codice = dati
            if re.search(r"\brisultato\b", lang):
                # ```html risultato: solo il risultato nel browser, senza il codice (consegne, esempi svolti,
                # domande «dal risultato al codice»)
                # il contenuto è l'HTML da mostrare, oppure una sola immagine ![testo](file.png): la schermata del
                # browser quando l'HTML vero non si può mettere nella domanda (per esempio i campi dei form, perché la
                # pagina del quiz è già un form)
                m_img = IMG_RE.fullmatch(codice.strip())
                contenuto = img_html(m_img.group(1), m_img.group(2)) if m_img else codice.strip("\n")
                # i link del risultato si vedono come nel browser ma non si cliccano: un clic porterebbe fuori dal quiz
                contenuto = re.sub(r"<a\b[^>]*>", '<a style="color: #0000ee; text-decoration: underline;">', contenuto)
                # cornice da finestra del browser: la barra grigia con «Visualizzazione nel browser» sta fuori dalla pagina bianca,
                # così non si scambia per parte del risultato
                pallino = ('<span style="display: inline-block; width: 9px; height: 9px; border-radius: 50%%; '
                           'background-color: %s; margin-right: 4px; vertical-align: middle;"></span>')
                out.append('<div style="border: 1px solid #999999; border-radius: 6px; margin: 8px 0 16px; '
                           'max-width: 100%%; overflow: hidden;">\n'
                           '<div style="background-color: #e3e3e3; border-bottom: 1px solid #999999; padding: 4px 10px; '
                           'font-size: 0.8em; color: #555555;">%s%s%s<span style="margin-left: 8px; vertical-align: middle;">'
                           'Visualizzazione nel browser</span></div>\n'
                           '<div style="background-color: #ffffff; padding: 8px 14px; overflow-x: auto;">\n%s\n</div>\n</div>'
                           % (pallino % "#e06c5f", pallino % "#e5b84f", pallino % "#6cbf6a", contenuto))
            elif re.search(r"\banteprima\b", lang):
                # ```html anteprima: il codice e, accanto, il risultato nel browser (l'HTML stesso, interpretato da Moodle)
                lingua = lang.replace("anteprima", "").strip() or "html"
                out.append('<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: flex-start; margin: 8px 0 16px;">\n'
                           '<div style="flex: 1 1 260px; min-width: 0;">\n[[codice %s]]\n%s\n[[/codice]]\n</div>\n'
                           '<div style="flex: 1 1 200px; min-width: 0; border: 1px solid #999999; border-radius: 4px; '
                           'background-color: #ffffff; padding: 8px 14px;">\n'
                           '<p style="margin: 0 0 6px; font-size: 0.85em; color: #666666;"><strong>Nel browser</strong></p>\n%s\n</div>\n</div>'
                           % (lingua, codice.strip("\n"), codice.strip("\n")))
            else:
                # «esempio» serve solo a non marcare il codice come da leggere: nel blocco non resta
                parole = [p for p in lang.split() if p != "esempio"]
                if "leggere" in parole and parole[0].lower() not in LINGUE_LETTURA:
                    parole.remove("leggere")
                out.append("[[codice %s]]\n%s\n[[/codice]]" % (" ".join(parole), codice.strip("\n")))
        elif tipo == "table":
            head, rows = dati
            h = "<tr>" + "".join('<th style="%s">%s</th>' % (TH, inl(c)) for c in head) + "</tr>"
            b = "\n".join("<tr>" + "".join('<td style="%s">%s</td>' % (TD, inl(c)) for c in r) + "</tr>" for r in rows)
            out.append('<table style="border-collapse: collapse; margin: 8px 0;">\n<thead>\n%s\n</thead>\n'
                       '<tbody>\n%s\n</tbody>\n</table>' % (h, b))
        elif tipo == "box":
            col, titolo, interni = dati
            if col not in BOX:
                raise ValueError("riquadro di colore sconosciuto «%s» (ammessi: %s)" % (col, ", ".join(BOX)))
            s, b, t = BOX[col]
            out.append('<div style="background-color: %s; border-left: 5px solid %s; padding: 12px 16px; '
                       'border-radius: 4px; margin: 0 0 16px;">\n<p style="margin: 0 0 6px; color: %s;">'
                       '<strong>%s</strong></p>\n%s\n</div>' % (s, b, t, inl(titolo), html_blocchi(interni, in_box=True)))
        elif tipo == "opzioni":
            raise ValueError("opzioni ( ) / [ ] in un tipo di domanda che non le prevede")
    return "\n".join(out)


# ---------------------------------------------------------------- righe -> specifica

def carica(export, qid):
    def dati(p):
        d = json.load(open(p, encoding="utf-8"))
        return d.get("data", d), d.get("id") or os.path.basename(p)[:-5]
    quiz, _ = dati(os.path.join(export, "quiz", qid + ".json"))
    righe = []
    for p in glob.glob(os.path.join(export, "quiz", qid, "domande", "*.json")):
        d, rid = dati(p)
        d["id"] = rid
        righe.append(d)
    righe.sort(key=lambda r: float(r.get("ordine") or 0))
    risolvi_tipologie(export, righe)
    return quiz, righe


def risolvi_tipologie(export, righe):
    """Tipologie del docente («mia-…», documento impostazioni/tipologie, esportato su file): ogni riga diventa una
    domanda come la sua base. La riga prende la tipologia della base; quella del docente resta in tipologiaDocente e il
    suo prefisso, se c'è, in prefisso."""
    mie = [r for r in righe if str(r.get("tipologia") or "").startswith("mia-")]
    if not mie:
        return
    p = os.path.join(export, "impostazioni", "tipologie.json")
    if not os.path.exists(p):
        raise SystemExit("ERRORE: il quiz usa tipologie del docente (%s), ma manca EXPORT/impostazioni/tipologie.json "
                         "(get di impostazioni/tipologie, su file)." % ", ".join(sorted({r["tipologia"] for r in mie})))
    d = json.load(open(p, encoding="utf-8"))
    d = d.get("data", d) or {}
    note = {t.get("id"): t for t in d.get("proprie") or [] if isinstance(t, dict)}
    for r in mie:
        t = note.get(r["tipologia"])
        if not t or (t.get("base") not in CATALOGO and t.get("base") not in CODERUNNER):
            raise SystemExit("ERRORE: la riga %s usa la tipologia «%s», che non c'è tra le tipologie del docente o non ha "
                             "una base valida: sceglierne un'altra nella dashboard." % (r.get("pos") or r["id"], r["tipologia"]))
        r["tipologiaDocente"] = r["tipologia"]
        r["tipologia"] = t["base"]
        if str(t.get("prefisso") or "").strip():
            r["prefisso"] = str(t["prefisso"]).strip()


def avanzate_tipo(quiz, preset):
    """Impostazioni avanzate che il tipo di quiz dà da solo (stessa regola della pagina, avanzateTipo)."""
    return {"seb": "file" if quiz.get("tipoQuiz") == "V" else "manuale" if preset == "verifica" else "no",
            "domandaNote": "si" if preset == "verifica" else "no"}


def file_seb(export):
    """File di Safe Exam Browser delle verifiche (documento impostazioni/seb, esportato su file)."""
    p = os.path.join(export, "impostazioni", "seb.json")
    if not os.path.exists(p):
        return None, None
    d = json.load(open(p, encoding="utf-8"))
    d = d.get("data", d) or {}
    return d.get("nome"), d.get("contenuto")


def depositi(export):
    """Depositi registrati nella dashboard (documento impostazioni/depositi, esportato su file)."""
    p = os.path.join(export, "impostazioni", "depositi.json")
    if not os.path.exists(p):
        return []
    d = json.load(open(p, encoding="utf-8"))
    return (d.get("data", d) or {}).get("depositi", [])


# Aiuti dell'editor del sito scelti dal docente (documento impostazioni/editor della dashboard): si usano quando la riga
# non ha «aiuti:». main() li legge dall'esportazione; None = il docente non ha ancora scelto.
AIUTI_PREFERITI = {}
AIUTI_PREDEFINITI = ["chiusura"]


def aiuti_editor(export):
    """Aiuti preferiti del docente: {"verifiche": [...], "esercitazioni": [...]} (chiave assente: non ancora scelto)."""
    p = os.path.join(export, "impostazioni", "editor.json")
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding="utf-8"))
    d = d.get("data", d) or {}
    return {k: d[k] for k in ("verifiche", "esercitazioni") if isinstance(d.get(k), list)}


def nome_moodle(quiz, r):
    tipo, pre = CATALOGO.get(r.get("tipologia"), ("", PREFISSI_CR.get(r.get("tipologia"), "")))
    pre = r.get("prefisso") or pre
    if r.get("prefisso"):
        pass
    elif r.get("tipologia") == "paginablocco" and quiz.get("tipoQuiz") in TIPI_RIPASSO:
        pre = "Ripasso"
    elif r.get("tipologia") == "paginablocco" and quiz.get("tipoQuiz") in TIPI_TEORIA:
        pre = "Teoria"
    titolo = (r.get("titolo") or "").strip()
    # un titolo che comincia già con un prefisso («Trova l'errore: …», «Esempio svolto: …») non lo ripete
    noti = {v[1] for v in CATALOGO.values() if v[1]} | set(PREFISSI_CR.values()) | {"Ripasso", "Teoria"} | ({r["prefisso"]} if r.get("prefisso") else set())
    if any(titolo.lower().startswith(n.lower() + ":") for n in noti if n):
        pre = ""
    return "%s - %s - %s%s" % (prefisso_lezione(quiz), r.get("pos") or "??", pre + ": " if pre else "", titolo)


def prefisso_lezione(quiz):
    """«L3» per una lezione numerica; il codice così com'è per le verifiche senza lezione («V5R»)."""
    lez = str(quiz.get("lezione") or "").strip() or "?"
    return ("L" + lez) if lez.isdigit() or lez == "?" else lez


def categoria_quiz(quiz):
    lez = str(quiz.get("lezione") or "").strip() or "?"
    arg = quiz.get("argomento") or quiz.get("titolo") or ""
    return ("Lezione %s - %s" % (lez, arg)) if lez.isdigit() or lez == "?" else ("%s - %s" % (lez, arg))


def numero(x):
    return ("%g" % float(x)) if x not in (None, "") else "0"


def sezioni_cr(testo):
    """Sezioni '=== nome arg' del campo «Soluzione e test», in ordine: [(nome, arg, contenuto)]."""
    out, cur = [], None
    for ln in (testo or "").replace("\r", "").split("\n"):
        m = re.match(r"^=== *(\w+)(?:\s+(.*))?$", ln)
        if m:
            cur = [m.group(1).lower(), (m.group(2) or "").strip(), []]
            out.append(cur)
        elif cur is not None:
            cur[2].append(ln)
    return [(n, a, "\n".join(c).strip("\n")) for n, a, c in out]


def tipi_consegna(r):
    """Tipi di file della «Consegna di un file» scelti nella riga: «tipi: .zip» (o «.html .css») in === options
    del campo «Soluzione e test». Vuoto: i tipi predefiniti (.html .htm .css)."""
    for n, _, c in sezioni_cr(r.get("coderunner")):
        if n != "options":
            continue
        for ln in c.split("\n"):
            k, _, v = ln.partition(":")
            if k.strip().lower() == "tipi":
                tipi = [t if t.startswith(".") else "." + t for t in re.split(r"[\s,;]+", v.strip().lower()) if t]
                if not tipi or any(not re.fullmatch(r"\.[a-z0-9]{1,8}", t) for t in tipi):
                    raise ValueError("tipi di file non validi in === options: «%s» (es. «tipi: .zip»)" % v.strip())
                return " ".join(tipi)
    return ""


def linguaggio_cr(r):
    if r.get("tipologia") in CR_SITO:
        return "sito"
    if r.get("tipologia") in CR_CONSEGNA:
        return "consegna"
    if r.get("tipologia") in CR_CONTROLLO:
        return "controllo"
    for n, a, c in sezioni_cr(r.get("coderunner")):
        if n == "linguaggio":
            return (c.strip() or a).lower()
    t = r.get("tipologia")
    if t in CR_SQL:
        return "sql"
    if t in CR_PHP:
        return "php"
    # tipologie comuni a più linguaggi (debug, codice parziale): PHP se la soluzione inizia con <?php
    # o i test usano $_GET, $_POST o FakeDB; SQL se i test iniziano con «--» o con [[struttura]];
    # altrimenti JavaScript
    sez = sezioni_cr(r.get("coderunner"))
    for n, a, c in sez:
        if (n == "answer" and c.lstrip().startswith("<?php")) or \
                (n == "test" and re.search(r"\$_(GET|POST)\b|FakeDB::", c)):
            return "php"
    for n, a, c in sez:
        if n == "test":
            if re.match(r"\s*(--|\[\[struttura)", c):
                return "sql"
            break
    return "js"


def domanda_cr(quiz, r):
    """Specifica di domande-coderunner-js per una riga CodeRunner JavaScript."""
    sez = sezioni_cr(r.get("coderunner"))
    if not sez:
        raise ValueError("domanda CodeRunner senza «Soluzione e test»")
    nomi = [n for n, _, _ in sez]
    if "answer" not in nomi or not any(n == "test" for n in nomi):
        raise ValueError("«Soluzione e test» senza === answer o senza === test")
    gap = r.get("tipologia") == "compl_eseguito" or "code" in nomi
    tr = r.get("traccia") or ""
    if CAMPO_RE.search(tr) or any(t == "opzioni" for t, _ in leggi_blocchi(tr)):
        raise ValueError("in una domanda CodeRunner la traccia non ha campi Cloze né opzioni")
    testo = html_blocchi(leggi_blocchi(tr))
    opz = ["defaultgrade: %s" % numero(r.get("punti"))]
    corpo = []
    for n, a, c in sez:
        if n == "linguaggio":
            continue
        if n == "options":
            opz += [l.strip() for l in c.split("\n") if l.strip() and not l.strip().startswith("defaultgrade")]
            continue
        corpo += ["=== %s%s" % (n, (" " + a) if a else ""), c]
    s = ["=== question %s" % ("gapfiller" if gap else "prompt"), "=== name", nome_moodle(quiz, r),
         "=== options"] + opz
    note = (r.get("docente") or "").strip()
    if note:
        s += ["=== note", note]
    s += ["=== questiontext", testo]
    correzione = (r.get("correzione") or "").strip()
    if correzione:
        s += ["=== generalfeedback", html_blocchi(leggi_blocchi(correzione))]
    return "\n".join(s + corpo)


def databases_quiz(quiz):
    """Database del quiz: campo `database` del documento, [{nome, sql}] (o {nome: sql}): script SQL
    di CREATE e INSERT come in phpMyAdmin."""
    d = quiz.get("database") or {}
    if isinstance(d, str):
        d = {"db": d}
    elif isinstance(d, list):   # come lo salva la dashboard: [{nome, sql}]
        d = {str(x.get("nome") or ""): x.get("sql") or "" for x in d if isinstance(x, dict)}
    out = {k.strip(): v for k, v in d.items() if k.strip() and str(v or "").strip()}
    for k in out:
        if re.search(r"\s", k):
            raise SystemExit("ERRORE: il nome del database «%s» contiene spazi" % k)
    return out


SEZ_SQL = {"answer", "preload", "test", "extra", "expected", "options"}


def domanda_sql(quiz, r):
    """Specifica di domande-coderunner-sql per una riga CodeRunner SQL (prototipo sql_salvemini)."""
    sez = sezioni_cr(r.get("coderunner"))
    if not sez:
        raise ValueError("domanda CodeRunner senza «Soluzione e test»")
    nomi = [n for n, _, _ in sez]
    if "answer" not in nomi or "test" not in nomi:
        raise ValueError("«Soluzione e test» senza === answer o senza === test")
    for n in nomi:
        if n not in SEZ_SQL and n != "linguaggio":
            raise ValueError("sezione === %s non prevista nelle domande SQL (answer, preload, test, extra, "
                             "expected, options)" % n)
    tr = r.get("traccia") or ""
    if CAMPO_RE.search(tr) or any(t == "opzioni" for t, _ in leggi_blocchi(tr)):
        raise ValueError("in una domanda CodeRunner la traccia non ha campi Cloze né opzioni")
    dbs = databases_quiz(quiz)
    opz = ["defaultgrade: %s" % numero(r.get("punti"))]
    corpo = []
    for n, a, c in sez:
        if n == "linguaggio":
            continue
        if n == "options":
            opz += [l.strip() for l in c.split("\n") if l.strip() and not l.strip().startswith("defaultgrade")]
            continue
        corpo += ["=== %s%s" % (n, (" " + a) if a else ""), c]
    scelto = [l.split(":", 1)[1].strip() for l in opz if l.split(":", 1)[0].strip() == "database"]
    if scelto and scelto[-1] not in dbs:
        raise ValueError("database «%s» non definito nel quiz (database del quiz: %s)"
                         % (scelto[-1], ", ".join(dbs) or "nessuno"))
    if not scelto and len(dbs) > 1:
        raise ValueError("il quiz ha più database (%s): indica quale con «database: nome» in === options"
                         % ", ".join(dbs))
    s = ["=== question", "=== name", nome_moodle(quiz, r), "=== options"] + opz
    note = (r.get("docente") or "").strip()
    if note:
        s += ["=== note", note]
    s += ["=== questiontext", html_blocchi(leggi_blocchi(tr))]
    correzione = (r.get("correzione") or "").strip()
    if correzione:
        s += ["=== generalfeedback", html_blocchi(leggi_blocchi(correzione))]
    return "\n".join(s + corpo)


DISCLAIMER_PHP = """<div style="background-color: #f9cb9c; border-left: 5px solid #e69138; padding: 12px 16px; border-radius: 4px; margin: 0 0 16px;">
<p style="margin: 0 0 6px; color: #783f04;"><strong>N.B. questa è una simulazione</strong></p>
<p style="margin: 0 0 6px;">Il tuo codice PHP viene eseguito davvero, ma dietro non c'è un database MySQL permanente: c'è un database di prova, che non conserva le modifiche. A ogni prova riparte sempre dagli stessi dati. Il comportamento e i messaggi d'errore possono essere diversi da quelli di un vero database MySQL.</p>
<p style="margin: 0;">Per realizzare davvero le pagine occorre usare XAMPP con un vero database MySQL.</p>
</div>"""
NORMALIZZA_PHP = """// ---- output normalizzato: spazi e a capo dello studente non contano ----
ob_start();
register_shutdown_function(function () {
    $out = trim((string)ob_get_clean());
    $out = preg_replace('/>\\s+</', '><', $out);
    $out = preg_replace('#(<table[^>]*>|</table>|</tr>|<ul[^>]*>|</ul>|<ol[^>]*>|</ol>|</li>|</p>|</h[1-6]>|<br\\s*/?>)#i', '$1' . "\\n", $out);
    echo rtrim($out) . "\\n";
});
"""
SEZ_PHP = {"answer", "preload", "test", "descrizione", "expected", "options", "linguaggio"}
OPZ_PHP = {"prototipo", "database", "penalty", "allornothing", "penaltyregime", "precheck", "hidecheck",
           "showsource", "answerboxlines", "answerboxcolumns", "validateonsave", "displayfeedback",
           "giveupallowed"}


def domanda_php(quiz, r):
    """Specifica di domande-php-mysqli-mock (prototipo php_mysqli_sqlite) per una riga CodeRunner PHP.
    Il disclaimer della simulazione, la normalizzazione dell'output e FakeDB::configure si aggiungono da soli;
    gli output attesi mancanti li calcola php_attesi.py (segnaposto @@CALCOLA@@)."""
    sez = sezioni_cr(r.get("coderunner"))
    if not sez:
        raise ValueError("domanda CodeRunner senza «Soluzione e test»")
    nomi = [n for n, _, _ in sez]
    if "answer" not in nomi or "test" not in nomi:
        raise ValueError("«Soluzione e test» senza === answer o senza === test")
    for n in nomi:
        if n not in SEZ_PHP:
            raise ValueError("sezione === %s non prevista nelle domande PHP (answer, preload, test, descrizione, "
                             "expected, options)" % n)
    tr = r.get("traccia") or ""
    if CAMPO_RE.search(tr) or any(t == "opzioni" for t, _ in leggi_blocchi(tr)):
        raise ValueError("in una domanda CodeRunner la traccia non ha campi Cloze né opzioni")
    dbs = databases_quiz(quiz)
    opz, normalizza, base = ["defaultgrade: %s" % numero(r.get("punti"))], True, None
    for n, a, c in sez:
        if n == "options":
            for l in c.split("\n"):
                k, _, v = l.partition(":")
                k, v = k.strip(), v.strip()
                if not k or k == "defaultgrade":
                    continue
                if k == "normalizza":
                    normalizza = v not in ("0", "no", "false")
                elif k in OPZ_PHP:
                    opz.append("%s: %s" % (k, v))
                    if k == "database":
                        base = v
                else:
                    raise ValueError("opzione «%s» non prevista nelle domande PHP" % k)
    if base is None:
        if len(dbs) != 1:
            raise ValueError("indica il database con «database: nome» in === options (database del quiz: %s)"
                             % (", ".join(dbs) or "nessuno"))
        base = next(iter(dbs))
    if base not in dbs:
        raise ValueError("database «%s» non definito nel quiz" % base)
    s = ["=== question", "=== name", nome_moodle(quiz, r), "=== options"] + opz
    note = (r.get("docente") or "").strip()
    if note:
        s += ["=== note", note]
    s += ["=== questiontext", html_blocchi(leggi_blocchi(tr)) + "\n" + DISCLAIMER_PHP]
    correzione = (r.get("correzione") or "").strip()
    if correzione:
        s += ["=== generalfeedback", html_blocchi(leggi_blocchi(correzione))]
    configura = "FakeDB::configure(['user' => 'root', 'password' => '', 'database' => '%s']);" % base
    k = 0
    while k < len(sez):
        n, a, c = sez[k]
        if n in ("preload", "answer"):
            s += ["=== " + n, c]
        elif n == "test":
            codice = c if "FakeDB::configure" in c else c.rstrip() + "\n" + configura
            if normalizza:
                codice = NORMALIZZA_PHP + "\n" + codice
            s += ["=== test%s" % (" HIDE" if "HIDE" in a.upper() else ""), codice]
            desc, atteso = "", None
            while k + 1 < len(sez) and sez[k + 1][0] in ("descrizione", "expected"):
                k += 1
                if sez[k][0] == "descrizione":
                    desc = sez[k][2]
                else:
                    atteso = sez[k][2]
            if desc:
                s += ["=== descrizione", desc]
            s += ["=== expected", atteso if atteso is not None else "@@CALCOLA@@"]
        k += 1
    return "\n".join(s)


# ---------------------------------------------------------------- consegna con controllo automatico
# Prototipo html_con_file (assets/prototipo-html-con-file.xml; sorgente e prove in sviluppo/ del repository).
# La riga dice il file da caricare (=== options, nome e pagina) e i controlli (=== test PESO con === extra).
PROTOTIPO_CONSEGNA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets",
                                  "prototipo-html-con-file.xml")
PROTOTIPO_PHP_SITO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets",
                                  "prototipo-php-sito.xml")
NOME_FILE_RE = re.compile(r"[a-z0-9][a-z0-9_.-]*\.(html|htm|zip)")
PAGINA_RE = re.compile(r"[a-z0-9_./-]+\.html?")


def funzioni_consegna():
    """Le funzioni che i test possono chiamare: quelle definite nel template del prototipo."""
    import xml.etree.ElementTree as ET
    template = ET.parse(PROTOTIPO_CONSEGNA).getroot().find("question/template").text or ""
    return set(re.findall(r"(?m)^def ([a-z_]\w*)\(", template))


def controlla_test_consegna(codice, funzioni):
    """Errori di un test: sintassi Python e chiamate a funzioni che il prototipo non ha."""
    import ast
    try:
        albero = ast.parse(codice)
    except SyntaxError as e:
        return "test «%s»: errore di sintassi (%s)" % (codice.split("\n")[0], e.msg)
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id not in funzioni:
            return "test «%s»: la funzione %s non c'è nel prototipo html_con_file" % (codice.split("\n")[0], nodo.func.id)
    return ""


def specifica_consegna(r):
    """Opzioni, test e soluzione di una consegna con controllo automatico, già controllati."""
    opzioni, test, answer = {}, [], ""
    for n, a, c in sezioni_cr(r.get("coderunner")):
        if n == "options":
            for l in c.split("\n"):
                if l.strip():
                    k, _, v = l.partition(":")
                    k = k.strip().lower()
                    if k not in ("nome", "pagina"):
                        raise ValueError("opzione '%s' non prevista in una consegna con controllo automatico "
                                         "(solo nome e pagina)" % l.strip())
                    opzioni[k] = v.strip()
        elif n == "test":
            try:
                peso = float((a or "1").replace(",", "."))
            except ValueError:
                raise ValueError("peso del test non valido: «=== test %s» (un numero, per esempio 2)" % a)
            if peso <= 0:
                # CodeRunner divide per il peso quando disegna la tabella dei risultati: con 0 la pagina va in errore
                raise ValueError("test con peso %s: il peso non può essere 0 (Moodle va in errore mostrando i "
                                 "risultati); per un controllo che dà solo il messaggio usa 0.001" % a)
            test.append({"codice": c, "peso": peso, "extra": ""})
        elif n == "extra":
            if not test:
                raise ValueError("=== extra prima di un === test")
            test[-1]["extra"] = c.strip()
        elif n == "answer":
            answer = c
        else:
            raise ValueError("sezione '=== %s' non prevista in una consegna con controllo automatico "
                             "(options, test, extra, answer)" % n)
    nome = opzioni.get("nome", "")
    if not nome:
        raise ValueError("manca il nome del file da consegnare (=== options, «nome: sito-scuola.zip»)")
    if not NOME_FILE_RE.fullmatch(nome):
        raise ValueError("nome del file «%s» non valido: solo minuscole, numeri, - _ . e l'estensione .html, .htm "
                         "o .zip" % nome)
    pagina = opzioni.get("pagina") or ("index.html" if nome.endswith(".zip") else nome)
    if not nome.endswith(".zip") and pagina != nome:
        raise ValueError("«pagina» serve solo con lo .zip: con un file .html la pagina è il file stesso")
    if not PAGINA_RE.fullmatch(pagina):
        raise ValueError("pagina principale «%s» non valida (es. index.html)" % pagina)
    if not test:
        raise ValueError("nessun controllo: servono uno o più «=== test PESO» con il loro «=== extra»")
    funzioni = funzioni_consegna()
    for t in test:
        if not t["codice"].strip():
            raise ValueError("un «=== test» è vuoto")
        if not t["extra"]:
            raise ValueError("test «%s» senza «=== extra»: la frase che lo studente legge nella colonna Controllo"
                             % t["codice"].split("\n")[0])
        errore = controlla_test_consegna(t["codice"], funzioni)
        if errore:
            raise ValueError(errore)
    return nome, pagina, test, answer


def domanda_consegna(quiz, r):
    """Consegna con controllo automatico (prototipo html_con_file), già in Moodle XML. Struttura delle domande
    provate in Moodle (HTML3, 10/11/2026): template, promemoria e interfaccia senza casella dal prototipo;
    qui nome del file accettato, pagina principale, controlli con peso e frase per lo studente."""
    nome, pagina, test, answer = specifica_consegna(r)
    tr = r.get("traccia") or ""
    if not tr.strip():
        raise ValueError("traccia vuota")
    if CAMPO_RE.search(tr) or any(t == "opzioni" for t, _ in leggi_blocchi(tr)):
        raise ValueError("in una consegna la traccia non ha campi Cloze né opzioni")
    testo = espandi_codice(html_blocchi(leggi_blocchi(tr)))
    corr = (r.get("correzione") or "").strip()
    gf = espandi_codice(html_blocchi(leggi_blocchi(corr))) if corr else ""
    punti = "%.7f" % float(r.get("punti") or 1)
    regex = re.escape(nome).replace("\\-", "-")
    spiegazione = ("<p><strong>Il file deve chiamarsi %s, tutto minuscolo e senza spazi.</strong></p>" % nome)
    dimensione = "10485760" if nome.endswith(".zip") else "102400"

    def t(tag, v):
        return "    <%s>%s</%s>\n" % (tag, v, tag)
    x = ['  <question type="coderunner">\n    <name>\n      <text>%s</text>\n    </name>\n' % esc_xml(nome_moodle(quiz, r)),
         '    <questiontext format="html">\n      <text>%s</text>\n    </questiontext>\n' % cdata(testo),
         '    <generalfeedback format="html">\n      <text>%s</text>\n    </generalfeedback>\n' % (cdata(gf) if gf else ""),
         t("defaultgrade", punti), t("penalty", "0.0000000"), t("hidden", "0"), t("idnumber", ""),
         t("coderunnertype", "html_con_file"), t("prototypetype", "0"), t("allornothing", "0"),
         t("penaltyregime", "0"), t("precheck", "0"), t("hidecheck", "0"), t("showsource", "0"),
         t("answerboxlines", "3"), t("answerboxcolumns", "100"), t("answerpreload", ""),
         t("globalextra", ""), t("useace", ""), t("resultcolumns", ""), t("template", ""),
         t("iscombinatortemplate", ""), t("allowmultiplestdins", ""),
         t("answer", cdata(answer) if answer.strip() else ""),
         t("validateonsave", "0"), t("testsplitterre", ""), t("language", ""), t("acelang", ""),
         t("sandbox", ""), t("grader", ""), t("cputimelimitsecs", ""), t("memlimitmb", ""),
         t("sandboxparams", ""), t("templateparams", esc_xml(json.dumps({"pagina": pagina}))),
         t("hoisttemplateparams", "1"), t("extractcodefromjson", "1"), t("templateparamslang", "None"),
         t("templateparamsevalpertry", "0"), t("templateparamsevald", "{}"), t("twigall", "0"),
         t("uiplugin", ""), t("uiparameters", ""),
         t("attachments", "1"), t("attachmentsrequired", "1"), t("maxfilesize", dimensione),
         t("filenamesregex", esc_xml(regex)), t("filenamesexplain", esc_xml(spiegazione)),
         t("displayfeedback", "1"), t("giveupallowed", "0"), t("prototypeextra", ""),
         "    <testcases>\n"]
    for c in test:
        x.append('      <testcase testtype="0" useasexample="0" hiderestiffail="0" mark="%.7f" >\n'
                 '      <testcode>\n                <text>%s</text>\n      </testcode>\n'
                 '      <stdin>\n                <text></text>\n      </stdin>\n'
                 '      <expected>\n                <text>OK\n</text>\n      </expected>\n'
                 '      <extra>\n                <text>%s</text>\n      </extra>\n'
                 '      <display>\n                <text>SHOW</text>\n      </display>\n'
                 '    </testcase>\n' % (c["peso"], cdata(c["codice"]), cdata(c["extra"])))
    x.append("    </testcases>\n  </question>\n\n")
    return "".join(x)


# ---------------------------------------------------------------- esercizio con controllo automatico
# Prototipo css_con_test (assets/prototipo-css-con-test.xml): lo stesso template di html_con_file, con la casella
# di risposta. La riga dice che cosa scrive lo studente (risposta: css, un foglio di stile; html, codice HTML),
# se i controlli si vedono (controllo: visibile, oppure nascosto come in una verifica), i controlli
# (=== test PESO con === extra) e la soluzione (=== answer), che deve superarli tutti.
PROTOTIPO_CONTROLLO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets",
                                   "prototipo-css-con-test.xml")
OPZIONI_CONTROLLO = {"risposta": ("css", "html"), "controllo": ("visibile", "nascosto")}


def feedback_coderunner(quiz, nascosto):
    """Il «Mostra feedback» di CodeRunner (displayfeedback) per i controlli visibili o nascosti.
    Sempre 1, Forza mostra («Mostra sempre»), visibili o nascosti, in tutti i tipi di quiz (decisione dell'autore,
    10/12/2026, provata in Moodle): con il controllo nascosto il pulsante Verifica non c'è (hidecheck), quindi durante
    il tentativo lo studente non vede i controlli; dopo la consegna li vede quando può aprire la revisione del
    tentativo, senza dover accendere il feedback specifico (che varrebbe per tutte le domande del quiz); il docente li
    vede sempre in correzione. Mai 0, Impostato dal quiz, per lo stesso motivo, e mai 2, Forza nascondi, che toglie la
    tabella dei controlli anche al docente."""
    return "1"


def db_sqlite(nome, sql):
    """Il file SQLite (bytes) di un database del quiz, come lo allega crea_xml.py di domande-php-mysqli-mock."""
    import sqlite3
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, nome + ".db")
        con = sqlite3.connect(f)
        try:
            con.execute("PRAGMA foreign_keys = ON")
            con.executescript(sql)
            con.commit()
        except sqlite3.Error as e:
            raise ValueError("errore nel database «%s»: %s" % (nome, e))
        finally:
            con.close()
        return open(f, "rb").read()


def ambiente_php(cartella):
    """L'ambiente per eseguire le pagine PHP come su Jobe: dove manca il client sqlite3 lo sostituisce
    sqlite3_cli.py, e se il php locale ha l'estensione mysqli (su Jobe non c'è) parte senza estensioni."""
    import shutil
    import subprocess
    env = dict(os.environ)
    cartella_bin = os.path.join(cartella, "_bin")
    os.makedirs(cartella_bin, exist_ok=True)
    if not shutil.which("sqlite3"):
        with open(os.path.join(cartella_bin, "sqlite3"), "w") as f:
            f.write('#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable,
                                                         os.path.join(os.path.dirname(os.path.abspath(__file__)), "sqlite3_cli.py")))
        os.chmod(os.path.join(cartella_bin, "sqlite3"), 0o755)
    if shutil.which("php") and "mysqli" in subprocess.run(["php", "-m"], capture_output=True, text=True).stdout.split():
        with open(os.path.join(cartella_bin, "php"), "w") as f:
            f.write('#!/bin/sh\nexec "%s" -n "$@"\n' % shutil.which("php"))
        os.chmod(os.path.join(cartella_bin, "php"), 0o755)
    env["PATH"] = cartella_bin + os.pathsep + env.get("PATH", "")
    return env


def esegui_controlli(template, testcodes, risposta, pagina, soluzione=None, php=False, lasco=False, database=None):
    """Esegue il template del prototipo come CodeRunner su Jobe (senza allegati) e restituisce l'uscita di ogni
    test. Le poche righe Twig del template si sostituiscono qui: sono le stesse di sviluppo/prototipo-html-con-file.
    soluzione: la soluzione dell'autore (QUESTION.answer), se diversa dalla risposta (correzione delle verifiche)."""
    import subprocess
    import tempfile
    py = lambda t: (t or "").replace("\\", "\\\\").replace('"', '\\"')   # filtro e('py') di CodeRunner
    corpo = template.split("{% for TEST in TESTCASES %}")[0]
    for twig, valore in (('{{ ATTACHMENTS }}', ""), ("{{ STUDENT_ANSWER | e('py') }}", py(risposta)),
                         ("{{ QUESTION.answer | e('py') }}", py(risposta if soluzione is None else soluzione)),
                         ("{{ pagina | default('') }}", pagina)):
        if twig not in corpo:
            raise ValueError("template del prototipo css_con_test inatteso: manca %s" % twig)
        corpo = corpo.replace(twig, valore)
    corpo = corpo.replace("{{ php | default('') }}", "1" if php else "")
    corpo = corpo.replace("{{ lasco | default('') }}", "1" if lasco else "")
    corpo = corpo.replace("{{ database | default('') }}", database[0] if database else "")
    separatore = "#<ab@17943918#@>#"
    corpo += "\nprint(SEPARATORE)\n".join('esegui_test("""%s""")' % py(c) for c in testcodes) + "\n"
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "__tester__.python3"), "w", encoding="utf-8") as f:
            f.write(corpo)
        if database:   # il file .db allegato alla domanda
            with open(os.path.join(d, database[0] + ".db"), "wb") as f:
                f.write(database[1])
        r = subprocess.run([sys.executable, "-I", "__tester__.python3"], cwd=d, capture_output=True,
                           text=True, timeout=60, env=ambiente_php(d) if php else None)
    if r.returncode or r.stderr:
        raise ValueError("il template del prototipo css_con_test non parte: %s" % (r.stderr or "")[-300:])
    return [u.rstrip("\n") for u in r.stdout.split(separatore + "\n")]


def specifica_controllo(r, verifica=False):
    """Opzioni, test, soluzione e codice di partenza di un esercizio con controllo, già controllati."""
    opzioni, test, answer, preload = {}, [], "", ""
    for n, a, c in sezioni_cr(r.get("coderunner")):
        if n == "options":
            for l in c.split("\n"):
                if l.strip():
                    k, _, v = l.partition(":")
                    k, v = k.strip().lower(), v.strip().lower()
                    if k == "righe":
                        if not v.isdigit() or not 2 <= int(v) <= 60:
                            raise ValueError("«righe: %s» non valido (un numero da 2 a 60)" % v)
                    elif k not in OPZIONI_CONTROLLO:
                        raise ValueError("opzione '%s' non prevista in un esercizio con controllo (risposta, "
                                         "controllo, righe)" % l.strip())
                    elif v not in OPZIONI_CONTROLLO[k]:
                        raise ValueError("«%s: %s» non valido (%s)" % (k, v, " o ".join(OPZIONI_CONTROLLO[k])))
                    opzioni[k] = v
        elif n == "test":
            try:
                peso = float((a or "1").replace(",", "."))
            except ValueError:
                raise ValueError("peso del test non valido: «=== test %s» (un numero, per esempio 2)" % a)
            if peso <= 0:
                raise ValueError("test con peso %s: il peso non può essere 0 (Moodle va in errore mostrando i "
                                 "risultati); per un controllo che dà solo il messaggio usa 0.001" % a)
            test.append({"codice": c, "peso": peso, "extra": ""})
        elif n == "extra":
            if not test:
                raise ValueError("=== extra prima di un === test")
            test[-1]["extra"] = c.strip()
        elif n == "answer":
            answer = c
        elif n == "preload":
            preload = c
        else:
            raise ValueError("sezione '=== %s' non prevista in un esercizio con controllo "
                             "(options, test, extra, answer, preload)" % n)
    if not answer.strip():
        raise ValueError("manca la soluzione (=== answer): deve superare tutti i controlli")
    if not test:
        raise ValueError("nessun controllo: servono uno o più «=== test PESO» con il loro «=== extra»")
    funzioni = funzioni_consegna()
    for t in test:
        if not t["codice"].strip():
            raise ValueError("un «=== test» è vuoto")
        if not t["extra"]:
            raise ValueError("test «%s» senza «=== extra»: la frase che lo studente legge nella colonna Controllo"
                             % t["codice"].split("\n")[0])
        errore = controlla_test_consegna(t["codice"], funzioni)
        if errore:
            raise ValueError(errore)
    opzioni.setdefault("risposta", "css")
    opzioni.setdefault("controllo", "nascosto" if verifica else "visibile")   # come nel sito con l'editor
    pagina = "stile.css" if opzioni["risposta"] == "css" else "index.html"
    import xml.etree.ElementTree as ET
    template = ET.parse(PROTOTIPO_CONTROLLO).getroot().find("question/template").text or ""
    uscite = esegui_controlli(template, [t["codice"] for t in test], answer, pagina)
    sbagliati = ["«%s»: %s" % (t["extra"], u.replace("\n", " | ")) for t, u in zip(test, uscite) if u != "OK"]
    if len(uscite) != len(test) or sbagliati:
        raise ValueError("la soluzione (=== answer) non supera tutti i controlli: " + "; ".join(sbagliati or uscite))
    return opzioni, pagina, test, answer, preload


def domanda_controllo(quiz, r):
    """Esercizio con controllo automatico (prototipo css_con_test), già in Moodle XML: casella di risposta con
    l'editor CSS o HTML, un test per controllo con il peso scritto nella riga. Con «controllo: nascosto»
    (predefinito nelle verifiche) il
    pulsante Verifica e i risultati dei test sono nascosti (hidecheck; displayfeedback da feedback_coderunner) e il
    punteggio si calcola alla consegna, come in una verifica."""
    opzioni, pagina, test, answer, preload = specifica_controllo(r, e_verifica(quiz))
    tr = r.get("traccia") or ""
    if not tr.strip():
        raise ValueError("traccia vuota")
    if CAMPO_RE.search(tr) or any(t == "opzioni" for t, _ in leggi_blocchi(tr)):
        raise ValueError("in un esercizio con controllo la traccia non ha campi Cloze né opzioni")
    testo = espandi_codice(html_blocchi(leggi_blocchi(tr)))
    corr = (r.get("correzione") or "").strip()
    gf = espandi_codice(html_blocchi(leggi_blocchi(corr))) if corr else ""
    punti = "%.7f" % float(r.get("punti") or 1)
    nascosto = opzioni["controllo"] == "nascosto"
    righe = opzioni.get("righe") or ("8" if opzioni["risposta"] == "css" else "12")

    def t(tag, v):
        return "    <%s>%s</%s>\n" % (tag, v, tag)
    x = ['  <question type="coderunner">\n    <name>\n      <text>%s</text>\n    </name>\n' % esc_xml(nome_moodle(quiz, r)),
         '    <questiontext format="html">\n      <text>%s</text>\n    </questiontext>\n' % cdata(testo),
         '    <generalfeedback format="html">\n      <text>%s</text>\n    </generalfeedback>\n' % (cdata(gf) if gf else ""),
         t("defaultgrade", punti), t("penalty", "0.0000000"), t("hidden", "0"), t("idnumber", ""),
         t("coderunnertype", "css_con_test"), t("prototypetype", "0"), t("allornothing", "0"),
         t("penaltyregime", "0"), t("precheck", "0"), t("hidecheck", "1" if nascosto else "0"), t("showsource", "0"),
         t("answerboxlines", righe), t("answerboxcolumns", "100"),
         t("answerpreload", cdata(preload) if preload.strip() else ""),
         t("globalextra", ""), t("useace", ""), t("resultcolumns", ""), t("template", ""),
         t("iscombinatortemplate", ""), t("allowmultiplestdins", ""), t("answer", cdata(answer)),
         t("validateonsave", "1"), t("testsplitterre", ""), t("language", ""),
         t("acelang", "html" if opzioni["risposta"] == "html" else ""),
         t("sandbox", ""), t("grader", ""), t("cputimelimitsecs", ""), t("memlimitmb", ""),
         t("sandboxparams", ""), t("templateparams", esc_xml(json.dumps({"pagina": pagina}))),
         t("hoisttemplateparams", "1"), t("extractcodefromjson", "1"), t("templateparamslang", "None"),
         t("templateparamsevalpertry", "0"), t("templateparamsevald", "{}"), t("twigall", "0"),
         t("uiplugin", ""), t("uiparameters", ""),
         t("attachments", "0"), t("attachmentsrequired", "0"), t("maxfilesize", "10240"),
         t("filenamesregex", ""), t("filenamesexplain", ""),
         t("displayfeedback", feedback_coderunner(quiz, nascosto)), t("giveupallowed", "0"), t("prototypeextra", ""),
         "    <testcases>\n"]
    for c in test:
        x.append('      <testcase testtype="0" useasexample="0" hiderestiffail="0" mark="%.7f" >\n'
                 '      <testcode>\n                <text>%s</text>\n      </testcode>\n'
                 '      <stdin>\n                <text></text>\n      </stdin>\n'
                 '      <expected>\n                <text>OK\n</text>\n      </expected>\n'
                 '      <extra>\n                <text>%s</text>\n      </extra>\n'
                 '      <display>\n                <text>SHOW</text>\n      </display>\n'
                 '    </testcase>\n' % (c["peso"], cdata(c["codice"]), cdata(c["extra"])))
    x.append("    </testcases>\n  </question>\n\n")
    return "".join(x)


# ---------------------------------------------------------------- sito con l'editor
# Prototipo html_con_file con l'interfaccia html_sito di CodeRunner (assets/interfaccia-html-sito/): lo studente
# crea cartelle e file del sito nella domanda, con l'anteprima; la risposta è il sito in JSON ({"htmlve": 1, ...}),
# che il template ricrea in una cartella e controlla come uno zip. La riga dice le opzioni (=== options), i
# controlli (=== test PESO con === extra) e la soluzione come sito (=== file PERCORSO, === cartella PERCORSO,
# === immagine PERCORSO [NOME]), che deve superare tutti i controlli. Formato in tracce-html.md.
SEGMENTO_RE = re.compile(r"[a-z0-9_-][a-z0-9._-]*")
AIUTI_SITO = {"chiusura": "chiusura_automatica", "completamento": "completamento", "errori": "segnala_errori"}
SEGNAPOSTO_SUPPORTO = "@@DA_CARTELLA@@"   # allega_immagini.py ci mette il file della cartella --immagini


def percorso_sito(p, cosa):
    """Percorso di un file o di una cartella del sito: segmenti con minuscole, numeri, - _ . (come l'editor)."""
    p = (p or "").strip().strip("/")
    if not p or any(not SEGMENTO_RE.fullmatch(x) or x in (".", "..") for x in p.split("/")):
        raise ValueError("%s «%s» non valido: solo lettere minuscole, numeri, - _ . e / tra le cartelle" % (cosa, p))
    return p


OPZIONI_SITO = {"sito_html": ("pagina", "controllo", "immagini", "aiuti", "file_pc", "traccia", "partenza_in_verifica"),
                "sito_php": ("pagina", "controllo", "immagini", "aiuti", "file_pc", "tollerante", "database", "anteprima_php",
                             "traccia", "partenza_in_verifica"),
                "consegna_php": ("nome", "pagina", "controllo", "tollerante", "database")}
SI = ("sì", "si", "true", "1")


def sito_json(files, cartelle, immagini):
    """Il sito nel formato della risposta dell'editor ({"htmlve": 1, …}), con tutte le cartelle che contengono
    file o immagini. Serve per la soluzione e per il sito di partenza (preload)."""
    tutte = set(cartelle)
    for p in list(files) + list(immagini) + list(cartelle):
        d = p.rsplit("/", 1)[0] if "/" in p else ""
        while d:
            tutte.add(d)
            d = d.rsplit("/", 1)[0] if "/" in d else ""
    return json.dumps({"htmlve": 1, "versione": "dashboard", "salvato": "", "cartelle": sorted(tutte),
                       "files": dict(sorted(files.items())), "immagini": dict(sorted(immagini.items()))},
                      ensure_ascii=False)


def specifica_sito(quiz, r):
    """Opzioni, test e sito della soluzione di un «Sito con l'editor» (o di una «Consegna PHP (.zip)»), già
    controllati: (controllo, pagina, test, sito, immagini fornite, parametri dell'interfaccia, altro), dove altro
    ha php, lasco (controllo tollerante) e nome (il file .zip della consegna)."""
    tipologia = r.get("tipologia") or "sito_html"
    ammesse = OPZIONI_SITO.get(tipologia, OPZIONI_SITO["sito_html"])
    cosa = "una consegna PHP" if tipologia == "consegna_php" else "un sito con l'editor"
    opzioni, test, files, cartelle, immagini = {}, [], {}, [], {}
    # il sito di partenza (=== partenza file|cartella|immagine …): va nel preload della domanda
    p_files, p_cartelle, p_immagini = {}, [], {}
    for n, a, c in sezioni_cr(r.get("coderunner")):
        if n == "options":
            for l in c.split("\n"):
                if l.strip():
                    k, _, v = l.partition(":")
                    k, v = k.strip().lower(), v.strip()
                    if k == "carica_immagini":
                        k = "file_pc"   # nome vecchio dell'opzione
                    if k not in ammesse:
                        raise ValueError("opzione '%s' non prevista in %s (%s)" % (l.strip(), cosa, ", ".join(ammesse)))
                    opzioni[k] = v
        elif n == "test":
            try:
                peso = float((a or "1").replace(",", "."))
            except ValueError:
                raise ValueError("peso del test non valido: «=== test %s» (un numero, per esempio 2)" % a)
            if peso <= 0:
                raise ValueError("test con peso %s: il peso non può essere 0 (Moodle va in errore mostrando i "
                                 "risultati); per un controllo che dà solo il messaggio usa 0.001" % a)
            test.append({"codice": c, "peso": peso, "extra": ""})
        elif n == "extra":
            if not test:
                raise ValueError("=== extra prima di un === test")
            test[-1]["extra"] = c.strip()
        elif n == "file":
            p = percorso_sito(a, "file")
            if p in files:
                raise ValueError("il file %s compare due volte nella soluzione" % p)
            files[p] = c + "\n" if c else ""
        elif n == "cartella":
            cartelle.append(percorso_sito(a, "cartella"))
        elif n == "immagine":
            parti = a.split()
            if not parti or len(parti) > 2:
                raise ValueError("«=== immagine %s»: scrivi il percorso nel sito e, se il nome è diverso, l'immagine "
                                 "fornita (es. «=== immagine img/logo.png» o «=== immagine img/marchio.png logo.png»)" % a)
            p = percorso_sito(parti[0], "immagine")
            immagini[p] = parti[1] if len(parti) == 2 else p.split("/")[-1]
        elif n == "partenza":
            cosa_p, _, resto = a.partition(" ")
            resto = resto.strip()
            if cosa_p == "file":
                p = percorso_sito(resto, "file")
                if p in p_files:
                    raise ValueError("il file %s compare due volte nel sito di partenza" % p)
                p_files[p] = c + "\n" if c else ""
            elif cosa_p == "cartella":
                p_cartelle.append(percorso_sito(resto, "cartella"))
            elif cosa_p == "immagine":
                parti = resto.split()
                if not parti or len(parti) > 2:
                    raise ValueError("«=== partenza immagine %s»: scrivi il percorso nel sito e, se il nome è diverso, "
                                     "l'immagine fornita (es. «=== partenza immagine img/logo.png»)" % resto)
                p = percorso_sito(parti[0], "immagine")
                p_immagini[p] = parti[1] if len(parti) == 2 else p.split("/")[-1]
            else:
                raise ValueError("«=== partenza %s»: dopo «partenza» scrivi file, cartella o immagine e il percorso "
                                 "(es. «=== partenza file index.html»)" % a)
        else:
            raise ValueError("sezione '=== %s' non prevista in un sito con l'editor "
                             "(options, test, extra, file, cartella, immagine, partenza)" % n)
    verifica = e_verifica(quiz)
    controllo = (opzioni.get("controllo") or ("nascosto" if verifica else "visibile")).lower()
    if controllo not in ("visibile", "nascosto"):
        raise ValueError("«controllo: %s» non valido (visibile o nascosto)" % controllo)
    fornite = [x.strip() for x in re.split(r"[,;]", opzioni.get("immagini", "")) if x.strip()]
    for nome in fornite:
        if not SEGMENTO_RE.fullmatch(nome) or "." not in nome:
            raise ValueError("immagine «%s» non valida in «immagini:»: solo il nome del file, minuscolo (es. logo.png)"
                             % nome)
    for p, nome in immagini.items():
        if nome not in fornite:
            raise ValueError("«=== immagine %s»: l'immagine %s non è tra quelle fornite («immagini:» in === options)"
                             % (p, nome))
    for p, nome in p_immagini.items():
        if nome not in fornite:
            raise ValueError("«=== partenza immagine %s»: l'immagine %s non è tra quelle fornite («immagini:» in "
                             "=== options)" % (p, nome))
    ammessa = (opzioni.get("partenza_in_verifica") or "no").lower()
    if ammessa not in SI + ("no", "false", "0"):
        raise ValueError("«partenza_in_verifica: %s» non valido (sì o no)" % opzioni.get("partenza_in_verifica"))
    if p_files or p_cartelle or p_immagini:
        if tipologia == "consegna_php":
            raise ValueError("il sito di partenza (=== partenza …) non va nelle consegne PHP (lo studente carica il "
                             "suo .zip)")
        if verifica and ammessa not in SI:
            raise ValueError("il sito di partenza (=== partenza …) non va nelle verifiche (niente codice di partenza), "
                             "salvo scelta del docente: «partenza_in_verifica: sì» in === options")
    if "aiuti" in opzioni:
        aiuti = [x.strip().lower() for x in re.split(r"[,;\s]+", opzioni.get("aiuti", "")) if x.strip()]
    elif tipologia == "consegna_php":
        aiuti = []   # senza editor: gli aiuti non servono
    else:
        # niente «aiuti:» nella riga: la preferenza del docente per verifiche o esercitazioni, altrimenti la chiusura
        aiuti = AIUTI_PREFERITI.get("verifiche" if verifica else "esercitazioni")
        if aiuti is None:
            aiuti = list(AIUTI_PREDEFINITI)
        aiuti = [str(x).strip().lower() for x in aiuti if str(x).strip()]
    if aiuti in (["nessuno"], []):
        aiuti = []
    elif aiuti == ["tutti"]:
        aiuti = list(AIUTI_SITO)
    elif any(x not in AIUTI_SITO for x in aiuti):
        raise ValueError("«aiuti: %s» non valido: nessuno, tutti, oppure chiusura, completamento, errori%s"
                         % (opzioni.get("aiuti", ", ".join(aiuti)),
                            "" if "aiuti" in opzioni else " (preferenza del docente in impostazioni/editor)"))
    carica = (opzioni.get("file_pc") or "no").lower() in SI
    if carica and verifica:
        raise ValueError("«file_pc: sì» non va nelle verifiche: riapre il file system del PC dentro SEB")
    php = tipologia in CR_SITO_PHP
    tollerante = (opzioni.get("tollerante") or ("no" if verifica else "sì")).lower()
    if tollerante not in SI + ("no", "false", "0"):
        raise ValueError("«tollerante: %s» non valido (sì o no)" % opzioni.get("tollerante"))
    lasco = php and tollerante in SI
    nome = opzioni.get("nome", "")
    if tipologia == "consegna_php":
        if not nome:
            raise ValueError("manca il nome del file da consegnare (=== options, «nome: torneo.zip»)")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*\.zip", nome):
            raise ValueError("nome del file «%s» non valido: solo minuscole, numeri, - _ e l'estensione .zip" % nome)
        if fornite or immagini:
            raise ValueError("in una consegna PHP le immagini sono nello .zip dello studente: niente «immagini» né "
                             "«=== immagine»")
    database, db = opzioni.get("database", ""), None
    if database:
        dbs = databases_quiz(quiz)
        if database not in dbs:
            raise ValueError("database «%s» non definito nel quiz (database del quiz: %s)"
                             % (database, ", ".join(dbs) or "nessuno"))
        db = db_sqlite(database, dbs[database])
    pagina = percorso_sito(opzioni.get("pagina") or "index.html", "pagina principale")
    if pagina not in files:
        raise ValueError("la soluzione non ha la pagina principale %s (=== file %s)" % (pagina, pagina))
    if not test:
        raise ValueError("nessun controllo: servono uno o più «=== test PESO» con il loro «=== extra»")
    funzioni = funzioni_consegna()
    for t in test:
        if not t["codice"].strip():
            raise ValueError("un «=== test» è vuoto")
        if not t["extra"]:
            raise ValueError("test «%s» senza «=== extra»: la frase che lo studente legge nella colonna Controllo"
                             % t["codice"].split("\n")[0])
        errore = controlla_test_consegna(t["codice"], funzioni)
        if errore:
            raise ValueError(errore)
    if tipologia == "sito_html":
        # l'anteprima è un iframe isolato: queste funzioni lì non si aprono o danno errore, e lo studente non capisce perché
        fuori = sorted(set(re.findall(r"\b(alert|prompt|confirm)\s*\(|\b(localStorage|sessionStorage)\b",
                                      " ".join(c for p, c in files.items() if p.endswith((".js", ".html"))))))
        fuori = [a or b for a, b in fuori]
        if fuori:
            print("AVVISO: riga %s: la soluzione usa %s, che nell'anteprima dell'editor non funziona: meglio un messaggio "
                  "scritto nella pagina, oppure una consegna di file (tracce-dom.md di progettazione-quiz)."
                  % (r.get("pos") or "?", ", ".join(fuori)), file=sys.stderr)
    sito = sito_json(files, cartelle, immagini)
    partenza = sito_json(p_files, p_cartelle, p_immagini) if (p_files or p_cartelle or p_immagini) else ""
    import xml.etree.ElementTree as ET
    template = ET.parse(PROTOTIPO_PHP_SITO if php else PROTOTIPO_CONSEGNA).getroot().find("question/template").text or ""
    uscite = esegui_controlli(template, [t["codice"] for t in test], sito, pagina, php=php, lasco=lasco,
                              database=(database, db) if db else None)
    sbagliati = ["«%s»: %s" % (t["extra"], u.replace("\n", " | ")) for t, u in zip(test, uscite) if u != "OK"]
    if len(uscite) != len(test) or sbagliati:
        raise ValueError("la soluzione (=== file …) non supera tutti i controlli: " + "; ".join(sbagliati or uscite))
    if partenza:
        # il sito di partenza deve lasciare qualcosa da fare: se supera già tutti i controlli, l'esercizio è fatto
        uscite_p = esegui_controlli(template, [t["codice"] for t in test], partenza, pagina, php=php, lasco=lasco,
                                    database=(database, db) if db else None)
        if len(uscite_p) == len(test) and all(u == "OK" for u in uscite_p):
            raise ValueError("il sito di partenza (=== partenza …) supera già tutti i controlli: lo studente non ha "
                             "niente da fare")
    parametri = {AIUTI_SITO[x]: True for x in aiuti}
    if fornite:
        parametri["immagini"] = ", ".join(fornite)
    if carica:
        parametri["file_pc"] = True
    traccia = (opzioni.get("traccia") or "sì").lower()
    if traccia not in SI + ("no", "false", "0"):
        raise ValueError("«traccia: %s» non valido (sì o no)" % opzioni.get("traccia"))
    if traccia not in SI:
        parametri["traccia"] = False   # senza il pannello con la copia del testo della domanda
    anteprima = (opzioni.get("anteprima_php") or "no").lower()
    if anteprima not in SI + ("no", "false", "0"):
        raise ValueError("«anteprima_php: %s» non valido (sì o no)" % opzioni.get("anteprima_php"))
    if anteprima in SI:
        # l'anteprima dell'editor esegue le pagine PHP su Jobe (servizio web di CodeRunner); con il database
        # riceve anche lo script SQL, perché il file .db allegato non è visibile allo studente
        parametri["anteprima_php"] = True
        if db:
            parametri["anteprima_php_db"] = json.dumps({"nome": database, "nomedb": "*" if lasco else database,
                                                        "sql": databases_quiz(quiz)[database]}, ensure_ascii=False)
    return controllo, pagina, test, sito, fornite, parametri, {"php": php, "lasco": lasco, "nome": nome,
                                                               "database": (database, db) if db else None,
                                                               "partenza": partenza}


PROMEMORIA_CONSEGNA_PHP = (
    '<p style="margin: 0 0 6px; color: #555555;">Comprimi la cartella del sito nel file <strong>%s</strong>, '
    'caricalo nel riquadro qui sotto, poi premi <strong>Verifica</strong>.</p>\n'
    '<p style="margin: 0; color: #555555;"><strong>Attenzione:</strong> «OK» vuol dire che il controllo ha trovato '
    'quello che cercava, non che il lavoro è perfetto. <strong>Prova sempre le pagine nel browser</strong> '
    '(con XAMPP) e confrontale con la consegna.</p>')


def soluzione_in_chiaro(sito):
    """I file della soluzione come blocchi di codice, per il feedback generale di una consegna PHP."""
    files = json.loads(sito)["files"]
    parti = ["<p><strong>Una soluzione possibile</strong></p>"]
    for p in sorted(files):
        parti.append("<p><code>%s</code></p>\n<pre>%s</pre>" % (esc_xml(p), esc_xml(files[p].rstrip("\n"))))
    return "\n".join(parti)


def domanda_sito(quiz, r):
    """Sito con l'editor (prototipo html_con_file, interfaccia html_sito), già in Moodle XML; con la tipologia
    sito_php il prototipo è php_sito, che esegue davvero le pagine PHP (stesso template, parametro php). Le immagini fornite
    vanno nel testo della domanda (lo studente le vede nella traccia) e come file di supporto, che il template copia
    nel sito: le prende dalla cartella --immagini allega_immagini.py. Con «controllo: nascosto» (predefinito nelle
    verifiche) pulsante Verifica e risultati dei test sono nascosti, come nell'esercizio con controllo."""
    controllo, pagina, test, sito, fornite, parametri, altro = specifica_sito(quiz, r)
    consegna = r.get("tipologia") == "consegna_php"
    tr = r.get("traccia") or ""
    if not tr.strip():
        raise ValueError("traccia vuota")
    if CAMPO_RE.search(tr) or any(t == "opzioni" for t, _ in leggi_blocchi(tr)):
        raise ValueError("in un sito con l'editor la traccia non ha campi Cloze né opzioni")
    mancanti = [n for n in fornite if not re.search(r"\]\(%s\)" % re.escape(n), tr)]
    if mancanti:
        # le immagini fornite si vedono nella traccia: quelle che la traccia non mostra vanno in fondo
        tr = tr.rstrip() + "\n\n" + " ".join("![%s](%s)" % (n, n) for n in mancanti)
    testo = espandi_codice(html_blocchi(leggi_blocchi(tr)))
    corr = (r.get("correzione") or "").strip()
    gf = espandi_codice(html_blocchi(leggi_blocchi(corr))) if corr else ""
    punti = "%.7f" % float(r.get("punti") or 1)
    nascosto = controllo == "nascosto"
    php = altro["php"]
    parametri_template = dict({"pagina": pagina}, **({"php": 1} if php else {}), **({"lasco": 1} if altro["lasco"] else {}),
                              **({"database": altro["database"][0]} if altro["database"] else {}))
    if altro["database"]:
        testo += "\n" + DISCLAIMER_PHP   # come nelle domande pagina_php: SQLite al posto di MySQL
    if consegna:
        # niente editor: lo .zip si carica come allegato; al posto della casella un promemoria (interfaccia html)
        nome = altro["nome"]
        interfaccia = ("html", esc_xml(json.dumps({"html_src": "globalextra", "enable_in_editor": False})))
        promemoria = cdata(PROMEMORIA_CONSEGNA_PHP % nome)
        allegati = ("1", "1", "10485760", esc_xml(re.escape(nome).replace("\\-", "-")),
                    esc_xml("<p><strong>Il file deve chiamarsi %s, tutto minuscolo e senza spazi.</strong></p>" % nome))
        if not e_verifica(quiz):
            # nelle esercitazioni dopo la consegna si vede una soluzione: con l'allegato non c'è l'editor che la mostri
            gf += soluzione_in_chiaro(sito)
    else:
        interfaccia = ("html_sito", esc_xml(json.dumps(parametri, ensure_ascii=False)) if parametri else "")
        promemoria = ""
        allegati = ("0", "0", "10240", "", "")

    def t(tag, v):
        return "    <%s>%s</%s>\n" % (tag, v, tag)
    x = ['  <question type="coderunner">\n    <name>\n      <text>%s</text>\n    </name>\n' % esc_xml(nome_moodle(quiz, r)),
         '    <questiontext format="html">\n      <text>%s</text>\n    </questiontext>\n' % cdata(testo),
         '    <generalfeedback format="html">\n      <text>%s</text>\n    </generalfeedback>\n' % (cdata(gf) if gf else ""),
         t("defaultgrade", punti), t("penalty", "0.0000000"), t("hidden", "0"), t("idnumber", ""),
         t("coderunnertype", "php_sito" if php else "html_con_file"), t("prototypetype", "0"), t("allornothing", "0"),
         t("penaltyregime", "0"), t("precheck", "0"), t("hidecheck", "1" if nascosto else "0"), t("showsource", "0"),
         t("answerboxlines", "3" if consegna else "18"), t("answerboxcolumns", "100"),
         t("answerpreload", cdata(altro["partenza"]) if altro["partenza"] else ""),
         t("globalextra", promemoria), t("useace", ""), t("resultcolumns", ""), t("template", ""),
         t("iscombinatortemplate", ""), t("allowmultiplestdins", ""), t("answer", cdata(sito)),
         t("validateonsave", "0" if consegna else "1"), t("testsplitterre", ""), t("language", ""), t("acelang", ""),
         t("sandbox", ""), t("grader", ""), t("cputimelimitsecs", ""), t("memlimitmb", ""),
         t("sandboxparams", ""), t("templateparams", esc_xml(json.dumps(parametri_template))),
         t("hoisttemplateparams", "1"), t("extractcodefromjson", "1"), t("templateparamslang", "None"),
         t("templateparamsevalpertry", "0"), t("templateparamsevald", "{}"), t("twigall", "0"),
         t("uiplugin", interfaccia[0]), t("uiparameters", interfaccia[1]),
         t("attachments", allegati[0]), t("attachmentsrequired", allegati[1]), t("maxfilesize", allegati[2]),
         t("filenamesregex", allegati[3]), t("filenamesexplain", allegati[4]),
         t("displayfeedback", feedback_coderunner(quiz, nascosto)), t("giveupallowed", "0"), t("prototypeextra", ""),
         "    <testcases>\n"]
    for c in test:
        x.append('      <testcase testtype="0" useasexample="0" hiderestiffail="0" mark="%.7f" >\n'
                 '      <testcode>\n                <text>%s</text>\n      </testcode>\n'
                 '      <stdin>\n                <text></text>\n      </stdin>\n'
                 '      <expected>\n                <text>OK\n</text>\n      </expected>\n'
                 '      <extra>\n                <text>%s</text>\n      </extra>\n'
                 '      <display>\n                <text>SHOW</text>\n      </display>\n'
                 '    </testcase>\n' % (c["peso"], cdata(c["codice"]), cdata(c["extra"])))
    if altro["database"]:
        # il database delle pagine PHP, file di supporto invisibile allo studente (come in php_mysqli_sqlite)
        x.append('<file name="%s.db" path="/" encoding="base64">%s</file>\n'
                 % (esc_xml(altro["database"][0]), base64.b64encode(altro["database"][1]).decode("ascii")))
    for nome in fornite:
        # file di supporto: il template copia nel sito l'immagine vera (allega_immagini.py la prende dalla cartella)
        x.append('<file name="%s" path="/" encoding="base64">%s</file>\n' % (esc_xml(nome), SEGNAPOSTO_SUPPORTO))
    x.append("    </testcases>\n  </question>\n\n")
    return "".join(x)


COPPIA_RE = re.compile(r"^\s*(.*?)\s*<->\s*(.*?)\s*$")
FB_MATCH = ("<p>Risposta corretta.</p>", "<p>Risposta parzialmente esatta.</p>", "<p>Risposta errata.</p>")


def coppie_traccia(tr):
    """Separa le righe «sinistra <-> destra» (fuori dai blocchi di codice) dal resto della traccia."""
    coppie, resto, fence = [], [], False
    for ln in (tr or "").replace("\r", "").split("\n"):
        if ln.startswith("```"):
            fence = not fence
        m = None if fence else COPPIA_RE.match(ln)
        if m and "<->" in ln:
            coppie.append((m.group(1), m.group(2)))
        else:
            resto.append(ln)
    return coppie, "\n".join(resto)


def domanda_match(quiz, r):
    """Corrispondenza, già in Moodle XML (crea_xml.py non la gestisce): struttura copiata dalle domande
    dell'utente. Righe «elemento <-> corrispondenza»; senza elemento a sinistra è una risposta in più."""
    coppie, resto = coppie_traccia(r.get("traccia"))
    if CAMPO_RE.search(resto) or any(t == "opzioni" for t, _ in leggi_blocchi(resto)):
        raise ValueError("in una corrispondenza la traccia non ha campi Cloze né opzioni")
    domande = [c for c in coppie if c[0]]
    if len(domande) < 2 or len(coppie) < 3:
        raise ValueError("una corrispondenza vuole almeno 2 righe «elemento <-> corrispondenza» e almeno 3 "
                         "corrispondenze in tutto (le righe «<-> …» senza elemento sono risposte in più)")
    for a, b in coppie:
        if not b:
            raise ValueError("riga «%s <->» senza corrispondenza a destra" % a)
        if "`" in b or "<" in b or "**" in b:
            raise ValueError("la corrispondenza «%s» è testo semplice (compare in un menù): niente codice, tag "
                             "o grassetto" % b)
    sx = [a for a, _ in domande]
    if len(set(sx)) != len(sx):
        raise ValueError("due righe con lo stesso elemento a sinistra")
    testo = espandi_codice(html_blocchi(leggi_blocchi(resto)))
    corr = (r.get("correzione") or "").strip()
    gf = espandi_codice(html_blocchi(leggi_blocchi(corr))) if corr else ""
    fbx = lambda tag, t: '    <%s format="html">\n      <text>%s</text>\n    </%s>\n' % (tag, cdata(t), tag)
    x = ['  <question type="matching">\n    <name>\n      <text>%s</text>\n    </name>\n' % esc_xml(nome_moodle(quiz, r)),
         '    <questiontext format="html">\n      <text>%s</text>\n    </questiontext>\n' % cdata(testo),
         '    <generalfeedback format="html">\n      <text>%s</text>\n    </generalfeedback>\n' % (cdata(gf) if gf else ""),
         "    <defaultgrade>%.7f</defaultgrade>\n" % float(r.get("punti") or 1),
         "    <penalty>0.3333333</penalty>\n    <hidden>0</hidden>\n    <idnumber></idnumber>\n",
         "    <shuffleanswers>true</shuffleanswers>\n",
         fbx("correctfeedback", FB_MATCH[0]), fbx("partiallycorrectfeedback", FB_MATCH[1]),
         fbx("incorrectfeedback", FB_MATCH[2]), "    <shownumcorrect/>\n"]
    for a, b in coppie:
        x.append('    <subquestion format="html">\n      <text>%s</text>\n      <answer>\n        <text>%s</text>\n'
                 '      </answer>\n    </subquestion>\n' % (cdata(inl(a)) if a else "", esc_xml(b)))
    x.append("  </question>\n\n")
    return "".join(x)


ETICHETTA_RE = re.compile(r"^(?:\S.*\s)?([A-Z])$")


def alternative_etichettate(opzioni):
    """True se le opzioni sono etichette in ordine, una lettera maiuscola alla fine («Il codice A», «La regola B»,
    «Codice C»…): rimandano ai codici mostrati nella traccia e non vanno mescolate."""
    lettere = []
    for x in opzioni:
        m = ETICHETTA_RE.match(re.sub(r"[*`]", "", x["testo"]).strip())
        if not m:
            return False
        lettere.append(m.group(1))
    return len(lettere) >= 2 and lettere == [chr(ord("A") + i) for i in range(len(lettere))]


def domanda(quiz, r):
    """Restituisce il testo della specifica per una riga."""
    tip = r.get("tipologia")
    if tip in CODERUNNER:
        raise ValueError("tipologia CodeRunner: si crea con le skill domande-coderunner-*, non da questo script")
    if tip in TIPOLOGIE_TOLTE:
        raise ValueError("tipologia «%s» tolta dal plugin (serviva un prototipo senza controlli): trasformala in %s"
                         % (tip, TIPOLOGIE_TOLTE[tip]))
    if tip not in CATALOGO:
        raise ValueError("tipologia mancante o sconosciuta: %r" % tip)
    tipo = CATALOGO[tip][0]
    if tipo == "matching":
        raise ValueError("la corrispondenza non è ancora supportata da crea_xml.py (D1)")
    tr = r.get("traccia") or ""
    if re.search(r"\[\[\d+\]\]", tr):
        raise ValueError("segnaposto [[n]] nella traccia: i campi vanno scritti nella sintassi Cloze di Moodle")
    if tip in LETTURA:
        tr = marca_lettura(tr)
    bl = leggi_blocchi(tr)
    opz = [d for t, d in bl if t == "opzioni"]
    corpo = [b for b in bl if b[0] != "opzioni"]
    correzione = (r.get("correzione") or "").strip()
    s = ["=== question %s" % tipo, "=== name", nome_moodle(quiz, r)]
    opzioni, risposte, extra = {}, [], []
    punti = numero(r.get("punti"))
    if tipo == "description":
        testo = '<div style="%s">\n%s\n</div>' % (FONT, html_blocchi(corpo, pagina=True))
    else:
        testo = html_blocchi(corpo)
    if tipo == "cloze":
        if not CAMPO_RE.search(tr):
            raise ValueError("Cloze senza campi")
        if opz:
            raise ValueError("opzioni ( ) / [ ] in una Cloze: i menù si scrivono come campi MULTICHOICE_S")
    elif tipo in ("multichoice", "truefalse", "shortanswer"):
        if len(opz) != 1:
            raise ValueError("servono le opzioni ( ) / [ ] (un solo gruppo), trovati %d gruppi" % len(opz))
        o = opz[0]
        if not any(x["giusta"] or (x["perc"] or 0) > 0 for x in o):
            raise ValueError("nessuna opzione segnata come giusta: (x) o [x]")
        if tipo == "multichoice":
            multi = any(x["multi"] for x in o)
            giuste = [x for x in o if x["giusta"] and x["perc"] is None]
            assegnati = sum(x["perc"] for x in o if x["perc"] and x["perc"] > 0)
            quota = (100 - assegnati) / len(giuste) if giuste else 0
            # più risposte giuste: le penalità sommano -100%, così chi spunta tutto prende 0;
            # le sbagliate senza percentuale si dividono quello che manca alle penalità scritte a mano
            sbagliate = [x for x in o if not x["giusta"] and x["perc"] is None]
            scritte = sum(x["perc"] for x in o if x["perc"] is not None and x["perc"] < 0)
            penale = 0
            if multi and sbagliate and scritte > -100:
                penale = (-100 - scritte) / len(sbagliate)
            for x in o:
                fr = x["perc"] if x["perc"] is not None else (quota if x["giusta"] else penale)
                risposte.append(((("%.5f" % round(fr, 5)).rstrip("0").rstrip(".")), inl(x["testo"]), inl(x["feedback"])))
            opzioni["defaultgrade"] = punti
            if alternative_etichettate(o):
                # «Il codice A», «La regola B»…: le opzioni rimandano ai codici della traccia, nel loro ordine;
                # mescolate (e numerate a, b, c) non corrisponderebbero più ai codici
                opzioni["shuffleanswers"] = "false"
                opzioni["answernumbering"] = "none"
            if multi:
                opzioni["single"] = "false"
                negative = sum(float(fr) for fr, _, _ in risposte if float(fr) < 0)
                if any(float(fr) <= 0 for fr, _, _ in risposte) and abs(negative + 100) > 0.5:
                    raise ValueError("più risposte giuste: le penalità delle sbagliate devono sommare -100%% (ora %g%%)" % negative)
        elif tipo == "truefalse":
            vero = [x for x in o if x["testo"].lower().startswith("vero")]
            falso = [x for x in o if x["testo"].lower().startswith("falso")]
            if not (vero and falso):
                raise ValueError("vero/falso: servono le due opzioni «Vero» e «Falso»")
            opzioni["defaultgrade"] = punti
            opzioni["correct"] = "true" if vero[0]["giusta"] else "false"
            extra += ["=== feedback true", inl(vero[0]["feedback"]), "=== feedback false", inl(falso[0]["feedback"])]
        else:
            for x in o:
                fr = x["perc"] if x["perc"] is not None else (100 if x["giusta"] else 0)
                risposte.append((("%g" % fr), x["testo"], inl(x["feedback"])))
            opzioni["defaultgrade"] = punti
    elif tipo == "essay":
        if opz:
            raise ValueError("opzioni ( ) / [ ] in una domanda aperta")
        opzioni["defaultgrade"] = punti
        if r.get("tipologia") == "consegna_file":
            opzioni.update(CONSEGNA_FILE)
            tipi = tipi_consegna(r)
            if tipi:
                opzioni["filetypeslist"] = tipi
    if opzioni:
        s += ["=== options"] + ["%s: %s" % kv for kv in opzioni.items()]
    note = (r.get("docente") or "").strip()
    if note:
        s += ["=== note", note]
    s += ["=== questiontext", testo]
    if correzione and tipo not in ("essay", "description"):
        s += ["=== generalfeedback", html_blocchi(leggi_blocchi(correzione))]
    for fr, t, fb in risposte:
        s += ["=== answer %s" % fr, t, "=== feedback", fb]
    s += extra
    if tipo == "essay":
        if correzione:
            s += ["=== graderinfo", html_blocchi(leggi_blocchi(correzione))]
    return "\n".join(s)


def righe_senza_ordine(quiz, righe):
    """Posizioni delle domande SQL il cui risultato non ha un ordine solo (regola «Una sola soluzione giusta per
    l'output» di domande-coderunner-sql). Nei quiz importati da Moodle (IMP) non si controlla: lo ha deciso il docente."""
    if quiz.get("tipoQuiz") == "IMP":
        return []
    from importa_mbz import ordine_non_unico
    dbs = databases_quiz(quiz)
    return [r.get("pos") or r["id"] for r in righe
            if r.get("tipologia") in CODERUNNER and linguaggio_cr(r) == "sql"
            and "RegexGrader" not in (r.get("coderunner") or "") and ordine_non_unico(r.get("coderunner"), dbs)]


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 3:
        raise SystemExit(__doc__)
    export, qid, usc = a
    quiz, righe = carica(export, qid)
    AIUTI_PREFERITI.clear()
    AIUTI_PREFERITI.update(aiuti_editor(export))
    tipo_aiuti = "verifiche" if e_verifica(quiz) else "esercitazioni"
    if tipo_aiuti not in AIUTI_PREFERITI and any(r.get("tipologia") in ("sito_html", "sito_php") for r in righe):
        print("AVVISO: il docente non ha ancora scelto gli aiuti dell'editor per le %s (impostazioni/editor): le domande "
              "con l'editor senza «aiuti:» hanno la chiusura dei tag. Chiediglielo e salva la scelta "
              "(tracce-html.md di progettazione-quiz, «Aiuti dell'editor»)." % tipo_aiuti)
    var = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--varianti=")), "")
    if var:
        scelte = {v.strip().lower() for v in var.split(",") if v.strip()}
        tolte = [r.get("pos") or r["id"] for r in righe
                 if (r.get("tag") or "").strip() and (r.get("pos") or "")[-1:].lower() not in scelte]
        righe = [r for r in righe if not (r.get("pos") or r["id"]) in tolte]
        print("Varianti %s: %d righe lasciate fuori (%s)" % (",".join(sorted(scelte)), len(tolte), ", ".join(tolte)))
    preset = None
    for x in sys.argv[1:]:
        if x.startswith("--preset="):
            preset = x.split("=", 1)[1]
    # quiz importati da un backup (tipo «IMP», senza preset): le impostazioni vengono dal backup (presetMbz)
    preset = preset or PRESET_MBZ.get(quiz.get("tipoQuiz")) or quiz.get("presetMbz") or "esercitazione"
    os.makedirs(usc, exist_ok=True)

    salta = "--salta-coderunner" in sys.argv
    saltate = [r for r in righe if salta and r.get("tipologia") in CODERUNNER and linguaggio_cr(r) not in ("js", "sql", "php")]
    tutte = righe
    righe = [r for r in righe if r not in saltate]
    errori, spec, spec_js, spec_sql, spec_php, web = [], [], [], [], [], []
    for r in righe:
        try:
            if r.get("tipologia") in CR_CONSEGNA:
                web.append(domanda_consegna(quiz, r))
            elif r.get("tipologia") in CR_CONTROLLO:
                web.append(domanda_controllo(quiz, r))
            elif r.get("tipologia") in CR_SITO:
                web.append(domanda_sito(quiz, r))
            elif CATALOGO.get(r.get("tipologia"), ("",))[0] == "matching":
                web.append(domanda_match(quiz, r))
            elif r.get("tipologia") in CODERUNNER:
                lg = linguaggio_cr(r)
                if lg == "sql":
                    spec_sql.append(domanda_sql(quiz, r))
                elif lg == "php":
                    spec_php.append(domanda_php(quiz, r))
                elif lg != "js":
                    raise ValueError("CodeRunner %s: linguaggio non gestito (JavaScript, SQL, PHP)" % lg.upper())
                else:
                    spec_js.append(domanda_cr(quiz, r))
            else:
                spec.append(domanda(quiz, r))
        except ValueError as e:
            errori.append("%s (%s): %s" % (r.get("pos") or r["id"], r.get("titolo") or "", e))
    non_ok = [r.get("pos") or r["id"] for r in righe if r.get("stato") != "approvata"]
    # la posizione sta nel nome della domanda, e dal nome il quiz ritrova le sue domande: due righe non possono averla uguale
    posizioni = [str(r.get("pos") or "").strip() for r in righe]
    for p in sorted({p for p in posizioni if p and posizioni.count(p) > 1}):
        errori.append("posizione %s usata da %d righe (%s): cambia il codice di una" % (
            p, posizioni.count(p), ", ".join("«%s»" % (r.get("titolo") or r["id"]) for r in righe
                                             if str(r.get("pos") or "").strip() == p)))
    # varianti delle verifiche ripetibili: righe con lo stesso tag = una posizione casuale del quiz
    gruppi, avvisi_tag = {}, []
    for r in tutte:
        t = (r.get("tag") or "").strip()
        if t:
            gruppi.setdefault(t.lower(), []).append(r)
            if CATALOGO.get(r.get("tipologia"), ("",))[0] == "description":
                errori.append("%s: una pagina non può avere un tag (le pagine restano fisse)" % (r.get("pos") or r["id"]))
            if re.search(r"\s", t):
                errori.append("%s: tag «%s» con spazi: usa trattini (es. rjs4-T1-assegnamento)" % (r.get("pos") or r["id"], t))
    for k, g in gruppi.items():
        nomi = ", ".join(r.get("pos") or r["id"] for r in g)
        for campo, cosa in (("punti", "punti"), ("pag", "pagina"), ("sezione", "sezione")):
            if len({str(r.get(campo) or "") for r in g}) > 1:
                errori.append("varianti del tag %s (%s) con %s diversi: devono essere uguali" % (g[0]["tag"], nomi, cosa))
        if len(g) < 2:
            avvisi_tag.append("tag %s con una sola variante (%s): la posizione pesca sempre la stessa domanda" % (g[0]["tag"], nomi))
        if len({r.get("tipologia") for r in g}) > 1:
            avvisi_tag.append("varianti del tag %s (%s) di tipologie diverse" % (g[0]["tag"], nomi))
        pos = [i for i, r in enumerate(tutte) if r in g]
        if pos[-1] - pos[0] + 1 != len(g):
            avvisi_tag.append("varianti del tag %s (%s) non consecutive nella scaletta" % (g[0]["tag"], nomi))
    # quando nessuna posizione ha una seconda variante (è pronta solo la «a») basta dirlo una volta
    sole = [g for g in gruppi.values() if len(g) < 2]
    if len(sole) > 1 and len(sole) == len(gruppi):
        avvisi_tag = ["ogni posizione ha una sola variante: tutti gli studenti hanno le stesse domande"] + [
            a for a in avvisi_tag if "con una sola variante" not in a]
    if errori:
        raise SystemExit("ERRORI nelle righe:\n- " + "\n- ".join(errori))

    categoria = categoria_quiz(quiz)
    open(os.path.join(usc, "specifica.txt"), "w", encoding="utf-8").write(
        "=== category\n%s\n%s\n" % (categoria, "\n".join(spec)))
    pjs = os.path.join(usc, "specifica-js.txt")
    if spec_js:
        open(pjs, "w", encoding="utf-8").write("=== category\n%s\n%s\n" % (categoria, "\n\n".join(spec_js)))
    elif os.path.exists(pjs):
        os.remove(pjs)
    psql = os.path.join(usc, "specifica-sql.txt")
    if spec_sql:
        dbs = databases_quiz(quiz)
        if not dbs:
            raise SystemExit("ERRORE: il quiz ha domande SQL ma nessun database (campo «database» del quiz)")
        open(psql, "w", encoding="utf-8").write(
            "=== category\n%s\n" % categoria
            + "".join("=== database %s\n%s\n" % (k, v.strip()) for k, v in dbs.items())
            + "\n" + "\n\n".join(spec_sql) + "\n")
    elif os.path.exists(psql):
        os.remove(psql)
    pphp = os.path.join(usc, "specifica-php.txt")
    if spec_php:
        dbs = databases_quiz(quiz)
        if not dbs:
            raise SystemExit("ERRORE: il quiz ha domande PHP ma nessun database (campo «database» del quiz)")
        open(pphp, "w", encoding="utf-8").write(
            "=== category\n%s\n" % categoria
            + "".join("=== database %s\n%s\n" % (k, v.strip()) for k, v in dbs.items())
            + "\n" + "\n\n".join(spec_php) + "\n")
    elif os.path.exists(pphp):
        os.remove(pphp)
    pweb = os.path.join(usc, "domande-dirette.xml")
    if web:
        open(pweb, "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<quiz>\n'
                                                + xml_categoria(percorso_categoria(categoria)) + "".join(web) + "</quiz>\n")
    elif os.path.exists(pweb):
        os.remove(pweb)

    titoli = quiz.get("titoliSezioni") or {}
    sezioni, cur, visti, tag_nomi = [], None, set(), {}
    for r in tutte:
        t = (r.get("tag") or "").strip()
        if t:
            tag_nomi[nome_moodle(quiz, r)] = t
            if t.lower() in visti:
                continue
            visti.add(t.lower())
        if cur is None or cur["_k"] != r.get("sezione"):
            sez = r.get("sezione") or ""
            cur = {"_k": sez, "titolo": titoli.get(sez, sez), "domande": []}
            sezioni.append(cur)
        voce = {"casuale": t} if t else {"nome": nome_moodle(quiz, r)}
        voce.update({"pagina": int(float(r.get("pag") or 1)), "punti": float(r.get("punti") or 0)})
        # copia PDP: la posizione è tolta se è segnata nella riga (o in una delle sue varianti)
        if r.get("pdp") or (t and any(x.get("pdp") for x in righe if (x.get("tag") or "").strip().lower() == t.lower())):
            voce["pdp"] = True
        cur["domande"].append(voce)
    ptag = os.path.join(usc, "tag.json")
    if tag_nomi:
        json.dump(tag_nomi, open(ptag, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    elif os.path.exists(ptag):
        os.remove(ptag)
    # la prima sezione del quiz è senza titolo se è l'introduzione
    for s in sezioni:
        del s["_k"]
    imp = {"nome": quiz.get("nomeQuiz") or quiz.get("titolo") or categoria, "preset": preset,
           "voto_massimo": quiz.get("voto", 10), "voto_sufficienza": quiz.get("sufficienza", 6),
           "sezioni": sezioni}
    if preset in ("verifica", "studio") and quiz.get("tempo"):
        imp["impostazioni"] = {"timelimit": int(float(quiz["tempo"])) * 60}
    # impostazioni avanzate del quiz: quando mancano valgono quelle del preset
    if quiz.get("navigazione") in ("sequenziale", "libero"):
        imp.setdefault("impostazioni", {})["navmethod"] = "sequential" if quiz["navigazione"] == "sequenziale" else "free"
    if quiz.get("feedback") in ("immediato", "differito"):
        imp["feedback"] = quiz["feedback"]
    # domanda per note e correzioni in apertura (genera_quiz.py): di norma nelle verifiche, si cambia nel quiz
    dn = quiz.get("domandaNote")
    imp["note"] = (dn if dn in ("si", "no") else avanzate_tipo(quiz, preset)["domandaNote"]) == "si"
    if (quiz.get("password") or "").strip():
        imp.setdefault("impostazioni", {})["password"] = quiz["password"].strip()
    # Safe Exam Browser: scelto nel quiz o dal tipo di quiz; il file sta nelle impostazioni della dashboard
    modo_seb = quiz.get("seb") or avanzate_tipo(quiz, preset)["seb"]
    if modo_seb == "manuale":
        imp["seb"] = {"modo": "manuale"}
    elif modo_seb == "file":
        nome_seb, testo_seb = file_seb(export)
        if nome_seb and testo_seb:
            cartella_seb = os.path.join(usc, "seb")
            os.makedirs(cartella_seb, exist_ok=True)
            percorso_seb = os.path.join(cartella_seb, os.path.basename(nome_seb))
            with open(percorso_seb, "w", encoding="utf-8", newline="") as f:
                f.write(testo_seb)
            imp["seb"] = {"modo": "file", "nome": os.path.basename(nome_seb), "file": os.path.abspath(percorso_seb)}
        elif quiz.get("seb") == "file":
            raise SystemExit("ERRORE: il quiz usa Safe Exam Browser con file, ma in impostazioni/seb non c'è il file "
                             "(esportato in EXPORT/impostazioni/seb.json).")
        else:
            print("AVVISO: nessun file di Safe Exam Browser in impostazioni/seb: la verifica usa la configurazione manuale.")
            imp["seb"] = {"modo": "manuale"}
    # domande già in un deposito (importate da un backup): il loro stamp d'origine, per riusarle senza doppioni
    stamp_o = {nome_moodle(quiz, r): r["stampOrigine"] for r in righe if (r.get("stampOrigine") or "").strip()}
    if stamp_o:
        imp["stamp"] = stamp_o
    # deposito di destinazione: le domande vanno nella banca del deposito invece che in quella del quiz
    avvisi_dep = []
    dep_id = (quiz.get("deposito") or "").strip()
    if dep_id:
        dep = next((d for d in depositi(export) if d.get("id") == dep_id), None)
        if not dep:
            raise SystemExit("ERRORE: il quiz va nel deposito «%s», che non è tra i depositi delle impostazioni "
                             "(impostazioni/depositi, esportato in EXPORT/impostazioni/depositi.json)." % dep_id)
        imp["banca"] = {k: dep[k] for k in ("contextid", "cmid", "top_id", "top_stamp")}
        nota_cat = next((c for c in dep.get("categorie", []) if c.get("nome") == categoria), None)
        if nota_cat and nota_cat.get("stamp"):
            imp["banca"].update({"categoria_id": nota_cat.get("id") or 99303, "categoria_stamp": nota_cat["stamp"]})
        else:
            avvisi_dep.append("la categoria «%s» non è tra le categorie note del deposito «%s»: le domande ci vanno solo "
                              "se la categoria l'ha creata un quiz della dashboard e l'hai spostata tu nel deposito; "
                              "altrimenti Moodle le mette, nascoste, nella banca di sistema" % (categoria, dep.get("nome", dep_id)))
        avvisi_dep.append("ripristina il backup nel corso «%s»: solo lì Moodle scrive nella banca del deposito"
                          % dep.get("corso", dep.get("nome", dep_id)))
    json.dump(imp, open(os.path.join(usc, "impaginazione.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("OK: %d domande (%d CodeRunner JavaScript, %d CodeRunner SQL, %d CodeRunner PHP, %d scritte direttamente in XML: esercizi HTML/CSS, consegne con controllo automatico e corrispondenze), %d sezioni, %g punti, preset %s -> %s"
          % (len(spec) + len(spec_js) + len(spec_sql) + len(spec_php) + len(web), len(spec_js), len(spec_sql), len(spec_php), len(web), len(sezioni), sum(d["punti"] for s in sezioni for d in s["domande"]), preset, usc))
    if gruppi:
        print("VERIFICA RIPETIBILE: %d posizioni casuali per tag, %d varianti in tutto" % (len(gruppi), sum(len(g) for g in gruppi.values())))
    for a in avvisi_tag:
        print("ATTENZIONE: " + a)
    for a in avvisi_dep:
        print("DEPOSITO: " + a)
    senza_ordine = righe_senza_ordine(quiz, righe)
    if senza_ordine:
        print("ATTENZIONE: query con il risultato in un ordine non unico (manca l'ORDER BY o ci sono pari merito): %s. "
              "CodeRunner confronta le righe nell'ordine: una query giusta può non passare." % ", ".join(senza_ordine))
    if non_ok:
        print("ATTENZIONE: righe non ancora approvate: " + ", ".join(non_ok))
    if saltate:
        print("RIGHE CODERUNNER LASCIATE FUORI (da produrre con le loro skill e unire all'XML; "
              "l'.mbz va rifatto con l'XML unito): " + ", ".join("%s %s" % (r.get("pos"), r.get("titolo")) for r in saltate))


if __name__ == "__main__":
    main()
