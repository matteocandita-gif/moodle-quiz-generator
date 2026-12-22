# Il database della dashboard «Bozze dei quiz»

Una sola pagina pubblicata per utente, con il database di tutti i suoi quiz (come trovarla: `progettazione-quiz`, «La dashboard dell'utente»). Strumenti e nomi: `strumenti-dashboard.md`.

- **Leggi** il database quando serve: prima di scrivere, prima della parte 2, quando l'utente dice di aver fatto modifiche (allora segui `revisione.md`).
- **Scrivi** ogni documento esistente con la versione letta (`if_version`): se l'utente ha modificato la riga nel frattempo la scrittura fallisce, rileggi e rifai. Più righe si scrivono in una sola chiamata (fino a 50 documenti, tutti o nessuno), da file quando i campi sono lunghi.

| Se devi | Leggi |
|---|---|
| adeguare ciò che l'utente ha cambiato, rispondere a un commento | `revisione.md` |
| importare un quiz da un backup, riportare le modifiche fatte in Moodle | `importare.md` |
| caricare le immagini, scrivere un documento di `impostazioni`, spiegare la pagina, eliminare un quiz | `dashboard-pagina.md` |

## Creare un quiz nuovo

1. `set` del documento `quiz/<id>` con i campi del quiz, compresi `classe` e `area`, e `fase: "scaletta-revisione"`.
2. `batch` di `set` delle righe della scaletta, con `traccia`, `correzione`, `coderunner` e `docente` vuoti e `stato: "proposta"`.
3. Di' all'utente di sceglierlo dal menù della pagina, oppure da «Da finire o da esportare» in «Tutti i quiz». Non serve ripubblicare la pagina.

**Quiz creato dalla pagina.** Un quiz in fase `richiesta` viene dal modulo «Nuovo quiz»: le scelte sono nel documento, non chiederle di nuovo; dove manca un dato decidi e scrivilo nelle `note`. Se `materiale` è true, prima di scrivere la scaletta aspetta i file. Ci si ferma alla scaletta, con la fase `scaletta-revisione`. All'inizio di un lavoro sui quiz, se trovi quiz in fase `richiesta` senza righe da più di un'ora, dillo all'utente.

## Fasi e stati

- **Fasi del quiz**: scaletta in revisione → scaletta approvata → dettaglio in revisione → dettaglio approvato. Il pulsante di approvazione del dettaglio resta bloccato finché manca una traccia o una riga è «da rivedere»; approvando il dettaglio (pulsante o menù della fase) tutte le righe diventano «approvata». Aggiungere, eliminare o spostare una riga riporta il quiz a «scaletta in revisione».
- **Stati delle righe**: «proposta» = testo tuo non ancora guardato; «da rivedere» = modificato da te o da confermare, con la `nota` che spiega perché; «approvata» = OK dell'utente. L'utente approva nella pagina (riquadro arancione «Approva questa domanda») oppure in chat: in quel caso aggiorni tu lo stato.

## I campi del quiz

Collezione `quiz`, un documento per quiz, id breve in minuscolo con trattini (es. `js-cicli-while`).

| Campo | Contenuto |
|---|---|
| `titolo` | nome breve del quiz (compare nel menù) |
| `tipoQuiz` | sigla del preset: `LIB` (libero, senza preset: regole solo dalla richiesta, impostazioni dell'.mbz in `presetMbz`), `ED`, `EDT`, `SD`, `V`, `VT`, `RT`, `EP`, `ER`; `IMP` per un quiz importato da un backup (nessun preset: la pagina non applica le regole su punti, tempi, parti e tipologie, e non lo propone nel modulo «Nuovo quiz»); `mio-…` per un tipo creato dal docente (`preset-personali.md`) |
| `lezione` | numero di lezione (solo cifre: nomi `L<lezione> - …`, categoria «Lezione N - argomento»); altrimenti un codice usato così com'è (`V5R - …`, categoria «V5R - argomento»): il codice di una verifica, o quello automatico che la pagina assegna quando il campo resta vuoto nel modulo, tre caratteri che cominciano con la classe (`4K7`) |
| `area` | **Argomento** nella pagina: una o due parole che raggruppano i quiz della classe in «Tutti i quiz» (`HTML`, `JavaScript`, `Progettazione database`). Usa un valore già presente nella stessa classe, se c'è. **Va sempre compilato**, anche quando crei o importi tu un quiz |
| `classe` | `prima`, `seconda`, `terza`, `quarta`, `quinta`; **va sempre compilata**, come `area` |
| `argomento` | **Categoria Moodle** nella pagina: la categoria è «Lezione N - argomento» (con un codice: «V5R - argomento»). Non si usa per raggruppare: cambiarlo cambia il nome della categoria in Moodle |
| `creato` | data e ora ISO, **obbligatorio** anche quando crei tu un quiz in chat (adesso): la pagina ordina i quiz per `creato`, e uno senza data finisce in fondo |
| `tempo` | minuti disponibili |
| `fase` | `richiesta` (quiz creato dal modulo «Nuovo quiz», scaletta non ancora scritta), `scaletta-revisione`, `scaletta-approvata`, `dettaglio-revisione`, `dettaglio-approvato` |
| altri campi del modulo | `linguaggio` (`teoria`, `html-css`, `javascript`, `sql`, `php`, `misto` o vuoto), `varianti` (1-3, solo nelle verifiche: V, VT e i tipi del docente con impostazioni da verifica), `avanzata` (argomenti della parte avanzata, solo V), `richiesta` (la richiesta dell'utente a parole), `materiale` (true: l'utente allega dei file in chat), `avviato` (data ISO) |
| `note` | note generali sul quiz (si vedono nella scaletta) |
| `database` | solo con domande SQL o PHP: elenco di `{nome, sql}`, lo script di CREATE TABLE e INSERT di ogni database (riquadro «Database del quiz» nella scaletta; vedi `tracce-sql.md`) |
| `deposito` | facoltativo: l'`id` di un deposito di `impostazioni/depositi`; le domande vanno nella banca di quel deposito invece che in quella del quiz (pagina: «Dove vanno le domande»). La categoria deve esistere già nel deposito e il backup va ripristinato nel corso del deposito: la pagina lo ricorda negli avvisi |
| `chat` | le conversazioni con Claude che hanno lavorato sul quiz: lista di `{url, quando, cosa}`. La scrivi tu (sotto, «Registrare la chat»); la pagina la mostra nella scheda del quiz come «Chat di questo quiz», dalla più recente |
| `approvato` | data ISO dell'ultima approvazione del dettaglio, la scrive la pagina. Se porti tu un quiz a `dettaglio-approvato`, scrivila anche tu: un'esportazione precedente non vale più |
| `esportazione` | l'ultimo backup generato: `{stato, richiesta, inizio, fine, esito, file}`, con `stato` `richiesta`, `in-corso`, `fatta` o `errore` ed `esito` in una riga (domande, punti, errori e avvisi, o il motivo dell'errore). La scrive chi genera il backup, anche in chat |
| `navigazione`, `feedback`, `seb`, `domandaNote`, `password` | facoltativi, il pannello «Impostazioni avanzate»: vuoti o assenti seguono il tipo di quiz (`preset.md`). `navigazione`: `sequenziale` o `libero`. `feedback`: `immediato` (come un'esercitazione) o `differito` (come SD), con le opzioni di revisione. `seb`: `no`, `manuale` o `file` (il file di `impostazioni/seb`; se manca e la scelta è esplicita lo script si ferma, altrimenti usa `manuale` con un avviso). `domandaNote`: `si` o `no`, la «Domanda per note e correzioni» in apertura (`verifiche.md` di `materiali-moodle`, «Domanda delle note»). `password`: quella di accesso al quiz |
| `griglia` | facoltativo, solo nelle verifiche: la griglia di valutazione personalizzata, `{nome, livelli, righe: [{area, tipo, descrittori: [un testo per livello], pos: ["T1", "E2"…]}]}`; `livelli: null` sono i cinque predefiniti, altrimenti da 2 a 8 (`[{nome, fino}]`, con `fino` in percentuale dei punti). È anche dove si copia la griglia del docente (`preferenze.md`, «La griglia del docente»). Senza, la calcola `scripts/griglia.js`: una riga per competenza (conoscenze teoriche, lettura e comprensione del codice, individuazione e correzione degli errori, scrittura di codice), con gli esercizi assegnati per tipologia (le tipologie generiche per la lettera della posizione), le varianti contate una volta, i punti come somma degli esercizi e la colonna PDP dalle posizioni «tolta nella PDP» |
| facoltativi | `titoliSezioni` (oggetto sezione → titolo nel quiz), `nomeQuiz`, `voto` (10), `sufficienza` (6), `presetMbz` (`verifica` o `esercitazione`: le impostazioni dell'.mbz di un quiz `LIB` o `IMP`; per un tipo del docente anche `studio`, ed è obbligatorio), `tipoNome` (il nome del tipo del docente) |
| li scrive la pagina | `archiviato`, `esportato` (`true` o `false`: la scelta di «Segna come già esportato» o «Segna come da esportare»; assente o `null`: decide `esportazione`, `stato: "fatta"` con `fine` successiva ad `approvato`), `ordine` (il posto scelto con «Riordina»). Non cambiarli di tua iniziativa |

## I campi delle righe

Collezione `quiz/<id>/domande`, id `r01`, `r02`, … in ordine di creazione (le righe aggiunte dall'utente hanno id casuali).

| Campo | Contenuto |
|---|---|
| `ordine` | numero per l'ordinamento (passi di 10; una riga inserita prende un valore intermedio) |
| `sezione` | nome della sezione (es. «Blocco A - Struttura e testo»); le righe della stessa sezione sono consecutive |
| `pos` | posizione: `00` per l'apertura, poi lettera del blocco e numero (`A0` pagina del blocco, `A1`, `A2`…), `D1`… per i finali |
| `pag` | pagina del quiz (le domande sulla stessa pagina hanno lo stesso numero) |
| `titolo` | titolo breve, entra nel nome Moodle |
| `sintesi` | che cosa chiede, in una o due frasi (scaletta) |
| `tipologia` | id del catalogo |
| `parte` | numero della parte del preset (sotto, «Il numero della parte») |
| `punti`, `minuti` | numeri |
| `strumento` | `suggerito`, `non-nominato`, `na` (non applicabile) o vuoto |
| `sostegno` | solo debugging: `quanti-dove`, `solo-quanti`, `nulla` |
| `stato` | `proposta`, `da-rivedere`, `approvata` |
| `traccia` | quello che vede lo studente, con le convenzioni di `formato-consegna.md` |
| `correzione` | va in Moodle: indicazioni per chi corregge (aperte) o feedback generale |
| `coderunner` | solo domande CodeRunner («Soluzione e test»): sezioni `=== nome`, diverse per linguaggio; formato nei file `tracce-….md` |
| `tag` | solo verifiche ripetibili: tag della posizione; le righe con lo stesso tag sono varianti (vedi `formato-consegna.md`). Nella scaletta il campo compare nelle verifiche (V, VT) o se una riga ha già un tag |
| `docente` | note interne, non escono dalla dashboard |
| `risposteCambiate` | lo scrive la pagina quando l'utente cambia una risposta dalla finestrella: lista di `{campo o opzione, prima, dopo, giusta, quando}`, con `campo` e `opzione` numerati da 1 nell'ordine della traccia. Lo svuoti tu (`[]`) dopo aver adeguato la riga: `revisione.md`, «Risposte cambiate dall'utente» |
| `nota` | perché la riga è «da rivedere»; si svuota quando viene approvata |
| `pdp` | facoltativo, solo nelle verifiche: `true` se la posizione è tolta nella copia PDP (pagina: «tolta nella PDP», sotto i punti); nelle varianti vale per tutta la posizione. La pagina mostra la riduzione in minuti e avvisa oltre il 30% |
| `stampOrigine` | facoltativo: lo stamp della domanda in un deposito, messo dall'importazione di un backup; generando nel deposito la domanda viene riusata invece di duplicarla. Copiando la riga in un altro quiz, copialo con lei |

**Varianti**: una riga per variante, con lo stesso `tag`. Mantieni uguali i campi comuni (pagina, sezione, titolo, tipologia, parte, punti, minuti, strumento, sostegno) e la lettera finale nella `pos`; la pagina le mostra come una posizione sola.

### Il numero della parte

| Tipo | Parti |
|---|---|
| ED, ER | 0 apertura, 1 pagina del blocco, 3 esempio svolto, 4 completamento e **domande di comprensione** (tutte, anche quelle che fanno riconoscere un errore di ragionamento), 5 debugging, 6 guidato, 7 finali |
| EDT | 0 apertura, 1 pagina di spiegazione, 2 domande di comprensione |
| SD | 1 pagina di teoria, 2 domande chiuse, 3 domande aperte |
| V | 0 istruzioni, 1 base, 2 avanzata |
| VT, RT | 0 istruzioni, 1-5 livello di Bloom (VT senza i livelli: 1 per tutte le domande) |
| EP | 1 istruzioni o richiamo breve, 4 completamento, 5 debugging, 6 guidato, 7 finali |
| LIB, IMP | 0 pagina, 1 domanda |
| `mio-…` | i numeri `n` delle parti del tipo (`preset-personali.md`) |

## Registrare la chat

L'utente vuole ritrovare dalla dashboard la conversazione in cui un quiz è stato creato, rivisto o esportato. Ogni volta che in una conversazione scrivi in un quiz (scaletta, tracce, una revisione, l'esito di un'esportazione), aggiungi la conversazione al campo `chat` del quiz, nella stessa scrittura o subito dopo: `{"url": "<indirizzo della conversazione>", "quando": "<data e ora ISO>", "cosa": "<che cosa hai fatto, in poche parole>"}`, per esempio «scaletta e tracce», «rivisto con la ripetizione, generato il backup». Una voce per conversazione: se l'indirizzo c'è già, aggiorna `quando` e `cosa` di quella voce invece di aggiungerne un'altra; le voci delle altre conversazioni non si toccano. L'indirizzo è quello della conversazione in cui stai lavorando, come lo vedi nel tuo contesto: di solito la riga `Claude-Session: https://claude.ai/code/session_…` delle istruzioni per firmare i commit. Solo indirizzi `https://claude.ai/…`. Salvalo così com'è, senza trasformarlo in `claude.ai/cowork/…`: da dentro una pagina l'app non apre quell'indirizzo. **Se non hai l'indirizzo, non registrare niente e non inventarlo**: un link sbagliato è peggio di un link che manca.
