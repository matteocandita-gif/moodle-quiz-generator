# Criteri di punteggio e di commento

Sono le regole **predefinite**: le preferenze del docente e il metro della verifica vengono prima (`preferenze-correzione.md`, con i codici delle regole). `regole.py` stampa quelle in vigore.

## La griglia generale

Si applica a ogni domanda di scrittura di codice, dentro la griglia specifica della riga (campo `correzione` della dashboard), quando questa non dice già come dare i punti parziali:

| Risposta | Fino al |
|---|---|
| corretta, salvo errori davvero marginali (una virgola, un punto e virgola) | 100% |
| logica e concetti corretti, con errori di sintassi | 80% |
| errori logici o di sintassi lievi | 60% |
| molto incompleta, o con errori logici o concettuali gravi | 40% |
| non svolta, o solo lo schema vuoto (`SELECT … FROM … WHERE` senza contenuto) | 0 |

- Punteggi a **mezzi punti** sulle domande da 5 punti in su; ai decimi solo dove il massimo è 1 o 2.
- **Errori di battitura**: non si penalizzano (un nome di tabella o di variabile sbagliato di una lettera, un anno scritto 2015 al posto di 2025) se non mostrano un concetto non capito. Se gli studenti potevano provare il codice e il risultato vuoto avrebbe dovuto insospettirli, si toglie al massimo mezzo punto. Se l'utente decide una griglia più severa per chi poteva provare il codice, segui la sua.
- **Le alternative corrette non sono errori**: `BETWEEN` o `>=` e `<=`, `LIKE '2025%'` per un anno, `COUNT(*)` o `COUNT(campo)`, la concatenazione PHP al posto dell'interpolazione, `GROUP BY c.Nome, c.Livello` dove la coppia è unica. Le convenzioni dei linguaggi della skill valgono per il codice che scriviamo noi, non per gli studenti (`verifiche-programmazione`).
- **Risultato giusto per caso**: righe giuste ma con una JOIN inutile, che in altri dati darebbe righe ripetute o perse, oppure un `GROUP BY` che funziona solo con quei dati. Si toglie un punto o un punto e mezzo su 6, spiegando il caso in cui sbaglierebbe.
- **Una sola causa, un solo errore**: se lo stesso errore si ripete in più domande (la data scritta senza apici), si toglie in ognuna, ma il commento lo spiega per intero solo la prima volta e poi lo richiama in breve.
- **Foglio di stile non collegato**, o nella cartella sbagliata o con un altro nome: è un errore solo, e si paga una volta, sui punti del collegamento. Le regole CSS si valutano leggendo il foglio dov'è, anche se i controlli automatici le danno tutte per mancanti: la proposta può quindi essere molto più alta del punteggio automatico, e nei criteri si scrive perché.

## Formattazione del codice

Vale in tutte le verifiche: ordine, rientri e a capo si valutano **solo se il resto dell'esercizio arriva all'80% del punteggio**. Sotto la soglia non tolgono punti (nel commento si può scrivere «**Formattazione:** … (non toglie punti)»), e la detrazione non porta mai l'esercizio sotto l'80%.

Quanto togliere lo dice la griglia della domanda. Negli esercizi di scrittura di HTML e CSS, se la griglia non lo dice, la formattazione vale 2 punti su 15, in proporzione sugli altri massimi:

| Codice | Si toglie |
|---|---|
| ogni elemento su una riga sua, elementi dello stesso livello allineati, liste e tabelle rientrate; nel CSS una dichiarazione per riga | niente |
| rientri irregolari, tabella non rientrata, molte righe vuote in mezzo | metà |
| nessun rientro | tutto |

Non contano le forme che vengono dalla ricostruzione dell'export (testo a capo dopo il tag di apertura, chiusura e apertura sulla stessa riga): se il codice ricostruito è spostato o incerto, la formattazione non si valuta e lo si scrive nei criteri.

## Verifiche di recupero

In un recupero conta di più la logica. Gli errori di sintassi non fanno scendere di fascia nella griglia generale: si **sommano** e si tolgono dal punteggio della logica a partire dall'alto, per intero finché si è sopra l'80% del massimo, a metà tra l'80% e il 60%, per un quarto sotto il 60%. Così pesano poco su un esercizio svolto male e restano importanti per arrivare al massimo. Il peso di ogni errore è quello dei controlli o dei punti che fa perdere. Poi si applica la regola della formattazione.

Sono errori di sintassi: un `>` o un tag di chiusura dimenticato, un `=` mancante, un nome scritto male (`scr`, `heref`). Sono errori di logica: il foglio di stile non collegato, un percorso sbagliato, tag HTML dentro un file CSS, una regola senza selettore.

## Studenti PDP: errori di sintassi

Per gli studenti PDP gli errori di sintassi pesano **la metà**, in ogni verifica: con la logica corretta ed errori di sintassi si arriva fino al 90% (invece che all'80%), e nei recuperi la somma degli errori si dimezza prima di toglierla. Gli errori di logica e le parti mancanti contano come per gli altri. Nel commento l'errore si spiega lo stesso, senza nominare il PDP; la scelta si scrive nei criteri della scheda.

## I conti li fa lo script

Per queste regole non fare i conti a mano, nemmeno quando il docente ha cambiato soglie e pesi (lo script li legge dalle sue regole): nel file dei voti scrivi le parti e il punteggio lo calcola `prepara_revisione.py` (`{"base": 18, "sintassi": 4, "formattazione": 2, "commento": "…"}`, con `"recupero": true` accanto a `criteri` se è un recupero e il metro della verifica non lo dice già). `sintassi` si scrive solo nei recuperi e per gli studenti PDP (la metà la calcola lo script); per gli altri è già nella `base`, con la griglia generale.

## Casi già decisi

Sono i casi incontrati correggendo verifiche vere: riprendili tali e quali se si ripresentano, salvo una regola diversa del docente. Se una verifica nuova li contraddice, chiedi. Che cosa succede (MySQL accetta un confronto che SQLite rifiuta) è un fatto tecnico e vale per tutti; quanto vale l'errore lo può cambiare il docente.

- **Data confrontata con un numero** (`DataAssunzione < 2018`, `DataIscrizione = 2025`): MySQL lo accetta convertendo la data, SQLite no, e il correttore restituisce zero righe. È un errore di sintassi con la logica giusta: fino all'80% (4,5 su 6).
- **Date senza apici o in formato italiano** (`2025-01-01`, `01-01-2025`, `2025/01/01` senza apici): errore di sintassi, fino all'80% se il resto è giusto.
- **Pari merito in un altro ordine**, quando la traccia chiede un solo criterio di ordinamento e i dati hanno pari merito: risposta corretta, punteggio pieno, anche se Moodle l'ha messa a 0. Controlla con lo script che l'ordinamento richiesto sia rispettato davvero.
- **JOIN interna con `IS NULL` per «chi non ha»**: l'idea di cercare il campo vuoto è giusta, manca la LEFT JOIN. Vale il 40–50%.
- **Condizione rovesciata** (`IS NOT NULL` per le iscrizioni attive, `>` al posto di `<`): errore logico lieve se tutto il resto è giusto, il 60% circa.
- **GROUP BY sul nome invece che sulla chiave**, quando ci sono omonimi nei dati (corsi Yoga di livelli diversi, due istruttori con lo stesso nome): errore logico, il 60% circa. È di solito la trappola della domanda.
- **Manca il GROUP BY** in una domanda di raggruppamento: è il concetto della domanda, quindi il 40%, anche se JOIN, COUNT e ordinamento sono giusti.
- **Errore solo di stampa** (una maiuscola, uno spazio, una parola diversa dalla traccia) con il programma corretto: punteggio pieno anche se Moodle ha dato 0, con il commento «Programma corretto» e la «Sintassi:» da seguire.
- **Manca solo il caso del valore sentinella subito** (il primo 0): si toglie un punto.
- **Pagina PHP**: si valutano le fasi (lettura dei dati del form, connessione, query, esecuzione, chiusura, elaborazione con il controllo delle righe e il ciclo). Ripartizione usata su 18 punti: dati 2, connessione 3, query 6, esecuzione 2, elaborazione 5. Poi si applica la griglia generale. I tag HTML dentro le `echo` non si vedono nell'export e non si valutano.
- **Pagina HTML, `lang="it"`**: non è richiesto. Se c'è va bene, anche scritto male; se manca non è un errore.
- **Pagina HTML, formattazione**: un codice corretto ma senza rientri vale 13 su 15 (sopra, «Formattazione del codice»). Nel commento una riga «Formattazione:».
- **Prompt per l'IA scritto dallo studente**: si valuta come un buon **primo messaggio** per avviare la conversazione, non come un prompt con tutti i requisiti. Toglie punti ciò che contraddice le informazioni della traccia o inventa dati, il contesto essenziale che manca, la richiesta non esplicita («mi servirebbe un sito» invece di «crea le pagine», «crea una bozza», «discutiamo di che cosa fare»). Le regole per il codice o la forma della risposta, se la traccia non le chiede, non si pretendono.
- **Sito con l'editor** (`sito_html`, `sito_php`): la risposta è il sito intero, e nei `DNN.txt` si legge file per file, con l'elenco dei controlli non superati in testa. Si valuta il codice dei file come una pagina HTML (le stesse regole di `lang="it"` e formattazione). Con il sito il codice arriva con a capo e rientri veri, quindi la formattazione si valuta sempre, salvo che l'import da Moodle non sia riuscito a rimetterli (lo si scrive nei criteri).
- **Passi dello stesso sito** (esercizi a passi con «Copia sito» e «Incolla sito»): ogni domanda si valuta **solo sulla parte nuova** del suo passo, cioè i file nuovi e le righe aggiunte o cambiate rispetto allo stesso studente nella domanda prima (nei `DNN.txt` i file uguali sono segnati «uguale a DNN», nella dashboard restano chiusi). Anche la formattazione si valuta solo sulla parte nuova. Un errore si conta **solo nel passo in cui compare la prima volta**: se resta nei passi dopo non si toglie di nuovo, e se lo studente lo corregge in un passo dopo il punteggio del passo prima non cambia. Se lo studente non ha incollato il passo prima e ha riscritto il sito, si valuta comunque solo ciò che chiede il passo. Se nel passo dopo manca un file del passo prima («tolto»), non si toglie niente per quel file: si valuta ciò che chiede il passo.
- **Teoria aperta**: punti per richiesta, come nella griglia della riga. Una risposta che risponde ad altro vale 0 su quella richiesta, anche se ciò che dice è giusto.

## Il commento

L'utente lo incolla in Moodle per lo studente, che lo legge alla restituzione.

- **Solo se il punteggio non è pieno.** Con il punteggio pieno il campo resta vuoto, salvo che l'utente chieda per quella domanda un commento positivo anche lì, o lo voglia sempre (regola C01).
- **Breve e fattuale**: due o quattro frasi. Prima che cosa è giusto, in poche parole, poi ciò che manca o è sbagliato e **la forma corretta**, cioè la condizione, la clausola o il passaggio giusto, scritto in chiaro. Niente lodi generiche, niente «ottimo lavoro ma».
- **Prima l'errore commesso, poi la forma corretta.** La forma corretta da sola non basta: per molti studenti va detto in modo esplicito che cosa hanno sbagliato nel loro codice, altrimenti non sanno dove guardare.
  - **Nominare l'errore**: una frase breve dice che cosa è sbagliato in quel codice («hai usato male le parentesi»); se serve, si cita tra apici inversi il pezzo scritto dallo studente.
  - **Una frase sola per lo stesso errore**: se si ripete su più righe si nomina una volta, senza elencare le righe.
  - **La forma corretta in contrasto con l'errore**: fa vedere la differenza con ciò che lo studente ha fatto («e **solo** il codice tra le graffe», se tra le graffe aveva messo anche la condizione).
  - **Il blocco di codice legato al caso**: una breve frase lo introduce («Qui sarebbe:») e il codice usa le variabili dello studente, così si capisce che è il suo esercizio corretto e non un esempio generico.
  - Errore e correzione stanno sulla stessa riga, perché parlano della stessa cosa. Esempio: «**Sintassi:** hai usato male le parentesi. La condizione deve stare tra le tonde subito dopo `if`, e solo il codice tra le graffe. Qui sarebbe:», seguito dal blocco di codice.
- **Che cosa hai scritto e che cosa serve**: da ogni frase lo studente deve capire se parla **del suo codice** o di **come deve essere**. Una frase al presente che descrive la soluzione («I pallini del livello hanno tutti `name="livello"`», «Il menù ha `name="classe"`») sembra la descrizione di ciò che ha scritto, e non fa capire qual è l'errore.
  - **Il codice dello studente** si dice al passato, in seconda persona, oppure con «nel tuo codice»: «hai dato ai pallini `name` diversi», «nel tuo codice il menù non ha `name`».
  - **La forma richiesta** si dice con un verbo che la presenta come richiesta: «deve», «devono», «va», «vanno», «serve», «la traccia chiede». Esempio: «I pallini del livello devono avere tutti `name="livello"`, così se ne spunta uno solo.»
  - Meglio ancora le due cose insieme, sulla stessa riga: «Nei pallini del livello hai usato `name` diversi: devono avere tutti `name="livello"`, così se ne spunta uno solo.»
  - Il presente semplice resta per ciò che è giusto, con il giudizio («Riquadri **corretti**»), e per spiegare come funziona il codice in generale («con lo stesso `name` se ne può spuntare uno solo»).
  - Prima di salvare, rileggi ogni riga del commento con questa domanda: lo studente capisce se parla di quello che ha scritto o di quello che serve? Se no, riscrivila.
- Per gli errori di sintassi, «Sintassi:» seguito dall'errore e dalla forma corretta, in una frase a parte, così lo studente distingue la logica dalla forma.
- Nella teoria, per le richieste sbagliate o mancanti, la risposta attesa in una o due frasi. Un commento lungo che rispiega tutta la domanda non serve.
- **Paragrafi**: con più richieste, un paragrafo per richiesta (a capo prima di «Richiesta 2: …», «Manca la richiesta 3. …»); la frase «Sintassi:» in un paragrafo a parte; nei commenti lunghi su una pagina intera (HTML, PHP) un paragrafo per ogni parte. Gli a capo si scrivono come \n nel testo: la pagina li copia in Moodle come paragrafi.
- **Un concetto per riga**: gli studenti spesso scorrono il commento senza leggerlo, quindi ogni frase va su una riga sua (il giudizio, l'output atteso, ogni errore con la sua correzione), anche dentro la stessa richiesta e anche nei commenti brevi. Vale anche per il punto e virgola: due concetti scollegati non si uniscono con «;» ma vanno su due righe («Le chiamate vanno fatte con le lezioni lette, `costoCorso(lezioniAnna)`.» / «`console.log=Anna` non stampa, …»). Restano insieme solo le coppie che si spiegano a vicenda (`x` e `y` sono i parametri…; 6 e 8 sono gli argomenti…). I due punti tengono insieme sulla stessa riga la spiegazione e la correzione dello stesso errore. Esempio: «**Richiesta 1:** il codice stampa `Somma: NaN`.» / «Gli errori sono individuati, ma manca il perché: con `i <= voti.length` … la condizione giusta è `i < voti.length`.» / «`somma = 0` dentro il `for` … la riga va tolta dal ciclo.», su tre righe.
- **Testo semplice, con il codice tra apici inversi**: niente altro Markdown (a parte il grassetto, sotto) e niente elenchi, ma ogni pezzo di codice (istruzioni, condizioni, nomi di variabili e di funzioni, testo stampato riportato esattamente) va tra apici inversi: `let i = 0`, `i < voti.length`, `$_GET["giorno"]`. La pagina lo copia in Moodle come codice (`<code>`) e sotto il commento ne mostra l'anteprima; le parole comuni che sono anche nomi di variabili si marcano solo quando indicano la variabile.
- **Blocchi di codice**: quando la correzione ha più di due istruzioni (una funzione con il corpo, un ciclo, un `if` con i rami, un programma) si scrive come blocco, tra una riga ```js e una riga ```, con gli a capo e i rientri, non tutta su una riga. Le spiegazioni brevi possono stare nel blocco come commenti in linea (`// si conta`), oppure si riscrive la frase che introduce il blocco. La pagina lo copia in Moodle come `<pre><code>`.
- **Grassetto: etichette e poche parole chiave**, tra `**` e `**`, per guidare la lettura senza appesantire. In grassetto vanno le etichette all'inizio del paragrafo («**Richiesta 2:**», «**Primo errore:**», «**Frammento A:**», «**Sintassi:**», «**Manca la richiesta 3:**», «**Risposta appena impostata:**»), il giudizio breve nella prima frase («Output e differenza **corretti**.») e al massimo due o tre parole chiave per paragrafo, quelle che dicono l'errore («**che non esiste**», «**riporta la somma a zero a ogni giro**»). Mai dentro il codice, né in linea né nei blocchi, e non nella riga «Clicca su «Mostra/Nascondi soluzione dell'autore»…». La pagina lo copia in Moodle come `<b>`; nella copia come testo semplice gli asterischi si tolgono.
- **La frase sull'IA non va nel commento**: la aggiunge la pagina, in corsivo, quando si copia («Il seguente feedback è stato scritto con l'aiuto di una IA generativa. La valutazione è stata svolta dal docente.»). Se l'utente vuole un'altra frase, la cambia in «Personalizza» (regola C08); per una sola verifica c'è il campo `disclaimer` del suo documento.
- **Risposta non svolta**: «Risposta non svolta.» Se c'è solo lo schema: «Risposta appena impostata: …» e che cosa manca.
- **Domande CodeRunner non svolte o completamente sbagliate** (fino al 20% del massimo, oppure con il codice di un'altra domanda): ogni domanda CodeRunner ha la soluzione dell'autore, quindi niente soluzione intera nel commento. Una o due frasi sull'errore principale (e l'eventuale «Sintassi:»), poi a capo: «Clicca su «Mostra/Nascondi soluzione dell'autore» per vedere un esempio di soluzione corretta.» Per gli errori puntuali, invece, il commento li indica e riporta il pezzo di codice giusto.
- Tono neutro e rispettoso: si parla della risposta e di ciò che lo studente ha fatto, anche in seconda persona («hai usato male le parentesi»), mai di come è lui: niente giudizi come «non hai capito».
