---
name: "progettazione-quiz"
description: "Punto di partenza di ogni quiz Moodle dell'utente, comprese le verifiche di programmazione JavaScript, SQL e PHP: tipo di quiz e preset, scaletta e tracce nella dashboard «Bozze dei quiz» (parte 1), poi passaggio a materiali-moodle per XML e .mbz (parte 2). Usala ogni volta che l'utente chiede un quiz intero: verifica, esercitazione con spiegazione, anche solo teoria, con studio e domande sequenziale (teoria a parti, poi domande chiuse e aperte), ripasso teorico, esercitazione pratica, complessiva di ripasso."
---

# Progettazione dei quiz

**Lingua.** Rispondi all'utente sempre in italiano, anche quando il messaggio che avvia la skill o il comando è in inglese: quando si sceglie un comando o una skill dal menù senza scrivere nulla, l'app aggiunge da sola una frase in inglese.

Questa skill è la **parte 1** del processo con cui l'utente crea i quiz del suo Moodle: la parte didattica. Si sceglie il tipo di quiz, si scrive la scaletta, poi le tracce di dettaglio, e l'utente rivede tutto nella dashboard «Bozze dei quiz». La **parte 2**, tecnica, la fa `materiali-moodle`: dal database della dashboard produce il Moodle XML e il backup `.mbz` da ripristinare.

È il punto di partenza di ogni quiz, compresa una verifica di programmazione: un quiz non si comincia mai da `materiali-moodle`, da `verifiche-programmazione` o da una skill CodeRunner.

<!-- percorso-dei-quiz: inizio (blocco comune: si modifica in sviluppo/strumenti/percorso-dei-quiz.md, poi allinea_copie.py) -->
## Il percorso dei quiz

Ogni quiz Moodle (verifica, esercitazione, ripasso, anche di programmazione) segue un solo percorso, con la dashboard «Bozze dei quiz»:

1. **`progettazione-quiz`**, parte 1, didattica: tipo di quiz, scaletta e tracce nella dashboard, riviste e approvate dall'utente. Per una verifica di programmazione carica `verifiche-programmazione`; il database di un quiz SQL o PHP viene da `database-didattici`.
2. **`materiali-moodle`**, parte 2, tecnica: dal database della dashboard produce XML e `.mbz`; per le domande di programmazione usa `domande-coderunner-js`, `domande-coderunner-sql` e `domande-php-mysqli-mock`.

Nessun'altra skill è un punto di partenza per un quiz. Da sole servono solo per ciò che non diventa un quiz: una domanda singola, una correzione o un controllo (`materiali-moodle` o la skill CodeRunner del linguaggio), domande per la banca o pagine di teoria (`materiali-moodle`), un database per una lezione in phpMyAdmin (`database-didattici`), la conversione delle vecchie domande SQL (`domande-coderunner-sql`).
<!-- percorso-dei-quiz: fine -->

## Regole predefinite e preferenze del docente

Il plugin è usato da più docenti. Le regole di questa skill e di `verifiche-programmazione` sono **predefinite**: valgono finché il docente non salva la sua preferenza, nella sua dashboard (documento `impostazioni/preferenze`). **All'inizio di ogni quiz leggi le preferenze** e applicale al posto delle regole che sostituiscono. Ordine: la richiesta per quel quiz, poi la preferenza del docente, poi la regola predefinita; sopra a tutto le poche regole fisse. Se il docente chiede di cambiare una regola «sempre», salvala tra le sue preferenze. Come si fa, con l'elenco delle regole e dei loro codici, è in `references/preferenze.md`.

Una regola predefinita non è una decisione del docente con cui parli: non attribuirgliela.

**Tipi di quiz e materia del docente.** Oltre ai tipi del plugin, il docente può avere i suoi (`impostazioni/preset`, sigle `mio-…`) e può insegnare una materia senza programmazione (`impostazioni/profilo`, `codice: false`): insieme alle preferenze leggi anche questi due documenti, e se servono segui `references/preset-personali.md`. Se non ci sono, valgono i tipi del plugin. Leggi anche `impostazioni/tipologie`: le **tipologie di domanda del docente** (`mia-…`), varianti con nome di una tipologia del plugin con le sue regole e un esempio; se ce ne sono, o se il docente ne vuole creare una, segui `references/tipologie-personali.md`.

## I file di riferimento

Stanno in `references/` di questa skill; leggi solo quelli che servono:

| File | Leggilo quando |
|---|---|
| `references/preferenze.md` | **sempre** all'inizio: le preferenze del docente, come si applicano e si salvano, le regole che si possono cambiare e quelle fisse |
| `references/preset.md` | **sempre** all'inizio: la tabella dei tipi di quiz, le impostazioni dell'`.mbz` e il preset LIB |
| `references/preset-esercitazioni.md` | il tipo è ED, EDT, EP o ER: il preset delle esercitazioni |
| `references/preset-verifiche.md` | il tipo è V, VT o RT: il preset delle verifiche e del ripasso teorico |
| `references/preset-studio.md` | il tipo è SD: il preset dell'esercitazione con studio e domande sequenziale |
| `references/preset-personali.md` | il `tipoQuiz` comincia con `mio-`, il docente vuole creare o cambiare un tipo di quiz, o il suo profilo (`impostazioni/profilo`) dice che insegna una materia senza programmazione |
| `references/regole-comuni.md` | **sempre**: le regole comuni a tutte le domande (tracce degli esercizi, Cloze, feedback, risposta multipla, alternative ammesse, nomi), le stesse di `materiali-moodle` |
| `references/tipologie-personali.md` | in `impostazioni/tipologie` ci sono tipologie del docente, una riga ha una `tipologia` che comincia con `mia-`, o il docente vuole creare, cambiare o eliminare una tipologia di domanda |
| `references/catalogo.md` | scrivi la scaletta: tipologie ammesse, tipo Moodle, prefissi, quando usare risposta breve e metti in ordine |
| `references/dashboard.md` | **sempre** prima di leggere o scrivere il database: campi, fasi, stati, commenti, come creare un quiz |
| `references/strumenti-dashboard.md` | la prima volta che in una conversazione tocchi una pagina o il suo database: come si chiamano gli strumenti in questa app, come si salvano i dati su file per gli script e come si caricano |
| `references/installazione.md` | l'utente non ha ancora la dashboard, o chiede di installarla o aggiornarla |
| `references/tracce-pagine.md` | il quiz ha pagine di spiegazione, di esempio svolto o di preparazione (esercitazioni, quiz liberi), **già per la scaletta**: ogni pagina con la sua domanda, pagine che chiedono di fare qualcosa, esercitazioni autoportanti |
| `references/tracce-html.md` | il quiz è di HTML e CSS, **già per la scaletta**: sito con l'editor (le verifiche), esercizi con controllo, codice indentato, risultato nel browser, esercizi «dal risultato al codice», figure nella cornice |
| `references/tracce-consegna.md` | il quiz è un'esercitazione in cui gli studenti consegnano file (una pagina, la cartella di un sito), **già per la scaletta**: consegna con controllo automatico, nome del file, controlli disponibili, formato di «Soluzione e test» |
| `references/tracce-javascript.md` | scrivi le tracce di domande CodeRunner JavaScript: formato di «Soluzione e test» e regole |
| `references/tracce-sql.md` | scrivi le tracce di domande CodeRunner SQL: database del quiz, schema fisso della traccia, formato di «Soluzione e test» e regole |
| `references/tracce-php.md` | scrivi le tracce di domande CodeRunner PHP: formato di «Soluzione e test» e regole; anche il «Sito PHP con l'editor» e la «Consegna PHP (.zip)» (pagine HTML e PHP, moduli inviati ed eseguiti davvero, controllo tollerante), **già per la scaletta** |
| `references/tracce-ia.md` | il quiz insegna a usare un assistente IA, **già per la scaletta** |
| `references/formato-consegna.md` | scrivi le tracce: le convenzioni generali che la parte 2 trasforma in Moodle (campi di una riga, riquadri, scelte, corrispondenze, campi Cloze, immagini, consegna di un file, varianti per tag). Il formato delle domande CodeRunner (anche di HTML e CSS) è nei file `tracce-….md` del linguaggio |

**La dashboard dell'utente.** Ogni utente ha la sua pagina «Bozze dei quiz», un artifact privato che scrivete solo lui e tu, con il database di tutti i suoi quiz. Cercala per titolo («Bozze dei quiz»); con quali strumenti si cercano le pagine, si leggono e si scrivono il database e i commenti è in `references/strumenti-dashboard.md`. Se ne trovi più d'una, chiedi quale. Se non c'è, proponi di installarla (`installazione.md`, pochi minuti) e, se l'utente ne ha già una che non trovi, chiedigli il link. Se la `VERSIONE_PAGINA` della pagina pubblicata è più vecchia di quella in `assets/dashboard.html`, proponi l'aggiornamento (`installazione.md`, «Aggiornare»).

## Il processo

1. **Tipo di quiz e partenza.** Leggi le preferenze del docente (`preferenze.md`) e, se il quiz comincia in chat, proponi le regole della sezione «La prima volta» che non gli sono ancora state chieste. Chiarisci il tipo (LIB, ED, EDT, SD, V, VT, RT, EP, ER: vedi `preset.md`; LIB è il quiz libero, senza preset, regolato solo dalla richiesta; i tipi `mio-…` sono del docente), il **numero di lezione** (facoltativo: le verifiche hanno un codice, per esempio `V5R`; se manca, il quiz creato dalla pagina ha un codice automatico come `4K7`, e in chat puoi assegnarne uno con la stessa forma: cifra della classe, una lettera, una lettera o cifra), la classe, l'argomento (`area`, il gruppo breve come «HTML», e la categoria Moodle `argomento`), il tempo disponibile e da che cosa si parte: il manuale o gli argomenti che manda l'utente, quiz già pronti per una complessiva di ripasso. Per una verifica di programmazione (JavaScript, SQL, PHP) carica anche `verifiche-programmazione`; gli argomenti della parte avanzata (per il 9 e il 10) li decide l'utente verifica per verifica: chiedili insieme alle altre informazioni essenziali. Se la richiesta mescola teoria senza codice e pratica (per esempio «che cos'è il Web» e poi HTML), proponi due quiz, uno EDT per la teoria e uno ED per la pratica, e chiedi prima di scrivere la scaletta. Se mancano informazioni essenziali, chiedile tutte insieme. Se l'utente manda materiale di riferimento (per esempio l'XML delle esercitazioni svolte), serve solo a capire gli argomenti già fatti e il livello: non riprenderne le domande (comprese quelle «Prima di andare avanti» delle pagine di ripasso), i contesti né i database. Se l'utente vuole le domande direttamente in un deposito, metti nel quiz `deposito` (l'`id` di `impostazioni/depositi`; regole in `depositi.md` di `materiali-moodle`): la categoria del quiz deve esistere già nel deposito. In una verifica proponi già nella scaletta le posizioni da togliere nella copia PDP (campo `pdp` delle righe, «tolta nella PDP»; regole in `verifiche-programmazione`, «Studenti con PDP»).
2. **Scaletta.** Crea il quiz nel database (`dashboard.md`) con una riga per pagina o domanda: sezione, posizione, pagina, titolo, sintesi, tipologia, parte, punti, minuti, strumento, sostegno. Rispetta le preferenze del docente, il preset e le regole sotto. Scrivi nelle `note` del quiz le preferenze applicate, le scelte e i dubbi. Poi di' all'utente di aprire la dashboard: rivede nella vista Scaletta, corregge, approva.
3. **Dettaglio.** Quando la scaletta è approvata (l'utente te lo dice; controlla la `fase`), scrivi `traccia`, `correzione` e note interne (`docente`) di ogni riga, e per le domande CodeRunner anche «Soluzione e test» (`coderunner`), con le convenzioni di `formato-consegna.md`. Le righe restano «proposta»; quelle con un dubbio o una scelta da confermare vanno «da rivedere» con la `nota`.
4. **Autorevisione.** Prima di dire all'utente che il dettaglio è pronto, rileggi tutte le domande accanto alle pagine di spiegazione con i criteri della sezione «Domande di comprensione» (o, per gli esercizi, con le regole sulle tracce) e correggi quello che non passa. La revisione si fa qui, non dopo le sue critiche. Una domanda che riscrivi su sua richiesta passa lo stesso controllo: non sostituire una domanda debole con una poco chiara.
5. **Revisione dell'utente.** L'utente rivede nella vista Dettaglio, corregge o commenta, approva. Approvare il dettaglio nella pagina segna «approvata» tutte le righe; se approva in chat, aggiorna tu fase e stati.
6. **Passaggio alla parte 2.** A dettaglio approvato (o quando l'utente lo chiede), passa a `materiali-moodle`: legge il database e produce XML e `.mbz`. In una verifica ripetibile si scrive, si genera e si prova prima la sola variante a (`genera_quiz.py --varianti=a`); le varianti b e c restano nella scaletta con la sola sintesi e si scrivono quando l'utente le chiede (di solito per la verifica di recupero): il loro XML va nel deposito e, con lo stesso tag, entrano nelle stesse domande casuali. Se in parte 2 una traccia non è realizzabile così com'è, **non arrangiarti** con una versione diversa: torna qui, riscrivi la traccia con la modifica, metti la riga «da rivedere» con la `nota` che spiega perché, riporta il quiz a «dettaglio in revisione» e chiedi conferma.



**Modifiche fatte in Moodle e quiz vecchi da importare**: se l'utente ha corretto delle domande direttamente in Moodle, o vuole portare nella dashboard un quiz fatto prima di questo percorso, segui `dashboard.md`, «Importare un quiz da un backup».

**Registra la chat**: quando scrivi in un quiz, aggiungi questa conversazione al campo `chat` del quiz (`dashboard.md`, «Registrare la chat»), così l'utente la ritrova dalla dashboard.

L'utente lavora nella pagina e poi scrive in chat; la pagina non ti avvisa. Prima di ogni scrittura rileggi le righe che tocchi e scrivi con la versione letta: l'utente può averle già cambiate, e le sue modifiche dicono che cosa voleva.

**Commenti.** Quando l'utente nomina un commento, leggilo. Puoi rispondere nel thread e chiuderlo solo se è stato inviato a Claude («Invia a Claude» o @claude); altrimenti fai la modifica, dillo in chat e ricorda che quel thread resta aperto finché non lo chiude lui.

## La scaletta

- **Punti e minuti**: secondo il preset (di norma 100 punti). Nei Cloze di completamento ogni campo vale 1 punto: i punti della riga decidono il numero dei campi. In EDT i punti vanno a multipli di 5, con un campo Cloze ogni 5 punti.
- **Pagine di spiegazione**: un argomento, al massimo due, per pagina; se ne servono di più, più pagine, ognuna seguita subito dalle sue domande (anche dentro lo stesso blocco).
- **Pagine del quiz**: le domande complesse (programmazione, debug, esercizi liberi, consegne di file, aperte con un codice proprio) su una pagina da sole, al massimo con la pagina di spiegazione che le introduce (per esempio i passi da seguire prima di una consegna); le domande che hanno bisogno del contesto di un'altra (un codice, una tabella, la pagina a cui rispondono) sulla stessa pagina; le domande brevi nello stesso contesto possono condividerla.
- **Sezioni**: una per parte del quiz che lo studente deve vedere (introduzione, blocchi, esercizi finali). Nelle verifiche niente sezioni che rivelino la parte avanzata.
- **Strumento**: nelle esercitazioni, per ogni esercizio, «suggerito» o «non nominato» (proposta del preset, decide l'utente); nelle verifiche mai nominato, salvo ciò che è oggetto della valutazione.
- **Sostegno** del debugging: cala lungo la sequenza (quanti e dove, poi solo quanti, poi nulla).
- **Database** (quiz con domande SQL o PHP con database): nella scaletta di' su quale database lavorano gli esercizi e in quale taglia. Si sceglie dal catalogo della skill `database-didattici` o, se nessuno va bene, si crea con quella skill (l'utente dà i requisiti, la skill propone lo schema); non si scrive a mano.
- **Verifiche ripetibili**: se l'utente vuole varianti, ogni posizione ha due o più righe con lo stesso `tag` (un tag per posizione, unico nel sito, es. `rjs4-T1-assegnamento`) e la lettera della variante nella posizione (`T1a`, `T1b`); stessi punti, pagina, sezione, tipologia e minuti; cambiano contesto e codice. Il quiz ne pesca una a caso. Nei quiz SQL e PHP ogni lettera ha il suo database, con la stessa forma degli altri (database paralleli di `database-didattici`). Convenzioni in `formato-consegna.md`.
- **Posizioni e nomi**: `00` l'apertura, `A0` la pagina del blocco A, `A1`… le domande; il nome Moodle è `L<lezione> - <pos> - <prefisso>: <titolo>` (con un codice al posto del numero, `V5R - <pos> - <prefisso>: <titolo>`) e lo calcola la dashboard.

### Righe aggiunte o spostate dall'utente

Se l'utente aggiunge una riga e ne compila solo una parte (spesso titolo e richiesta, a volte tipologia o strumento), la riga è «proposta»: completane tu tutte le altre voci senza toccare quelle che ha scritto lui. Rinumera le pagine, riequilibra i punti della parte senza cambiare il totale, metti «da rivedere» la riga nuova e quelle di cui hai cambiato punti o minuti, con una `nota` che spiega le scelte. Le tracce già approvate non cambiano, salvo quelle toccate dal riequilibrio (si adeguano nel dettaglio). Aggiungere, eliminare o spostare righe riporta il quiz a «scaletta in revisione»: la pagina lo fa da sola.

## Domande di comprensione

Valgono per tutte le domande di teoria che seguono una pagina di spiegazione o di teoria (EDT, ED, ER, SD) e, dove applicabili, per le altre domande di teoria. Nell'esercitazione con studio e domande sequenziale (SD) valgono in più le regole del preset (`preset-studio.md`): parti con un solo nucleo; chiuse su tutti gli aspetti di conoscenza e comprensione puntuale, a cominciare dalle definizioni; aperta sull'esposizione del concetto generale, mai una definizione da riscrivere. Ogni domanda deve:

1. **Ricavarsi dalla pagina**: la risposta è nella pagina di spiegazione o ne segue direttamente. Non chiedere quello che la pagina non dice (una sigla estesa, un dettaglio del manuale non riportato).
2. **Salire di livello, senza farsi risolvere confrontando le parole**: dopo ogni pagina le domande seguono la tassonomia (ricordare, comprendere, applicare, analizzare) e il livello non scende. Nelle esercitazioni con spiegazione (ED, EDT, ER) la prima domanda sotto una pagina può essere di **ricordare** o di rilettura: quando metterla e come scriverla sta in `preset-esercitazioni.md`, «L'ordine delle domande e il livello «ricordare»». Dal secondo gradino in poi meglio applicare il concetto a un caso concreto (una situazione, un elemento di una pagina, un esempio noto agli studenti) o invertire un rapporto. A **ogni livello** restano esclusi la frase copiata dalla pagina da dichiarare vera e l'abbinamento che si risolve perché due parole stanno vicine nel testo. Nell'esercitazione con studio e domande sequenziale (SD) il primo gradino sono le chiuse sulla definizione, con la definizione giusta riformulata e distrattori che cambiano un solo elemento essenziale (`preset-studio.md`).
3. **Avere uno scopo**: si deve poter dire in una riga che cosa verifica. Una sigla o un nome isolato da ricordare non basta; un ordine che si ricava dal buon senso senza aver letto la pagina neppure.
4. **Non essere svelata**: né da un'altra domanda né dai feedback delle domande sulla stessa pagina del quiz (con il comportamento interattivo lo studente li legge prima di arrivarci). Controlla i feedback delle opzioni sbagliate: spesso spiegano proprio la risposta di una domanda vicina.
5. **Avere risposte giuste non ambigue**: niente risposte brevi con tante varianti quasi uguali; la risposta breve solo quando la risposta è una e senza sinonimi, sigle o forme estese. Gli errori prevedibili si scrivono come opzioni sbagliate con il loro feedback, mai come `( ) *`. Se le affermazioni vere sono più d'una (un «trova l'errore» con più errori, «quali di queste istruzioni stampano…»), la domanda è a **più risposte giuste** (`crocette` o `trova_errore` con `[x]` / `[ ]`), un'opzione per affermazione, e non una risposta singola con opzioni che ne mettono insieme diverse.
6. **Non segnare come sbagliato ciò che è ammesso**: la regola «Alternative ammesse» di `references/regole-comuni.md`.
7. **Avere distrattori plausibili e di lunghezza comparabile**: errori di ragionamento veri, presi dai termini della pagina, con lunghezza e forma simili alla risposta giusta (contale). Nelle verifiche (V, VT) devono essere più vicini al vero: regole in `preset-verifiche.md`, «I distrattori delle verifiche»; nelle esercitazioni no.
8. **Non fare doppioni**: due domande dello stesso blocco non verificano lo stesso concetto nello stesso modo (per esempio la stessa definizione in una risposta multipla e in un Cloze). Non è un doppione la seconda domanda di una coppia voluta: nelle esercitazioni le domande di procedimento si fanno due volte su casi diversi (`preset-esercitazioni.md`, «La ripetizione»).

Nelle note interne di ogni domanda scrivi in una riga che cosa verifica e da quale punto della pagina si ricava. Le definizioni o gli esempi che aggiungi alla pagina rispetto al manuale vanno dichiarati nelle note interne della pagina.

## Le tracce

Qui stanno le regole che valgono per ogni quiz. Quelle di un linguaggio (HTML e CSS, JavaScript, SQL, PHP) e quelle delle pagine di spiegazione stanno nei file `references/tracce-….md` della tabella «I file di riferimento»: prima di scrivere scaletta e tracce leggi quelli che riguardano il quiz, e solo quelli.

- **Regole comuni** (`references/regole-comuni.md`, **da leggere sempre**): tracce degli esercizi estese e impersonali, Cloze, feedback delle opzioni, risposta multipla con più risposte giuste, alternative ammesse, nomi delle domande. Sono le stesse di `materiali-moodle`.
- **Grassetti** (pagine e testi delle domande): negli elenchi di **4 o più voci** (requisiti, passi, criteri) in ogni voce va in grassetto la parola chiave che la distingue dalle altre: il dato o l'elemento di cui parla («email», «fascia oraria»), nei passi l'azione («**Salvate**», «**caricate il file**»); una per voce, al massimo due, così l'elenco si scorre come un indice. Nel **testo continuo** di più di 4-5 righe un grassetto lieve sulle azioni da fare e sui concetti nuovi, uno o due per paragrafo («**scrivete tre titoli**», «**dentro `<body>`**»: il grassetto può contenere codice in linea). Niente grassetti negli elenchi brevi, nelle domande corte o dove nessuna parola caratterizza la voce.
- **Convenzioni** (dettaglio in `formato-consegna.md`): ogni a capo dentro un paragrafo resta un a capo anche in Moodle (lo schema relazionale si scrive una relazione per riga, senza righe vuote; la riga vuota apre un paragrafo nuovo); riquadri `:::colore Titolo … :::`; scelte `(x)` / `( )`, `[x]` / `[ ]`, con il feedback nella riga `>` sotto ogni opzione; campi Cloze nella sintassi di Moodle; corrispondenze con una riga `elemento <-> corrispondenza` per coppia e `<-> …` per le risposte in più (a destra solo testo semplice); `__testo__` sottolineato. Le regole Cloze di `references/regole-comuni.md` valgono già qui. Nei Cloze con menù condivisi scrivi le frasi in modo che ogni opzione si legga bene nel testo (per esempio «sono come …», «fa da …»).
- **Correzione e note interne**: nella `correzione` solo quello che deve finire in Moodle (criteri, mezzo punto, soluzione di riferimento; per le domande non aperte un eventuale feedback generale). Il ragionamento sulla domanda (che cosa verifica, perché questo sostegno, che cosa hai verificato nel browser, dubbi) va nelle note interne. Nelle verifiche ogni esercizio CodeRunner finisce le note interne con la griglia dei punti parziali, su una riga che comincia con `Griglia:` (per esempio `Griglia: input 2, calcolo 4, stampa 2.`): non va nella `correzione`, che finisce in Moodle come feedback, e serve a `correzione-verifiche` per chi non supera i test.
- **Immagini**: `![testo alternativo](nome.png)` nel testo di pagine e domande, con tutti i file del quiz in una cartella indicata nelle `note` (convenzione in `formato-consegna.md`). Appena sono pronte caricale anche nella dashboard, così l'utente le vede nell'anteprima (`dashboard.md`, «Immagini dell'anteprima»). Nelle pagine le figure del libro; nelle domande che chiedono di leggere un diagramma E/R, diagrammi nuovi fatti con la skill `diagrammi-er` (nella notazione del libro, con il `.drawio` da ritoccare), con contesti diversi da quelli delle pagine; la descrizione `.er` va nelle note interne della domanda. I file da dare agli studenti (una pagina da modificare, un sito in `.zip`) si allegano allo stesso modo, con un link `[testo](nome.zip)` (`formato-consegna.md`).
- **Verifica dei comportamenti**: quando una traccia descrive che cosa mostra il browser o che cosa produce un codice, verificalo (Chromium con Playwright, Node, SQLite) prima di scriverlo.

La dashboard segnala negli avvisi le tracce che non rispettano le convenzioni (opzioni senza la giusta, tag nei campi, barre rovesciate, aperte senza correzione, campi che pesano diversamente dai punti, in EDT punti non multipli di 5, CodeRunner senza soluzione o test o con spazi che non corrispondono alle risposte, domande SQL senza database o con un database inesistente, SELECT senza ORDER BY, costrutti MySQL, varianti dello stesso tag con punti, pagina o sezione diversi): correggile prima di chiedere l'approvazione. Gli avvisi non controllano la qualità didattica: quella è l'autorevisione.

## Le altre skill

| Per | Skill |
|---|---|
| Parte 2: XML, `.mbz`, pagine, controllo di domande esistenti | `materiali-moodle` |
| Indicazioni didattiche delle verifiche di programmazione (JavaScript, SQL, PHP) | `verifiche-programmazione` |
| Convenzioni delle domande CodeRunner JavaScript, SQL, PHP (la parte 2 le usa per produrle) | `domande-coderunner-js`, `domande-coderunner-sql`, `domande-php-mysqli-mock` |
| Database di prova per SQL e PHP: catalogo, creazione, controllo delle query | `database-didattici` |
| Diagrammi E/R nella notazione del libro (domande e pagine sui diagrammi) | `diagrammi-er` |
| Tracce di progettazione da dare agli studenti (realtà da modellare, query mirate, difficoltà): regole e formato | `tracce-progettazione` |
| Domande di progettazione (E/R, schema relazionale), anche senza diagramma: notazione e regole (niente associazioni ternarie né attributi multipli) | `diagrammi-er` |

## Quando una regola manca

Se per una scelta didattica non c'è né una richiesta, né una preferenza, né una regola predefinita, non inventare una regola: proponi una scelta e chiedi; senza il docente, prendi la più ragionevole e scrivila nelle `note` del quiz. Se il docente dice che vale sempre, salvala tra le sue preferenze come regola in più (`preferenze.md`, voce senza `codice`).
