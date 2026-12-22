# Preset delle esercitazioni: ED, EDT, EP, ER

Da leggere quando il tipo di quiz è ED o EDT o EP o ER, dopo `preset.md` (che ha la tabella dei tipi, le impostazioni dell'`.mbz` e le voci comuni a tutti i preset).

**Il voto arriva alla consegna** (ED, EDT, EP, ER): completare l'esercitazione dà subito il voto, senza aspettare la correzione del docente. Per questo:

- ogni consegna di file è una «Consegna con controllo automatico» (`consegna_auto`, regole in `tracce-consegna.md`), mai una «Consegna di un file», che resta per le verifiche;
- le domande da correggere a mano scritte a parole (`esercizio_libero`, `teoria_aperta`, `debug_motivazione`) hanno **0 punti**: lo studente risponde, il docente le legge quando vuole, e il voto non resta in sospeso. La dashboard avvisa se hanno punti. Gli esercizi HTML e CSS a correzione automatica («Esercizio con controllo», «Consegna con controllo automatico», «Sito con l'editor») danno i punti dei controlli.

Il voto attesta che il lavoro è stato consegnato (e, nelle consegne di file, che il file c'è ed è in ordine), non che sia corretto.

## La ripetizione (ED, EDT, ER)

Ripetere subito la stessa operazione aiuta a fissarla: la prima volta lo studente capisce il tipo di esercizio, la seconda lo riapplica. Vale per tutte le esercitazioni, già nella scaletta.

- **Domande di comprensione doppie**: una domanda che chiede di **eseguire un procedimento su un caso concreto** (classificare, leggere il codice, riconoscere un errore, prevedere un risultato, «dal risultato al codice») si fa due volte, **sulla stessa pagina del quiz**, ogni volta che serve una conferma di comprensione. La seconda ha la stessa struttura, materiale nuovo e **risposta diversa**: cambia la superficie (elementi, valori, posizione e forma della risposta giusta, errori in punti diversi) e varia ciò che nella prima poteva passare senza capire. Vale meno punti e richiede meno minuti.
- **Non si raddoppia** una domanda su un **principio**, che ha la stessa risposta in ogni contesto (per esempio «perché separare HTML e CSS»): la seconda sarebbe la stessa domanda con la stessa risposta.
- **Feedback delle due domande**: quello della prima spiega il procedimento; quello della seconda dice solo dove si è sbagliato («No: controllate il selettore»), e la spiegazione completa sta nella `correzione`. Nessuno dei due svela l'altra domanda, che sta sulla stessa pagina.
- **Esercizi pratici brevi**, svolti dentro Moodle (CodeRunner, sito con l'editor, esercizio con controllo): due volte, la prima con lo strumento **suggerito**, la seconda con il solo obiettivo (strumento **non nominato**), su un caso diverso.
- **Esercizi lunghi con una consegna di file**: una volta sola.
- **Esercizio finale**: ha un doppio **per casa**, in un **quiz separato** di tipo EP (non in fondo all'esercitazione), con il titolo che dice che è per casa («Per casa - 1. CSS: …», vedi «Il nome del quiz in Moodle»): stessa struttura e stessi criteri dell'esercizio finale, contesto e valori nuovi. La soluzione di riferimento sta nella `correzione`, così lo studente la vede nella revisione dopo la consegna. Le istruzioni del quiz dicono che è il lavoro per casa e che cosa serve.

## L'ordine delle domande e il livello «ricordare» (ED, EDT, ER)

Vale già nella scaletta.

1. **Il livello non scende.** Dopo ogni pagina di spiegazione le domande seguono la tassonomia: ricordare, comprendere, applicare, analizzare. Una domanda non viene mai dopo una di livello più alto sulla stessa pagina. Non servono tutti i livelli in ogni blocco: si può partire da comprendere o da applicare e saltare dei gradini. Nella scaletta, nelle note interne di ogni domanda, scrivi il livello.
2. **Ricordare: di norma una per pagina, come prima domanda.** Sta sotto la pagina di spiegazione, sulla stessa pagina del quiz, e serve a far leggere davvero il testo, anche se lo studente l'ha appena visto: rimettere in ordine, completare le frasi chiave, vero/falso sulle affermazioni della pagina. Le domande diventano due quando la pagina ha due concetti fondanti e conviene riguardarli entrambi. Le domande successive salgono di livello.
3. **Quando la proponi.** Mettila nella scaletta quando la pagina è **lunga** o fitta di termini nuovi, o contiene una **sequenza** (fasi, passi) o delle **definizioni** che le domande successive danno per acquisite. Non la proporre quando la pagina è **breve** e ha un solo concetto, quando la prima domanda di comprensione costringe già a rileggere lo stesso punto, o quando il contenuto è **già noto** (un ripasso). Non è obbligatoria: ogni domanda di ricordare ha nella `nota` della scaletta il motivo per cui c'è, e l'utente la toglie o ne aggiunge una dove non c'è.
4. **In ED** questo ruolo lo svolge spesso già il completamento che segue la pagina di spiegazione: se la prima domanda è un completamento degli elementi chiave della pagina, vale come domanda di ricordare e non se ne aggiunge un'altra.
5. **Anche il ricordare chiede di leggere.** Affermazioni riformulate; nelle false cambia un solo elemento essenziale; opzioni e distrattori presi dai termini della pagina, così non si risponde confrontando le parole. Il metti in ordine solo per gli ordini che non si ricavano dal buon senso. I feedback delle risposte sbagliate possono rimandare al punto della pagina da rileggere («No: rileggete la sezione sulla progettazione logica»); la spiegazione completa sta nella `correzione`.
6. **Resta escluso a ogni livello**: la frase copiata dalla pagina da dichiarare vera e l'abbinamento che si risolve perché due parole stanno vicine nel testo.
7. **Punti**: ogni domanda di ricordare vale di norma 5 punti, divisi tra i suoi campi (anche in EDT, dove gli altri Cloze hanno un campo ogni 5 punti), anche se il totale del quiz supera 100: Moodle riporta il voto in decimi. Le altre domande seguono i punti del preset.

## Il nome del quiz in Moodle (ED, EDT, EP, ER)

Il nome con cui il quiz compare nel corso (`nomeQuiz`, e il `titolo` nel menù della dashboard) dice dove si svolge e a quale lezione appartiene:

- in classe: `N. <argomento>: <titolo>`, per esempio «3. HTML: file, percorsi e link»;
- per casa: `Per casa - N. <argomento>: <titolo>`, per esempio «Per casa - 3. HTML: i link del sito della gelateria».

`N` è il numero progressivo della lezione dentro l'argomento (HTML, CSS…), **uguale** per l'esercitazione in classe e per il suo quiz per casa. Vale anche per le esercitazioni di sola teoria (EDT). Le verifiche non seguono questo schema.

Se il docente ha un suo schema tra le preferenze (codici E07 e E08), usa quello. Uno schema può contenere emoji: stanno solo nel nome del quiz, mai nei testi di pagine e domande. Il nome del file `.mbz` è lo stesso senza emoji, con ` - ` al posto dei due punti («3. HTML - file, percorsi e link.mbz»).

## ED · Esercitazione con spiegazione di dettaglio

- **Scopo**: spiegare un argomento nuovo e farlo esercitare in una lezione base di due ore. Completarla dà un voto che gli studenti non vedono e che non viene verbalizzato: punteggi con un criterio semplice, senza formalizzare troppo.
- **Progressione**: «Come lavoriamo oggi» in apertura, poi uno o più blocchi; in ogni blocco le parti in quest'ordine: pagina del blocco (introduzione e spiegazione, con l'esempio svolto in un riquadro giallo), esempio svolto da leggere, completamento, debugging, esercizio guidato. In fondo gli esercizi finali. Le **domande di comprensione** stanno sotto la pagina a cui si riferiscono e nella parte del completamento (`parte` 4, `dashboard.md`), anche quando fanno riconoscere un errore. Il debugging viene dopo il completamento: lo studente deve aver già scritto il codice giusto prima di cercare quello sbagliato. **Ogni blocco chiude con almeno un esercizio libero**, da scrivere da zero (funzione o programma, senza codice da completare né da correggere): non basta il guidato. Il numero di blocchi e di esercizi dipende dall'argomento: non ci sono numeri fissi.
- **Tipologie**: quelle con ED nel catalogo. Debugging: prima **con messaggi** (il codice si ferma con un errore, lo studente legge il messaggio e corregge), poi **silenzioso** (il codice gira ma il risultato è sbagliato), con CodeRunner dove si può (JavaScript, SQL, PHP); in HTML «Trova l'errore», perché il browser non dà errori; in CSS anche l'«Esercizio con controllo» con il codice da correggere nella casella (`=== preload`), perché il controllo trova graffe, due punti e punti e virgola sbagliati. Esercizi di HTML e CSS: quelli **brevi** si fanno dentro Moodle con il «Sito con l'editor» (`sito_html`), da un sito di partenza e con i controlli visibili, perché gli studenti vedano nell'anteprima l'effetto di ciò che scrivono; quelli **conclusivi** sono sempre una «Consegna con controllo automatico» (`consegna_auto`), perché gli studenti devono imparare a usare i file del loro computer (`tracce-html.md`, «Editor o file»). Esercizi finali negli altri linguaggi: CodeRunner.
- **Esercizi finali**: non per forza uno solo. Dove gli esercizi sono brevi se ne fanno altri simili (stessa struttura e difficoltà, contesto diverso). Quando la lezione introduce uno strumento di programmazione (per esempio l'early return) si fanno più esercizi complessivi, cioè esercizi che uniscono lo strumento nuovo ad argomenti già visti.
- **Uno schema o un concetto nuovo** (indicazioni, non obblighi): uno schema nuovo, per esempio l'early return, ha una sezione sua, con spiegazione, esempio svolto, lo stesso esempio a completamento, esercizio. Negli esercizi su un concetto nuovo la condizione resta semplice, perché la difficoltà sia il concetto e non la sintassi.
- **Regole sulle tracce**: estese ed esplicite, in forma impersonale. Lo strumento si può nominare: per ogni esercizio il docente sceglie nella scaletta se è **suggerito** o **non nominato**. Dove lo strumento non è scontato lo si suggerisce, dove la competenza dovrebbe essere acquisita si dà solo l'obiettivo. Di norma: strumento della lezione suggerito nel guidato e nei primi finali, non nominato negli ultimi; strumenti di lezioni precedenti non nominati.
- **Punteggi e tempi**: 100 punti. Pesi per parte, indicativi: comprensione e completamento 30 (domande sotto le pagine ed esempio svolto compresi), debugging 15, esercizio guidato 20, esercizi finali 35; dentro una parte i punti si dividono in parti uguali, il peso dei finali può salire quando si introduce uno strumento. Minuti orientativi: pagine 20-25 in tutto, comprensione e completamento 20-25, debugging 5-10, guidato 15, finali 30. Una lezione di due ore ha **105 minuti** disponibili (non 90): è il `tempo` da proporre per una ED, e la somma dei minuti deve starci con almeno 5 minuti di margine.
- **Pagine e sezioni**: le pagine di spiegazione stanno dentro il quiz come descrizioni, compresa «Come lavoriamo oggi». Ogni pagina di spiegazione o di esempio svolto ha sulla stessa pagina del quiz la sua prima domanda, e una pagina che chiede di fare qualcosa diventa una domanda con il controllo («Ogni pagina con la sua domanda» e «Pagine che chiedono di fare qualcosa» in `tracce-pagine.md`). Una sezione del quiz per l'introduzione e una per blocco, più quella degli esercizi finali. Le domande complesse (programmazione, esercizi liberi) su una pagina da sole.
- **Sostegno e feedback**: nel debugging il sostegno cala lungo la sequenza: prima quanti errori e dove, poi solo quanti, poi nessuna indicazione. Ogni errore è legato a un concetto della lezione (una JOIN mancante, `>` al posto di `>=`), mai un refuso fine a se stesso. Feedback su ogni opzione sbagliata, visibile subito.
- **Varianti**: nessuna, salvo richiesta del docente. Argomenti senza codice: preset EDT.

## EDT · Esercitazione con spiegazione, solo teoria

- **Scopo**: spiegare un argomento di sola teoria (senza codice) e verificare subito la comprensione. Come ED: voto interno, non visto né verbalizzato.
- **Progressione**: «Come lavoriamo oggi» (parte 0), poi blocchi; in ogni blocco una o più **pagine di spiegazione** (parte 1), ognuna seguita subito dalle sue **domande di comprensione** (parte 2), in ordine di livello a partire dall'eventuale domanda di ricordare («L'ordine delle domande e il livello «ricordare»»): la prima (o la prima coppia) sulla stessa pagina del quiz della spiegazione, le altre insieme sulla pagina successiva.
- **Tipologie**: vero/falso, risposta multipla (una o più giuste), risposta breve, completamento di testo, metti in ordine, corrispondenza.
- **Punteggi e tempi**: almeno 100 punti, tutti nelle domande di comprensione, a multipli di 5; nei Cloze un campo ogni 5 punti, tranne nelle domande di ricordare, che ne valgono 5 in tutto. Con le domande di ricordare e quelle doppie il totale può superare 100. Pagine senza punti. Tempo da decidere quiz per quiz (30 minuti per «Internet e il Web»), con almeno 5 minuti di margine.
- **Pagine e sezioni**: una sezione per l'introduzione e una per blocco.
- **Sostegno e feedback**: feedback su ogni opzione, visibile subito; non deve svelare la risposta di un'altra domanda della stessa pagina.
- **Nomi**: la pagina di spiegazione ha il prefisso «Spiegazione», come in ED.

## EP · Esercitazione pratica

- **Scopo**: solo esercizi, senza spiegazione; al massimo un richiamo breve degli argomenti, già spiegati in esercitazioni precedenti. Uso tipico: per casa, dopo la spiegazione e qualche esercizio in classe.
- Parti: richiamo breve, completamento, debugging, esercizio guidato, esercizi finali. Quando è il doppio per casa dell'esercizio finale di un'esercitazione («La ripetizione», sopra): una pagina di istruzioni e la sola consegna, 100 punti. Voto interno come nelle altre esercitazioni; strumento **non nominato**, perché gli argomenti sono già stati spiegati; durata libera, secondo il lavoro che il docente vuole assegnare; gli esercizi vanno dal più guidato al più libero.

## ER · Esercitazione complessiva di ripasso

- **Scopo**: rara, solo a inizio anno, per recuperare gli argomenti dell'anno precedente. Rispiega gli argomenti e procede come l'esercitazione con spiegazione, con profondità minore.
- **Partenza**: di solito dall'analisi dei quiz già pronti che spiegano gli argomenti da ripassare (export XML o backup `.mbz`, che `materiali-moodle` sa leggere). Se non ci sono, si parte dagli argomenti che dà il docente.
- **Profondità minore**: per ogni argomento una sola pagina breve e circa metà degli esercizi che avrebbe in una ED, scelti tra quelli che fanno emergere le lacune (lettura, completamento, un esercizio da scrivere).
- Pagina del blocco con il prefisso «Ripasso».
