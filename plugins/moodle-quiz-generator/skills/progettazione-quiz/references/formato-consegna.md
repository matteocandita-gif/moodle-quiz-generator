# Formato delle tracce: dalla dashboard a Moodle

Da leggere quando scrivi le tracce (il dettaglio), non per la scaletta. La parte 2 legge il database della dashboard e trasforma le righe con le convenzioni qui sotto, senza ritrascrizioni; si ferma con l'elenco delle righe che non le rispettano. La dashboard segnala gli stessi problemi negli avvisi.

## Che cosa va in Moodle

| Campo | Va in Moodle | Contenuto |
|---|---|---|
| `traccia` | sì | quello che vede lo studente, in Markdown con le convenzioni sotto |
| `correzione` | sì | domande aperte: indicazioni per chi corregge (criteri, mezzo punto, soluzione); altre domande: feedback generale |
| `coderunner` | sì | solo domande CodeRunner: soluzione, codice di partenza e test (file `tracce-….md` del linguaggio) |
| `tag` | sì | solo verifiche ripetibili: il tag della posizione; le righe con lo stesso tag sono varianti (sotto) |
| `docente` | no | note interne: il ragionamento sulla domanda; nelle verifiche, per gli esercizi CodeRunner, in fondo la riga `Griglia:` con i punti parziali |
| `nota` | no | spiegazione di una modifica «da rivedere» |
| `sezione`, `pag`, `punti`, `pos`, `titolo`, `tipologia` | sì | sezione del quiz, pagina, punti nel quiz, nome della domanda, tipo Moodle |

Categoria e nomi delle domande vengono da `lezione` e `argomento` del quiz (`regole-comuni.md`, «Nomi»); le impostazioni dell'`.mbz` dal tipo di quiz (`preset.md`).

## Convenzioni della traccia

- Markdown: paragrafi (ogni a capo dentro un paragrafo resta un a capo, `<br>`; la riga vuota apre un nuovo paragrafo: così lo schema relazionale si scrive una relazione per riga, senza righe vuote in mezzo), `**grassetto**`, `*corsivo*`, `__sottolineato__` (la chiave primaria negli schemi delle tabelle), `` `codice` ``, blocchi di codice tra tre apici inversi con il linguaggio (```` ```html ````; con ```` ```html anteprima ```` accanto al codice compare il risultato nel browser, l'HTML stesso interpretato: solo per snippet brevi di tag della lezione, senza script né stili; con ```` ```html risultato ```` compare il solo risultato, senza il codice, in un riquadro a forma di finestra del browser con la barra «Visualizzazione nel browser»: per esempi svolti, consegne ed esercizi «dal risultato al codice», solo quando l'output ha più elementi; dentro può esserci anche una sola immagine, `![testo alternativo](nome.png)`, per le schermate dei form; con ```` ```testo ```` un testo da leggere per intero, per esempio un prompt da analizzare, in un riquadro che va a capo da solo, senza barra di scorrimento; per ```` ```js leggere ```` e ```` ```js esempio ```` vedi «Codice da leggere» sotto), elenchi `-` e `1.`, tabelle con `|`, titoli `#` e `##`.
- **Immagini**: `![testo alternativo](nome.png)`, anche in una riga a sé o dentro un riquadro, solo nel testo della domanda o della pagina (non nelle opzioni, nei feedback, nella correzione né nei campi Cloze). Si scrive solo il nome del file, senza cartella: le immagini di un quiz stanno tutte in una cartella, indicata nelle `note` del quiz e passata a `genera_quiz.py --immagini=CARTELLA`. Il testo alternativo descrive l'immagine. `da_dashboard.py` la scrive come `<img src="@@PLUGINFILE@@/nome.png">` (larghezza al massimo quella della pagina), `allega_immagini.py` incorpora il file nell'XML e `crea_mbz.py` lo mette nel backup. Nella dashboard l'immagine si vede nell'anteprima se il file è stato caricato nella pagina; altrimenti c'è un riquadro con il nome e il testo alternativo (`dashboard-pagina.md`, «Immagini dell'anteprima»). I diagrammi E/R delle domande si fanno con la skill `diagrammi-er`, con contesti diversi da quelli delle pagine.
- **File da scaricare**: `[testo del link](sito-scuola.zip)` nel testo della domanda o della pagina, per dare agli studenti un file pronto (una pagina `.html` da modificare, la cartella di un sito in `.zip`). Come per le immagini si scrive solo il nome del file, che sta nella stessa cartella delle immagini del quiz (`--immagini=CARTELLA`): `da_dashboard.py` lo scrive come link al file allegato alla domanda, con il download forzato (così anche una pagina `.html` si scarica invece di aprirsi), `allega_immagini.py` incorpora il file e `crea_mbz.py` lo mette nel backup. Tipi ammessi: `.zip`, `.html`, `.htm`, `.css`, `.js`, `.txt`, `.pdf`, `.docx`, `.xlsx` e le immagini. La traccia dice dove salvare il file e, per lo `.zip`, di **estrarlo** («Estrai tutto») prima di lavorarci. Nella dashboard il link compare sottolineato, con il nome del file, e il file va caricato anche lì (`dashboard-pagina.md`, «Immagini dell'anteprima»): serve a «Esporta». `[testo](https://…)` è invece un link a un sito, che si apre in una scheda nuova.
- **Pagine** (tipologie della famiglia «Pagine»): scritte già nella forma finale, in seconda persona plurale. `#` è il titolo della pagina. Riquadri:
  ```
  :::giallo Esempio svolto
  Testo del riquadro, anche con codice.
  :::
  ```
  Colori: blu (definizioni), giallo (esempi svolti), verde, arancio (N.B.), rosso.
- **Scelte** (risposta multipla, vero/falso, risposta breve): un gruppo di righe, una per opzione.
  ```
  (x) risposta giusta
      > feedback della risposta
  ( ) risposta sbagliata
      > feedback
  ```
  Più risposte giuste: `[x]` e `[ ]`; le giuste si dividono il 100% e le sbagliate senza percentuale si dividono una penalità del −100% (con tre sbagliate −33.33333 ciascuna), così chi spunta tutto prende 0. Percentuali esplicite: `[x 50%]`, penalità `[ -50%]`. Le penalità devono sommare −100%: se ne scrivi qualcuna a mano, le sbagliate senza percentuale si dividono quello che manca (lo script si ferma se la somma non torna). La traccia dice «Seleziona tutte le risposte corrette» (l'istruzione standard di Moodle è nascosta). Quando le opzioni rimandano a codici mostrati nella traccia (**Codice A**, **Codice B**… e opzioni «Il codice A», «Il codice B»…, oppure «La regola A»…), le opzioni si scrivono nell'ordine delle lettere: la parte 2 le riconosce dalla lettera finale e non le mescola né le numera, così l'opzione resta accanto al codice a cui si riferisce. Vero/falso: due opzioni «Vero» e «Falso». Risposta breve: una sola `(x)`, la risposta giusta (si usa solo quando la risposta è una e senza varianti); gli errori prevedibili si scrivono come `( )` con il loro feedback. Non si usa `( ) *` («qualsiasi altra risposta»): nella dashboard sembra un'opzione e non si capisce (lo script la accetta ancora, per le domande vecchie).
- **Corrispondenza**: una riga per coppia, `elemento <-> corrispondenza`; una riga che comincia con `<->`, senza elemento, è una risposta in più che non corrisponde a niente. Il testo fuori dalle righe `<->` è la consegna.
  ```
  `color` <-> Cambia il colore del testo
  `font-size` <-> Cambia la dimensione del carattere
  `text-align` <-> Sposta il testo a sinistra, al centro o a destra
  <-> Cambia la distanza tra una riga e l'altra
  ```
  Almeno 2 elementi e almeno 3 corrispondenze in tutto (regola di Moodle). A sinistra il testo in linea (`` `codice` ``, grassetto); a destra solo testo semplice, perché compare in un menù a tendina. Le corrispondenze si mescolano; la `correzione` diventa il feedback generale; i feedback standard («Risposta corretta.» …) e il numero di risposte giuste sono quelli delle domande dell'utente.
- **Codice da leggere** (non eseguibile): nella traccia delle domande di lettura (`teoria_aperta`, `debug_motivazione`, `tracciamento`, `lettura_output`, `trova_errore`) i blocchi JavaScript, PHP, SQL e HTML diventano da soli non eseguibili: la parte 2 (`da_dashboard.py`) li marca e il `<pre>` esce identico, con gli stessi colori, ma con alcuni caratteri sosia (lettere cirilliche nelle parole chiave, spazi a larghezza zero dopo gli operatori), circa uno per riga, ciascuno controllato con l'interprete perché da solo blocchi l'esecuzione. Copiato in una domanda CodeRunner o nella console, il codice dà un errore. In HTML c'è uno spazio a larghezza zero nel nome di ogni tag: copiato nell'anteprima o in un file, il browser non riconosce i tag e mostra solo il testo, senza errori. Marcatori sul blocco, da scrivere solo nei casi particolari: ```` ```js leggere ```` per un codice da leggere in un'altra tipologia (per esempio una risposta multipla «che cosa stampa questo codice?»); ```` ```js esempio ```` per un codice di riferimento dentro una domanda di lettura, che gli studenti devono poter copiare e usare. La `correzione`, le pagine, gli esempi svolti e i feedback non si toccano mai. Nella dashboard il codice si vede normale.
- **Campi Cloze**: nella sintassi di Moodle, dentro il testo o dentro i blocchi di codice: `<{1:SHORTANSWER:=h1}>`, `{1:MULTICHOICE_S:=giusta#Feedback~sbagliata#Feedback}`, `{1:NUMERICAL:=4:0#Feedback}`. Si escapano solo `}` `#` `~`; nei campi a risposta niente tag (il campo contiene il nome del tag, parentesi e barra stanno nel codice). Il peso dei campi è il numero prima dei due punti; nel quiz contano i punti della riga.

Il formato di «Soluzione e test» e le regole di ogni linguaggio stanno in un file per linguaggio: `tracce-javascript.md`, `tracce-sql.md` (con il database del quiz), `tracce-php.md`, `tracce-html.md` e `tracce-consegna.md`.

## Consegna di un file

Tipologia `consegna_file`: domanda aperta (essay) senza campo di testo, con un solo file da caricare, obbligatorio, di tipo `.html`, `.htm` o `.css`; altri tipi riga per riga con `tipi: .zip` in `=== options` (nella dashboard «Opzioni della consegna»), per esempio per la cartella di un sito compressa. `traccia`: il file da preparare, con il nome e i requisiti, e come caricarlo; `correzione`: i criteri per chi corregge (in Moodle le informazioni per chi corregge). Si usa nelle verifiche, per verificare che lo studente abbia creato davvero un file. Nelle esercitazioni ogni consegna di file è invece una «Consegna con controllo automatico» (`consegna_auto`), con le regole e il formato in `tracce-consegna.md`.

## Verifiche ripetibili (domande casuali per tag)

Le varianti di una posizione sono righe con lo stesso `tag` (un tag per posizione, unico nel sito, per esempio `rjs4-T1-assegnamento`; niente spazi) e la posizione con la lettera della variante (`T1a`, `T1b`, …). Le varianti hanno **stessi punti, pagina e sezione** (errore se no), di norma la stessa tipologia e gli stessi minuti, e stanno di seguito nella scaletta. Le pagine (istruzioni) non hanno tag e restano fisse. Nella dashboard le varianti di una posizione si vedono come una riga sola (dettaglio in `dashboard.md`).

In parte 2 tutte le varianti vanno nella banca del quiz con il loro tag (`genera_quiz.py` aggiunge i `<tags>` all'XML); nel `.mbz` ogni posizione diventa una domanda casuale che pesca dalla categoria della lezione una domanda con quel tag, con i punti della posizione. Nel backup gli id dei tag sono inventati (da 9900001): al ripristino Moodle ricrea i tag per nome e aggiorna il filtro. Nella dashboard e nei totali ogni posizione conta una volta; le varianti hanno lo stesso numero di domanda.
