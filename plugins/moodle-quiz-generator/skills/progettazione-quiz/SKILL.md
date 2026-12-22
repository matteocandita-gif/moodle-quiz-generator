---
name: "progettazione-quiz"
description: "Punto di partenza di ogni quiz Moodle dell'utente, comprese le verifiche di programmazione JavaScript, SQL, PHP, HTML e CSS: tipo di quiz e preset, scaletta e tracce nella dashboard «Bozze dei quiz» (parte 1), poi passaggio a materiali-moodle per XML e .mbz (parte 2). Usala ogni volta che l'utente chiede un quiz intero: verifica, esercitazione con spiegazione, anche solo teoria, con studio e domande sequenziale (teoria a parti, poi domande chiuse e aperte), ripasso teorico, esercitazione pratica, complessiva di ripasso."
---

# Progettazione dei quiz

**Lingua.** Rispondi all'utente sempre in italiano, anche quando il messaggio che avvia la skill o il comando è in inglese: quando si sceglie un comando o una skill dal menù senza scrivere nulla, l'app aggiunge da sola una frase in inglese.

Questa skill è la **parte 1** del processo con cui l'utente crea i quiz del suo Moodle: la parte didattica. Si sceglie il tipo di quiz, si scrive la scaletta, poi le tracce di dettaglio, e l'utente rivede tutto nella dashboard «Bozze dei quiz». La **parte 2**, tecnica, la fa `materiali-moodle`: dal database della dashboard produce il Moodle XML e il backup `.mbz` da ripristinare.

<!-- percorso-dei-quiz: inizio (blocco comune: si modifica in sviluppo/strumenti/percorso-dei-quiz.md, poi allinea_copie.py) -->
## Il percorso dei quiz

Ogni quiz Moodle (verifica, esercitazione, ripasso, anche di programmazione) segue un solo percorso, con la dashboard «Bozze dei quiz»:

1. **`progettazione-quiz`**, parte 1, didattica: tipo di quiz, scaletta e tracce nella dashboard, riviste e approvate dall'utente. Per una verifica di programmazione carica `verifiche-programmazione`; il database di un quiz SQL o PHP viene da `database-didattici`.
2. **`materiali-moodle`**, parte 2, tecnica: dal database della dashboard produce XML e `.mbz`; per le domande di programmazione usa `domande-coderunner-js`, `domande-coderunner-sql` e `domande-php-mysqli-mock`.

Nessun'altra skill è un punto di partenza per un quiz. Da sole servono solo per ciò che non diventa un quiz: una domanda singola, una correzione o un controllo (`materiali-moodle` o la skill CodeRunner del linguaggio), domande per la banca o pagine di teoria (`materiali-moodle`), un database per una lezione in phpMyAdmin (`database-didattici`), la conversione delle vecchie domande SQL (`domande-coderunner-sql`).
<!-- percorso-dei-quiz: fine -->

## Regole predefinite e preferenze del docente

Il plugin è usato da più docenti. Le regole di questa skill e di `verifiche-programmazione` sono **predefinite**: valgono finché il docente non salva la sua preferenza, e non vanno attribuite al docente con cui parli. **All'inizio di ogni quiz** leggi dalla sua dashboard, in una volta sola, i documenti di `impostazioni`:

- `preferenze`: le regole che ha cambiato (`references/preferenze.md`). Ordine: la richiesta per quel quiz, poi la preferenza del docente, poi la regola predefinita; sopra a tutto le poche regole fisse;
- `preset` e `profilo`: i suoi tipi di quiz (sigle `mio-…`) e la sua materia, che può essere senza programmazione (`codice: false`): se servono segui `references/preset-personali.md`;
- `tipologie`: le sue tipologie di domanda (`mia-…`), varianti con nome di una tipologia del plugin: se ce ne sono segui `references/tipologie-personali.md`.

Se un documento non c'è, valgono le regole e i tipi del plugin.

## I file di riferimento

Stanno in `references/`. Leggi solo quelli che servono, **quando servono**: per la scaletta non servono i formati delle tracce.

| Quando | File |
|---|---|
| **Sempre, all'inizio** | `preferenze.md` (preferenze, prima volta, regole fisse), `preset.md` (tipi di quiz, impostazioni dell'`.mbz`, preset LIB), `dashboard.md` (campi, fasi, stati, creare un quiz), `strumenti-dashboard.md` (come si chiamano gli strumenti in questa app, dati su file) |
| **Per la scaletta** | il preset del tipo: `preset-esercitazioni.md` (ED, EDT, EP, ER), `preset-verifiche.md` (V, VT, RT) o `preset-studio.md` (SD); `catalogo.md` (le tipologie di domanda) |
| | `tracce-pagine.md` se il quiz ha pagine di spiegazione, di esempio svolto o di preparazione (esercitazioni, quiz liberi) |
| | `tracce-html.md` se è di HTML e CSS: basta la prima parte, «Per la scaletta» |
| | `tracce-dom.md` se il JavaScript lavora sulla pagina (DOM, eventi, campi): basta la prima parte, «Per la scaletta» |
| | `tracce-php.md` se ha un «Sito PHP con l'editor» o una «Consegna PHP (.zip)» |
| | `tracce-ia.md` se insegna a usare un assistente IA |
| **Per il dettaglio** | `regole-comuni.md` (le regole di ogni domanda, le stesse di `materiali-moodle`) e `formato-consegna.md` (le convenzioni che la parte 2 trasforma in Moodle) |
| | le tracce del linguaggio, formato di «Soluzione e test» compreso: `tracce-html.md`, `tracce-javascript.md`, `tracce-dom.md`, `tracce-sql.md`, `tracce-php.md`; `tracce-consegna.md` se gli studenti consegnano file o ci sono controlli automatici di HTML e CSS |
| **Quando capita** | `revisione.md`: l'utente ha modificato, commentato o aggiunto qualcosa nella dashboard |
| | `importare.md`: c'è un backup da portare nella dashboard, o domande corrette direttamente in Moodle |
| | `preferenze-regole.md`: il docente vuole salvare, vedere o togliere una preferenza |
| | `preset-personali.md`, `tipologie-personali.md`: il `tipoQuiz` comincia con `mio-`, una `tipologia` con `mia-`, la materia è senza programmazione, o il docente vuole crearne o cambiarne |
| | `dashboard-pagina.md`: immagini dell'anteprima, documenti di `impostazioni`, come funziona la pagina, eliminare un quiz |
| | `installazione.md`: l'utente non ha ancora la dashboard, o chiede di installarla o aggiornarla |

**La dashboard dell'utente.** Ogni utente ha la sua pagina «Bozze dei quiz», un artifact privato che scrivete solo lui e tu, con il database di tutti i suoi quiz. Cercala per titolo; se ne trovi più d'una, chiedi quale. Se non c'è, proponi di installarla (`installazione.md`, pochi minuti) e, se l'utente ne ha già una che non trovi, chiedigli il link. Se la `VERSIONE_PAGINA` della pagina pubblicata è più vecchia di quella in `assets/dashboard.html`, proponi l'aggiornamento (`installazione.md`, «Aggiornare»).

## Il processo

1. **Tipo di quiz e partenza.** Se il quiz è stato creato dalla pagina le scelte sono già nel suo documento; altrimenti chiarisci, chiedendo **tutto insieme** quello che manca:
   - il **tipo** (`preset.md`), la **classe**, l'argomento (`area`, il gruppo breve come «HTML», e `argomento`, la categoria Moodle), il **tempo**, e da che cosa si parte: il manuale o gli argomenti che manda l'utente, quiz già pronti per una complessiva di ripasso;
   - il **numero di lezione** o il codice (facoltativo): le verifiche hanno un codice, per esempio `V5R`; se manca, assegnane uno come fa la pagina, `4K7` (cifra della classe, una lettera, una lettera o cifra);
   - per una **verifica di programmazione** (carica anche `verifiche-programmazione`) gli argomenti della parte avanzata, per il 9 e il 10: li decide l'utente verifica per verifica;
   - le regole di `preferenze.md`, «La prima volta», che non gli sono ancora state chieste.

   Se la richiesta mescola teoria senza codice e pratica (per esempio «che cos'è il Web» e poi HTML), proponi due quiz, uno EDT per la teoria e uno ED per la pratica, e chiedi prima di scrivere la scaletta. Il materiale di riferimento che manda l'utente (per esempio l'XML delle esercitazioni svolte) serve solo a capire gli argomenti già fatti e il livello: non riprenderne le domande, i contesti né i database. Se vuole le domande direttamente in un deposito, metti nel quiz `deposito` (regole in `depositi.md` di `materiali-moodle`).
2. **Scaletta.** Crea il quiz nel database con una riga per pagina o domanda: sezione, posizione, pagina, titolo, sintesi, tipologia, parte, punti, minuti, strumento, sostegno. Rispetta le preferenze del docente, il preset e le regole sotto. In una verifica proponi già qui le posizioni da togliere nella copia PDP (campo `pdp`; `verifiche-programmazione`, «Studenti con PDP»). Scrivi nelle `note` del quiz le preferenze applicate, le scelte e i dubbi. Poi di' all'utente di aprire la dashboard: rivede nella vista Scaletta, corregge, approva.
3. **Dettaglio.** Quando la scaletta è approvata (l'utente te lo dice; controlla la `fase`), scrivi `traccia`, `correzione` e note interne (`docente`) di ogni riga, e per le domande CodeRunner anche «Soluzione e test» (`coderunner`). Le righe restano «proposta»; quelle con un dubbio o una scelta da confermare vanno «da rivedere» con la `nota`.
4. **Autorevisione.** Prima di dire all'utente che il dettaglio è pronto, rileggi tutte le domande accanto alle pagine di spiegazione con i criteri della sezione «Domande di comprensione» (o, per gli esercizi, con le regole sulle tracce) e correggi quello che non passa. La revisione si fa qui, non dopo le sue critiche. Una domanda che riscrivi su sua richiesta passa lo stesso controllo: non sostituire una domanda debole con una poco chiara.
5. **Revisione dell'utente.** L'utente rivede nella vista Dettaglio, corregge o commenta, approva; la pagina non ti avvisa, lo dice lui in chat: allora segui `revisione.md`. Se approva in chat, aggiorna tu fase e stati.
6. **Passaggio alla parte 2.** A dettaglio approvato (o quando l'utente lo chiede), passa a `materiali-moodle`. In una verifica ripetibile si scrive, si genera e si prova prima la sola variante a; le varianti b e c restano nella scaletta con la sola sintesi, o si aggiungono dopo, quando l'utente le chiede (di solito per la verifica di recupero): il loro XML va nel deposito e, con lo stesso tag, entrano nelle stesse domande casuali. Se in parte 2 una traccia non è realizzabile così com'è, **non arrangiarti** con una versione diversa: torna qui, riscrivi la traccia, metti la riga «da rivedere» con la `nota` che spiega perché, riporta il quiz a «dettaglio in revisione» e chiedi conferma.

**Registra la chat**: quando scrivi in un quiz, aggiungi questa conversazione al campo `chat` del quiz (`dashboard.md`, «Registrare la chat»), così l'utente la ritrova dalla dashboard.

## La scaletta

- **Punti e minuti**: secondo il preset (di norma 100 punti). Nei Cloze di completamento ogni campo vale 1 punto: i punti della riga decidono il numero dei campi.
- **Saper scrivere o saper leggere**: con l'IA che scrive codice molte parti si valutano sulla lettura (tracciare, prevedere l'output, trovare l'errore), ma l'Esame di Stato scritto chiede ancora di scrivere a mano SQL, la pagina HTML con il form, il PHP che legge dal database. Per ogni argomento chiediti se è da saper scrivere o da saper leggere; se non è chiaro, chiedilo. Ciò che gli studenti non devono imparare a scrivere (per esempio il box model in CSS) si può usare lo stesso negli esercizi, con indicazioni dettagliate che nominano le proprietà.
- **Pagine di spiegazione**: un argomento, al massimo due, per pagina; se ne servono di più, più pagine, ognuna seguita subito dalle sue domande (anche dentro lo stesso blocco).
- **Pagine del quiz**: una domanda **complessa** (programmazione, debug, esercizio libero, consegna di file) non sta mai con un'altra domanda complessa. Può stare con ciò che le serve: la pagina o i passi di preparazione che la introducono, una domanda breve sullo stesso contesto, la domanda di teoria sull'esercizio appena svolto. Le domande che hanno bisogno del contesto di un'altra (un codice, una tabella, la pagina a cui rispondono) stanno sulla stessa pagina; le domande brevi nello stesso contesto possono condividerla.
- **Sezioni**: una per parte del quiz che lo studente deve vedere (introduzione, blocchi, esercizi finali). Nelle verifiche niente sezioni che rivelino la parte avanzata.
- **Strumento**: nelle esercitazioni, per ogni esercizio, «suggerito» o «non nominato» (proposta del preset, decide l'utente); nelle verifiche mai nominato, salvo ciò che è oggetto della valutazione.
- **Sostegno** del debugging: cala lungo la sequenza (quanti e dove, poi solo quanti, poi nulla).
- **Database** (quiz con domande SQL o PHP con database): nella scaletta di' su quale database lavorano gli esercizi e in quale taglia. Si sceglie dal catalogo della skill `database-didattici` o, se nessuno va bene, si crea con quella skill (l'utente dà i requisiti, la skill propone lo schema); non si scrive a mano.
- **Verifiche ripetibili**: se l'utente vuole varianti, ogni posizione ha una riga per variante con lo stesso `tag` (uno per posizione, unico nel sito, es. `rjs4-T1-assegnamento`) e la lettera nella posizione (`T1a`, `T1b`); stessi punti, pagina, sezione, tipologia e minuti; cambiano contesto e codice. Nei quiz SQL e PHP ogni lettera ha il suo database, con la stessa forma degli altri (database paralleli di `database-didattici`).
- **Posizioni e nomi**: `00` l'apertura, `A0` la pagina del blocco A, `A1`… le domande; il nome Moodle lo calcola la dashboard.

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

Qui le regole che valgono per ogni quiz; quelle comuni a ogni domanda (tracce degli esercizi, Cloze, feedback, risposta multipla, alternative ammesse) stanno in `references/regole-comuni.md`, quelle di un linguaggio e delle pagine nei file `references/tracce-….md`.

- **Grassetti** (pagine e testi delle domande): negli elenchi di **4 o più voci** (requisiti, passi, criteri) in ogni voce va in grassetto la parola chiave che la distingue dalle altre: il dato o l'elemento di cui parla («email», «fascia oraria»), nei passi l'azione («**Salvate**», «**caricate il file**»); una per voce, al massimo due, così l'elenco si scorre come un indice. Nel **testo continuo** di più di 4-5 righe un grassetto lieve sulle azioni da fare e sui concetti nuovi, uno o due per paragrafo («**scrivete tre titoli**», «**dentro `<body>`**»: il grassetto può contenere codice in linea). Niente grassetti negli elenchi brevi, nelle domande corte o dove nessuna parola caratterizza la voce.
- **Menù condivisi nei Cloze**: scrivi le frasi in modo che ogni opzione si legga bene nel testo (per esempio «sono come …», «fa da …»).
- **Correzione e note interne**: nella `correzione` solo quello che deve finire in Moodle (criteri, mezzo punto, soluzione di riferimento; per le domande non aperte un eventuale feedback generale). Il ragionamento sulla domanda (che cosa verifica, perché questo sostegno, che cosa hai verificato nel browser, dubbi) va nelle note interne. Nelle verifiche ogni esercizio CodeRunner finisce le note interne con la griglia dei punti parziali, su una riga che comincia con `Griglia:` (per esempio `Griglia: input 2, calcolo 4, stampa 2.`): non va nella `correzione`, che finisce in Moodle come feedback, e serve a `correzione-verifiche` per chi non supera i test.
- **Immagini**: `![testo alternativo](nome.png)` nel testo di pagine e domande, con tutti i file del quiz in una cartella indicata nelle `note` (`formato-consegna.md`). Appena sono pronte caricale anche nella dashboard, così l'utente le vede nell'anteprima (`dashboard-pagina.md`, «Immagini dell'anteprima»). Nelle pagine le figure del libro; nelle domande che chiedono di leggere un diagramma E/R, diagrammi nuovi fatti con la skill `diagrammi-er` (nella notazione del libro, con il `.drawio` da ritoccare), con contesti diversi da quelli delle pagine; la descrizione `.er` va nelle note interne della domanda.
- **Verifica dei comportamenti**: quando una traccia descrive che cosa mostra il browser o che cosa produce un codice, verificalo (Chromium con Playwright, Node, SQLite) prima di scriverlo.

La dashboard segnala negli avvisi le tracce che non rispettano le convenzioni: correggile prima di chiedere l'approvazione. Gli avvisi non controllano la qualità didattica: quella è l'autorevisione.

## Le altre skill

| Per | Skill |
|---|---|
| Parte 2: XML, `.mbz`, pagine, controllo di domande esistenti | `materiali-moodle` |
| Indicazioni didattiche delle verifiche di programmazione (JavaScript, SQL, PHP, HTML e CSS) | `verifiche-programmazione` |
| Convenzioni delle domande CodeRunner JavaScript, SQL, PHP (la parte 2 le usa per produrle) | `domande-coderunner-js`, `domande-coderunner-sql`, `domande-php-mysqli-mock` |
| Database di prova per SQL e PHP: catalogo, creazione, controllo delle query | `database-didattici` |
| Diagrammi E/R nella notazione del libro (domande e pagine sui diagrammi) | `diagrammi-er` |
| Tracce di progettazione da dare agli studenti (realtà da modellare, query mirate, difficoltà): regole e formato | `tracce-progettazione` |
| Domande di progettazione (E/R, schema relazionale), anche senza diagramma: notazione e regole (niente associazioni ternarie né attributi multipli) | `diagrammi-er` |

## Quando una regola manca

Se per una scelta didattica non c'è né una richiesta, né una preferenza, né una regola predefinita, non inventare una regola: proponi una scelta e chiedi; senza il docente, prendi la più ragionevole e scrivila nelle `note` del quiz. Se il docente dice che vale sempre, salvala tra le sue preferenze come regola in più (`preferenze-regole.md`, voce senza `codice`).
