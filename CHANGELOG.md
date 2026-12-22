# Changelog

Le novità di ogni versione di «Moodle: quiz generator». Le righe segnate **Dashboard** cambiano la pagina «Bozze dei quiz», quelle segnate **Editor mappe** la pagina «Mappe dei prerequisiti», quelle segnate **Tracce** la pagina «Tracce di progettazione», quelle segnate **Correzione verifiche** la pagina con lo stesso nome: Claude propone di aggiornarle, e quiz e mappe salvati restano.

## 1.0.0 — 22/12/2026

La prima versione completa: chiude la revisione generale del plugin. Il percorso intero, dalla richiesta al quiz ripristinato in Moodle, è stato provato con un quiz vero.

**Nuovo in questa versione**

- **Copie PDP anche senza la banca condivisa**: le riduzioni («L'esercizio che segue non è da svolgere…») e le dichiarazioni sulle mappe e sul tempo stanno in una banca delle domande di Moodle. I docenti di informatica del Salvemini usano quella del deposito delle terze; chi non può accedervi, o insegna un'altra materia, ora può crearsi la sua: «preparami la banca per le copie PDP», e Claude dà il file da importare e i passi. La stessa banca contiene la «Domanda per note e correzioni». La spiegazione è nella guida, «Studenti con PDP».
- **Prove**: da 24 a 25 controlli automatici.

**Se arrivi da una versione di prima di dicembre**, le novità più utili:

- **Personalizza** (l'ingranaggio in alto a destra): le regole del plugin si cambiano, e valgono solo per te. Puoi creare i tuoi tipi di quiz e le tue tipologie di domanda.
- **Altre materie**: chi non insegna informatica nasconde la programmazione.
- **Correzione delle verifiche**: regole, criteri della singola verifica e griglie di valutazione tue.
- **Immagini e file** dei quiz si caricano e si vedono nella dashboard.
- **JavaScript sulla pagina (DOM)**: esercizi corretti da soli.
- **Meno testo perso**: se Claude scrive mentre modifichi, o un salvataggio non riesce, le tue modifiche restano.

**Da fare**

- Chi ha già la 0.16.38: niente, le pagine non cambiano.
- Chi ha una versione precedente: aggiornare il plugin, poi scrivere in chat «aggiorna le dashboard dei quiz». Quiz, tracce, correzioni e mappe salvati restano.
- Prove superate.

## 0.16.38 — 22/12/2026

- **Dashboard** (pagina 0.14.5), **Correzione verifiche** (1.11.2) e **Tracce** (1.5.4): i link alle conversazioni tornano quelli di prima della 0.16.37. L'app di Claude non apriva i nuovi indirizzi da dentro una pagina («Impossibile aprire questo link qui»). Si aprono quindi di nuovo in Claude Code.
- **Da fare**: aggiornare le tre pagine. Quiz, correzioni e tracce salvati restano.
- Prove superate.

## 0.16.37 — 22/12/2026

- **Dashboard** (pagina 0.14.4), **Correzione verifiche** (1.11.1) e **Tracce** (1.5.3): i link alle conversazioni con Claude ora si aprono tra le chat, non più in Claude Code. Vale anche per quelli già salvati.
- **Da fare**: aggiornare le tre pagine. Quiz, correzioni e tracce salvati restano.
- Prove superate.

## 0.16.36 — 22/12/2026

Due difetti trovati provando un quiz completo, dalla richiesta fino a Moodle.

- **Dashboard** (pagina 0.14.3): anche i **file da scaricare** che un quiz dà agli studenti (per esempio la cartella di un sito in `.zip`) si caricano nella pagina, come le immagini: «Carica» accanto al file, nel Dettaglio. Prima non si poteva, e «Esporta» non riusciva a generare il backup di questi quiz. Al massimo 2 MB per file.
- **Dashboard**: un debug fatto con il «Sito con l'editor» (HTML, CSS, JavaScript sulla pagina, PHP) non viene più segnalato come «non è una domanda di debugging».
- **«Esporta»** prende immagini e file dalla dashboard; se ne manca uno non genera il backup e dice quale.
- **Da fare**: aggiornare la pagina «Bozze dei quiz» (0.14.3). È cambiato anche il testo dell'attività programmata «Avvia quiz dalla dashboard»: Claude lo aggiorna insieme alla pagina. I quiz salvati restano.
- **Prove**: da 23 a 24 controlli automatici. Prove superate.

## 0.16.35 — 22/12/2026

- **Dashboard** (pagina 0.14.2): se nel modulo «Nuovo quiz» spunti «Ho dei file da allegare», Claude non scrive la scaletta finché non li riceve, ma la pagina diceva solo «In attesa della scaletta». Ora dice «Claude aspetta i tuoi file», dà il link alla chat in cui allegarli e ha il pulsante «Procedi senza file».
- **Da fare**: aggiornare la pagina «Bozze dei quiz» (0.14.2). I quiz salvati restano.
- Prove superate.

## 0.16.34 — 22/12/2026

Gli esercizi di JavaScript sulla pagina (DOM) si correggono da soli. Finora i controlli leggevano lo script senza eseguirlo, e un esercizio sbagliato poteva prendere tutti i punti.

- **Controlli che eseguono lo script** (nuovi, nei siti con l'editor e nelle consegne in .zip): un test scrive nei campi, fa clic e guarda che cosa compare, per esempio `scrivi("prezzo", 200)`, `clic("calcola")`, `mostra("risultato", 180)`. Ci sono anche elementi aggiunti, mostrati o nascosti, classi, colori, finestre di avviso, menù, caselle, tempo che passa, numeri casuali e funzioni che restituiscono un valore.
- **Messaggi per lo studente**: che cosa è stato provato, che cosa si vede e che cosa doveva vedersi. Quando il motivo si riconosce, lo dicono: la riga dell'errore, un evento non collegato, una funzione collegata con le parentesi, un campo letto troppo presto, un modulo che ricarica la pagina, `innerHtml` al posto di `innerHTML`.
- **Istruzioni nuove** (`tracce-dom.md`): quali esercizi scegliere per il DOM, come scrivere tracce e test. Prima, chiedendo un quiz di JavaScript, Claude poteva scegliere domande che girano fuori dal browser.
- **Limiti**: i controlli usano un browser simulato, confrontato con Chrome su 96 prove. Non conosce posizioni, animazioni, disegni e librerie esterne. L'anteprima dell'editor non apre `alert` e `prompt`: Claude usa messaggi scritti nella pagina, e la generazione avvisa se la soluzione li usa.
- **Da fare in Moodle** (una volta, l'amministratore): aggiornare il prototipo `html_con_file`, sostituendo il Template e il testo della domanda prototipo. Le domande già fatte non cambiano. `css_con_test` e `php_sito` hanno lo stesso template: si possono aggiornare con calma.
- **Prove**: da 22 a 23 controlli automatici. Nessuna pagina da aggiornare.
- Prove superate.

## 0.16.33 — 22/12/2026

- **Tracce** (pagina 1.5.2): nella vista «Soluzione» le ipotesi aggiuntive comparivano due volte, da sole e in testa alla documentazione. Ora si vedono una volta, come nel Word e nell'HTML.
- **README**: istruzioni di installazione con i nomi attuali dei pulsanti di Claude, e un cenno per chi non insegna informatica.
- **Da fare**: aggiornare la pagina «Tracce di progettazione» (1.5.2). Le tracce salvate restano.
- Prove superate.

## 0.16.32 — 22/12/2026

- **Tabelle in SQL dal modello** (nuovo, `tabelle_sql.py` di `diagrammi-er`): quando una traccia chiede la definizione delle tabelle, i `CREATE TABLE` per MySQL si generano dal modello E/R, nell'ordine giusto, con chiavi, `NOT NULL`, `UNIQUE` e `CHECK`. Prima Claude li scriveva ogni volta a mano. Un vincolo che non sa tradurre lo segnala.
- Entrano da soli nella soluzione completa (Word, HTML, Markdown) e in quella della dashboard «Tracce di progettazione».
- Provate su MySQL 8 con sette tracce vere, comprese le righe che i vincoli devono respingere.
- Nessuna pagina da aggiornare.
- Prove superate.

## 0.16.31 — 22/12/2026

Database, diagrammi E/R, tracce e mappe: errori trovati rigenerando le tracce, le mappe e i database veri.

- **Controllo delle query** (`verifica_query.py`): con `HAVING COUNT(*)`, `IN (…)` o `ORDER BY COUNT(*)` alcune varianti sbagliate non venivano provate davvero, ma risultavano smascherate. Ora si provano, insieme agli estremi di `BETWEEN`; un apostrofo in un commento non crea più falsi allarmi.
- **Nomi delle tabelle**: plurali corretti per molti nomi comuni (Corso → Corsi, Regista → Registi, Medico → Medici, Videogioco → Videogiochi; Citta resta Citta).
- **Schema relazionale**: Claude segnala due tabelle o due campi con lo stesso nome, per esempio quando una partita si collega due volte alla squadra. Un'associazione 1 a 1 di un'entità con sé stessa ha il vincolo «unico».
- **Campi che possono restare vuoti**: tra i vincoli dello schema relazionale ci sono anche le chiavi esterne facoltative, per esempio il tutor di un volontario, con gli attributi dell'associazione che le seguono.
- **Diagrammi**: gli attributi di un'associazione non si sovrappongono più: se non ci stanno, si aprono a ventaglio. Lo script segnala da solo scritte, linee e forme che si toccano.
- **Soluzione completa**: può contenere anche la definizione delle tabelle in SQL.
- **Tracce** (pagina 1.5.1): nella documentazione, una cella con il carattere `|` non si divide più in due.
- **Mappe**: il backup creato in chat non contiene più i campi di gestione dell'editor.
- **Database didattici**: nel «Veterinario» piccolo mancava la razza vuota (NULL) dichiarata nella scheda; riconosciute tutte le parole riservate di MySQL; tolto dalla pagina un riferimento al computer dell'autore. Tutti i database del catalogo importati in MySQL 8 senza errori.
- **Istruzioni delle tracce**: importazione e installazione in due file a parte, così chi crea una traccia legge meno; la soluzione dalla dashboard non genera più file che nessuno usa.
- **Prove**: da 21 a 22 controlli automatici.
- **Da fare**: aggiornare la pagina «Tracce di progettazione» (1.5.1). Le tracce salvate restano.
- Prove superate.

## 0.16.30 — 22/12/2026

La produzione dei quiz: errori trovati rigenerando 37 quiz veri. Le domande già in Moodle non cambiano da sole.

- **Elenchi numerati**: un elenco interrotto da un codice, un titolo o un paragrafo ripartiva da 1. Ora riprende dal numero scritto nella traccia, in Moodle e nell'anteprima.
- **Domande PHP**: la correzione scritta nella dashboard non arrivava in Moodle. Ora è nel feedback generale, come nelle altre domande.
- **Domande JavaScript e SQL**: un blocco di codice nella correzione compariva con i segni `[[codice]]` invece che formattato.
- **Menù a tendina**: `&note=` diventava `¬e=`, e un'opzione con un tag, come `<p>`, restava vuota.
- **Tabelle e riquadri**: `a || b` dentro una cella divideva la cella in due; il codice nel titolo di un riquadro restava con gli apici inversi.
- **Debug**: Claude segnala un codice di partenza che supera già tutti i test, e dice in quale test si ferma lo studente e che cosa vede. Una pagina PHP con un ciclo infinito non blocca più la generazione.
- **SQL**: segnalate le query con il risultato in un ordine non unico, che possono far sbagliare una risposta giusta.
- **Confronto con Moodle**: segnalava come diverse circa metà delle domande di un backup appena generato. Ora mostra solo le differenze vere, e l'aggiornamento della dashboard cambia solo le righe modificate in Moodle.
- **Importare un backup**: tornano le immagini, i file da scaricare, i link, i codici «da leggere» con le lettere vere, i numeri degli elenchi, le righe della casella di risposta e il nome delle pagine «Ripasso: …».
- **Messaggi più chiari**: due righe con la stessa posizione fermano la generazione; per le tipologie tolte (esercizi HTML e CSS liberi) si dice che cosa usare; un avviso solo quando la verifica ha la sola variante a.
- **Istruzioni PHP**: tolti i resti del vecchio prototipo con le query simulate; un solo testo per il riquadro «N.B. questa è una simulazione».
- **Prove**: da 19 a 21 controlli automatici.
- **Da fare**: aggiornare la pagina «Bozze dei quiz» (0.14.1). I quiz salvati restano.
- Prove superate.

## 0.16.29 — 22/12/2026

La correzione delle verifiche personalizzabile, seconda parte: la griglia di valutazione del docente. Chi non ne crea una continua con quella del plugin, che non cambia.

- **Correzione verifiche** (pagina 1.11.0), **«Le tue griglie di valutazione»** in «Personalizza»: ogni docente crea le sue griglie, con competenze, descrittori e livelli. Si parte da zero, da una copia di quella del plugin, o allegando in chat a Claude una griglia che si usa già (Word, PDF o foto).
- **Consultare le griglie**: l'elenco mostra per quali verifiche è ognuna, e «Vedi» apre la tabella intera, anche della griglia del plugin.
- **Livelli a scelta**: da due a otto, con nomi propri e la percentuale a cui arriva ognuno («Base fino al 69%»). Senza percentuali i livelli sono larghi uguali.
- **Una griglia per ogni tipo di verifica**: in «Per quali verifiche» si scrive quando va usata, e Claude sceglie quella giusta; la griglia **predefinita** vale per tutte le altre. Le domande alle competenze le assegna Claude, seguendo ciò che hai scritto in «Quali domande ci vanno». Nella verifica (vista «Feedback») puoi cambiare le assegnazioni o scegliere un'altra griglia.
- **Dashboard** (pagina 0.14.0): la griglia del docente si vede e si modifica anche nella scaletta della verifica, con i suoi livelli.
- **Tracce** (pagina 1.5.0): con le righe personalizzate si cambiano anche i livelli, e la griglia nel Word ha le colonne giuste.
- **Corretto**: con competenze da uno o due punti la griglia mostrava fasce impossibili («2,5-2»), e con un solo punto il punteggio pieno non arrivava all'ultimo livello. Ora un livello senza punteggi possibili mostra un trattino.
- **Prove**: da 18 a 19 controlli automatici.
- **Da fare**: aggiornare le pagine «Correzione verifiche», «Bozze dei quiz» e «Tracce di progettazione». Quiz, tracce, correzioni e griglie salvate restano.
- Prove superate.

## 0.16.28 — 22/12/2026

La correzione delle verifiche diventa personalizzabile, prima parte: le regole del docente e il metro della singola verifica. Chi non cambia niente corregge come prima.

- **Correzione verifiche** (pagina 1.10.0), **«Personalizza»**: l'ingranaggio in alto a destra mostra le regole con cui Claude valuta e scrive i commenti, e permette di cambiarle: griglia generale del codice, formattazione (punti e soglia, oppure «Non la valuto»), recuperi, sintassi per gli studenti PDP, somiglianze; quando scrivere il commento, quanto lungo, «tu» o forma impersonale, frase sull'uso dell'IA (si può riscrivere, non togliere). Si possono aggiungere regole proprie, a parole. Senza domande di programmazione le regole sul codice spariscono.
- **Metro della verifica**: prima di proporre i voti Claude riassume i criteri di quella verifica e chiede solo ciò che manca. Quelli che valgono solo lì restano scritti nella verifica (vista «Per domanda») e contano più delle regole generali. Se li cambi dopo le proposte la pagina lo segnala, e in chat basta scrivere «riapplica il metro della verifica».
- **La prima volta** Claude propone, una volta sola, le regole che si cambiano più spesso.
- **Un voto solo**: il riepilogo mostrava il voto esatto (6,4) e la griglia quello al mezzo voto (6,5). Ora il voto è ovunque al mezzo voto, con quello esatto accanto in piccolo; anche media, sufficienti, grafico e tabella finale contano il voto arrotondato. Chi ha bisogno di un altro arrotondamento lo chiede in chat.
- **Regole dalle tue correzioni**: se cambi più volte i punteggi per lo stesso motivo, Claude può proporti di farne una regola. Non la salva mai da solo.
- I conti continua a farli lo script, con i valori scelti dal docente.
- **Da fare**: aggiornare la pagina «Correzione verifiche». Verifiche, punteggi e commenti salvati non cambiano.
- Prove superate.

## 0.16.27 — 22/12/2026

Sesto blocco della revisione generale (fatto prima del quarto): le quattro pagine. Quasi tutto riguarda testi e scelte che si potevano perdere.

- **Se Claude scrive mentre modifichi** una domanda o una traccia («Bozze dei quiz», «Tracce di progettazione»): si salvano solo le parti che hai cambiato tu, quindi quello che Claude ha scritto nel frattempo resta. Se avete cambiato la stessa parte, la pagina te lo dice e chiede un secondo clic. Prima l'ultimo salvataggio copriva tutto.
- **Se un salvataggio non riesce**: la pagina riprova da sola e il tuo testo resta nella casella. Prima spariva, e in «Tracce di progettazione» si leggeva comunque «Traccia salvata».
- **Tracce** (pagina 1.4.0): togliere una riduzione PDP, una frase propria o le righe della griglia ora funziona (prima tornavano da sole); la riduzione segue la sua query quando la sposti o ne togli un'altra; la conferma di eliminazione si vede; il messaggio di «Archivia» è quello giusto. Se la sessione di Claude si interrompe, **«Sblocca la traccia»** permette di riavviarla: prima restava «Claude ci lavora» per sempre.
- **Correzione verifiche** (pagina 1.9.0): il resoconto che stai scrivendo non si chiude più quando Claude scrive altre righe; un errore nel salvarlo non può più cancellare quelli degli altri studenti; eliminando una verifica si eliminano anche i feedback; «Torna alla proposta automatica» della griglia funziona; i menù mescolati non contano come varianti nemmeno nelle verifiche già caricate; su schermi stretti si raggiungono tutte le viste.
- **Dashboard** (pagina 0.13.0): lo stesso avviso su più domande sta in una riga sola, con un pulsante per domanda.
- **Editor mappe** (pagina 1.0.2): cambiando mappa mentre si sta salvando non si perdono le ultime modifiche.
- **Dati che tardano ad arrivare**: dopo dieci secondi le pagine lo dicono, invece di restare su «Caricamento».
- **Prove**: le quattro pagine si provano anche con salvataggi falliti, salvataggi lenti e scritture di Claude in contemporanea.
- **Da fare**: aggiornare le quattro pagine. Quiz, tracce, correzioni e mappe salvati restano.
- Prove superate.

## 0.16.26 — 22/12/2026

Terzo blocco della revisione generale: la progettazione dei quiz.

- **Claude legge molto meno prima di cominciare**: le istruzioni sono divise per fase (sempre, scaletta, dettaglio, quando capita). Per la scaletta di un'esercitazione HTML si passa da circa 25.800 a 12.300 parole; per il quiz intero a 18.800. Ripetizioni tolte; nessuna regola didattica cambiata, salvo quelle elencate qui sotto.
- **Dashboard** (pagina 0.12.1), **meno falsi avvisi**: la pagina segnalava come sbagliate cose previste dalle regole. Ora non avvisa più per una verifica con la sola variante a (una nota sola invece di un avviso per posizione), per la preparazione, una domanda breve o la teoria sulla stessa pagina dell'esercizio, per i Cloze e le risposte multiple nelle verifiche di programmazione, per i punti oltre 100 dovuti alle domande di ricordare e doppie. Due domande complesse sulla stessa pagina restano segnalate. Le istruzioni della verifica hanno la loro parte.
- **Verifiche di HTML e CSS**: in una verifica l'«Esercizio con controllo» mostrava i controlli agli studenti, se la riga non diceva altro; ora sono nascosti come nel «Sito con l'editor». Le regole delle verifiche valgono anche per HTML e CSS, con una sezione propria.
- **Esercitazioni con spiegazione, punti e minuti nuovi**: comprensione e completamento 30 punti, debugging 15, guidato 20, finali 35 (prima 20, 25, 20, 35), con minuti più vicini a quelli reali. Sono indicativi: se un'esercitazione se ne allontana la pagina mette una nota, non un avviso. Chi ha una sua preferenza la mantiene.
- **Argomento nuovo**: come indicazione, uno schema nuovo ha una sezione sua (spiegazione, esempio svolto, completamento, esercizio) e gli esercizi su un concetto nuovo hanno condizioni semplici. In SQL è ammesso `LIMIT`, senza che debba esserci in ogni verifica.
- **Regole aggiunte**: le domande di comprensione hanno una parte precisa nella scaletta; per ogni argomento ci si chiede se è da saper scrivere o da saper leggere; nel testo delle domande le regole CSS vanno su più righe; nei quiz sull'IA ogni prompt ha una richiesta esplicita, e quello scritto dagli studenti si valuta come primo messaggio.
- **Correzioni alle istruzioni**: rimandi sbagliati, l'invio dei moduli nell'anteprima (c'è, le istruzioni dicevano di no), il riquadro del manuale solo se il docente ha indicato il suo libro, «voi» nelle domande brevi e forma impersonale negli esercizi.
- **Prove**: da 17 a 18 controlli automatici.
- **Da fare**: aggiornare la pagina «Bozze dei quiz». Cambia anche il testo dell'attività «Avvia quiz dalla dashboard» (Claude lo aggiorna insieme alla pagina).
- Prove superate.

## 0.16.25 — 22/12/2026

Secondo blocco della revisione generale: la correzione delle verifiche.

- **Domande chiuse calcolate da sole**: per Cloze, risposta multipla, trova l'errore, vero/falso, risposta breve e corrispondenza Claude ricalcola il punteggio di Moodle dalle risposte e lo propone senza passaggi a mano. Se una risposta non si riconosce non mette 0: dice di guardarla in Moodle.
- **SQL**: `INSERT`, `UPDATE`, `DELETE` e `CREATE TABLE` risultavano sempre corretti se la sintassi era giusta, anche con dati sbagliati. Ora si esegue anche il controllo della domanda, come in Moodle, e contano i nomi delle colonne.
- **HTML e CSS**: anche gli esercizi con controllo automatico nella casella vengono rieseguiti.
- **«Domanda per note e correzioni»**: la lettura della verifica non si ferma più, e le annotazioni degli studenti restano.
- **Menù mescolati**: non risultano più tante varianti quanti sono gli studenti, quindi l'abbinamento alle domande non va più corretto a mano.
- **Le tue righe sono protette**: rilanciando la preparazione delle proposte, le righe già inserite in Moodle o cambiate da te restano come sono.
- **Tabella finale**: uno studente con la sigla diversa in alcune domande veniva contato due volte nella media.
- **Regole**: la formattazione del codice si valuta solo se il resto dell'esercizio arriva all'80%, e non porta mai sotto; nei recuperi gli errori di sintassi si sommano e pesano per intero sopra l'80%, a metà tra il 60% e l'80%, un quarto sotto. I conti li fa lo script. Per gli studenti PDP gli errori di sintassi pesano la metà. Un foglio di stile non collegato si paga una volta sola, sul collegamento, e le sue regole si valutano lo stesso. Aggiunto come si valuta un prompt per l'IA scritto dagli studenti.
- **Somiglianze**: le domande chiuse non si confrontano più (davano decine di falsi allarmi), e nelle risposte a parole si trovano anche le coppie in cui una delle due ha il punteggio pieno.
- **Correzione verifiche** (pagina 1.8.4): importando la tabella della copia PDP il codice di un esercizio finiva nella domanda dopo, ora va nella sua; un tag senza `>` finale non riempie più il codice di spazi; per un nuovo studente PDP la pagina riprende le domande escluse degli altri; un punteggio automatico non calcolato risulta da controllare in Moodle.
- **Da fare**: aggiornare la pagina «Correzione verifiche».
- Prove superate.

## 0.16.24 — 22/12/2026

Primo blocco della revisione generale: meno passaggi a mano e più controlli prima di ogni rilascio.

- **Niente più «Scarica il quiz» da allegare**: Claude salva da solo su file i dati delle dashboard, anche in chat, e genera il backup o corregge la verifica partendo da lì. Il pulsante resta, ma serve solo nel caso raro in cui il salvataggio non sia possibile.
- **Correzione delle verifiche**, tre errori corretti: la riesecuzione del codice si fermava se la domanda SQL non indicava il database (quando il quiz ne ha uno solo ora usa quello); un test visibile non superato poteva essere indicato come «test nascosto»; una query con una colonna in meno dava «10 righe invece di 10», ora dice quante colonne mancano o quante righe hanno valori diversi.
- **Correzione delle verifiche**: gli esercizi HTML e CSS con controllo automatico non vengono più eseguiti per errore come JavaScript: restano da correggere a mano, e Claude lo dice.
- **Istruzioni**: gli strumenti per leggere e scrivere le dashboard sono spiegati in un posto solo, per tutte le skill; tolto un rimando a una cartella di esempi che non c'era.
- **Prove**: da 7 a 17 controlli automatici prima di ogni rilascio. Ora coprono anche correzione, copia PDP, importazione, tracce, diagrammi E/R, mappe, database e le quattro pagine aperte in un browser.
- **Da fare**: niente, le pagine non cambiano.
- Prove superate.

## 0.16.23 — 18/12/2026

- **Tipologie di domanda tue**: puoi avere tipologie con il tuo nome, le tue regole e una domanda d'esempio, costruite su una tipologia del plugin (per esempio «Riordina la frase» su «Metti in ordine», «Writing» su «Teoria a risposta aperta»). In Moodle diventano domande come la tipologia di partenza. Per crearne una o cambiarla basta chiederlo a Claude in chat, anche partendo da una domanda già riuscita in un tuo quiz. Compaiono in cima al menù «Tipologia» della scaletta, e Claude le segue quando scrive le tracce.
- **Dashboard** (pagina 0.12.0), in «Personalizza», **Tipologie di domanda**: le tue tipologie, da nascondere, eliminare o passare a un collega come testo da incollare in chat; e le tipologie del plugin, da togliere dal menù se non le usi. Le domande che usano già una tipologia nascosta restano come sono.
- **Tracce** (pagina 1.3.1) e «Correzione verifiche» (pagina 1.8.3): solo il blocco comune della griglia di valutazione, che ora riconosce le tipologie del docente; nessun cambiamento visibile, non serve aggiornarle.
- **Da fare**: aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.22 — 18/12/2026

- **Dashboard** (pagina 0.11.0), **scaletta più ordinata**: in cima una testata con il titolo del quiz, il pulsante del prossimo passo (approva o esporta), «Modifica i dati» e un menù «Altro» con chat, copia del quiz, note e archiviazione; sotto, una riga con i numeri del quiz. Gli avvisi sono raggruppati in un solo riquadro, prima i problemi e poi le note, chiuse. «Punti e minuti per parte» è chiuso e dice quante parti sono fuori obiettivo. Nella tabella i menù sembrano testo finché non ci passi sopra, «Proposta» e «Non applicabile» non si vedono, le icone compaiono sulla riga sotto il mouse: restano evidenti «Da rivedere», «Non deciso» e la correzione a mano.
- **Da fare**: aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.21 — 18/12/2026

- **Dashboard** (pagina 0.10.1), **verifica teorica senza i livelli di Bloom**: la prima volta che prepari una verifica teorica, la pagina ti propone di dividere le domande per livello di Bloom (ricordare, comprendere, applicare…), con i punti di ogni livello. Ora puoi anche rispondere «Non uso i livelli di Bloom»: le domande e i punti li decidi quiz per quiz, e la pagina non controlla i livelli. Per dividerla in parti tue, crea un tuo tipo di quiz da una copia della verifica teorica. Si cambia quando vuoi in «Personalizza».
- **Da fare**: aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.20 — 18/12/2026

Tipi di quiz tuoi, regole che si cambiano dalla pagina, e una pagina adatta anche a chi non insegna informatica.

- **Dashboard** (pagina 0.10.0), **Personalizza**: l'ingranaggio in alto a destra, visibile in tutte le viste. Quello che scegli lì vale solo per te e resta quando il plugin si aggiorna.
- **I tuoi tipi di quiz**: puoi crearne con le tue parti, i tuoi punti, i tuoi tempi, i tipi di domanda ammessi e le regole scritte a parole tue. Compaiono nel menù di «Nuovo quiz», Claude li segue e la pagina controlla punti e tempi con i tuoi valori. Si parte da zero o dalla copia di un tipo del plugin, e si possono passare a un collega come testo da incollare.
- **Tipi del plugin nascosti**: quelli che non usi si tolgono dal menù, e si possono mostrare di nuovo. I quiz già fatti non cambiano.
- **Le regole principali**: la prima volta che usi un tipo di quiz la pagina ti mostra le regole del plugin che i docenti cambiano più spesso (parte base e avanzata, Safe Exam Browser, domande doppie, durata della lezione…): le tieni o le cambi, anche più avanti.
- **Gli avvisi seguono le tue preferenze**: se la tua parte base vale 80 punti, la pagina controlla 80.
- **Altre materie**: in «Che cosa insegni» scrivi la materia e, se non c'è programmazione, la pagina nasconde linguaggi, esercizi di codice e tipi di quiz di programmazione. Nelle risposte da scrivere Claude elenca tutte le forme giuste (forma contratta ed estesa, i due apostrofi).
- **Classi** dalla prima alla quinta; puoi scegliere di vedere solo le tue.
- **Non ancora**: le regole della correzione delle verifiche e i file audio.
- **Da fare**: aggiornare la pagina «Bozze dei quiz». Quiz e impostazioni restano.
- Prove superate.

## 0.16.19 — 17/12/2026

Ogni docente può cambiare le regole del plugin e salvare le sue preferenze.

- **Le tue preferenze**: dì in chat che cosa vuoi cambiare («d'ora in poi nelle mie verifiche la parte base vale 80 punti», «non raddoppiare le domande»). Claude salva la preferenza nella tua dashboard «Bozze dei quiz» e la applica a tutti i quiz successivi. Le altre regole restano quelle predefinite, e chi non cambia niente continua come prima. Si possono cambiare una settantina di regole, dai punti allo stile delle tracce: l'elenco è in `references/preferenze.md` di `progettazione-quiz`, la spiegazione nella guida, «Le tue preferenze».
- **Regole predefinite, non decisioni tue**: Claude non presenta più le regole del plugin come scelte che avresti fatto tu.
- **Regole che erano in sospeso, ora definite**: quanta teoria mettere in una verifica di dettaglio, come si fanno l'esercitazione pratica, la complessiva di ripasso e il ripasso teorico, che cosa sono gli esercizi complessivi.
- **Nomi dei quiz**: il nome predefinito è «3. HTML: file, percorsi e link» in classe e «Per casa - 3. HTML: …» per casa, senza emoji, anche per la teoria. Se preferisci un altro schema, dillo a Claude una volta.
- **HTML e CSS nelle esercitazioni**: gli esercizi brevi si fanno nell'editor dentro Moodle, da un sito di partenza e con l'anteprima, così gli studenti vedono l'effetto di ciò che scrivono; gli esercizi conclusivi restano su file. Dove l'editor non è installato non cambia niente.
- **Quiz sull'uso dell'IA**: regole nuove per le esercitazioni che insegnano a usare un assistente IA (lavoro per messaggi successivi, esercizi dalla schermata alla richiesta).
- **Non ancora**: la pagina non conosce le preferenze e può dare avvisi sui valori che hai cambiato; le preferenze sulla correzione delle verifiche arrivano con una prossima versione.
- **Da fare**: niente. Le pagine non cambiano, e i quiz già scritti restano come sono.
- Prove superate.

## 0.16.18 — 16/12/2026

Completa la 0.16.17.

- **Caricamento delle immagini da parte di Claude**: corretto il passaggio che registra nella dashboard le immagini appena caricate. Ora Claude non ricopia i dati a mano: l'abbinamento tra file e domanda si fa dall'impronta del file. Provato con 101 immagini di 19 quiz.
- **Da fare**: niente. La pagina «Bozze dei quiz» è la stessa della 0.16.17 (0.9.0).
- Prove superate.

## 0.16.17 — 16/12/2026

Nell'anteprima delle domande ora si vedono anche le immagini.

- **Dashboard** (pagina 0.9.0), **immagini nell'anteprima**: schermate, diagrammi e figure compaiono nel Dettaglio al loro posto, anche dentro la cornice «Visualizzazione nel browser». Con un clic si aprono a grandezza intera. Se un'immagine non è ancora nella pagina, al suo posto c'è un riquadro con il nome del file e la descrizione.
- **Caricarle**: quando prepara le immagini di un quiz, Claude le carica anche nella pagina. Puoi farlo anche tu: «Carica» nel riquadro dell'immagine che manca, «Sostituisci» nell'immagine ingrandita, oppure «Carica file» sopra l'elenco delle domande, che accetta più file insieme e li abbina per nome.
- **Gli originali restano nella cartella delle immagini del quiz**, ed è da lì che si genera il backup. Quando lo genera, Claude confronta i file e avvisa se nell'anteprima c'era una versione diversa, o se qualche immagine non l'avevi potuta vedere.
- **Senza la cartella collegata**, Claude può usare le immagini caricate nella pagina per generare il backup, e lo dice. Non vale per i file da scaricare (.zip, .html), che nella pagina non ci sono.
- Eliminando un quiz si eliminano anche le sue immagini dalla pagina (non dal computer).
- **Da fare**: aggiornare la pagina «Bozze dei quiz». La pagina ha bisogno di un permesso nuovo per conservare i file: lo aggiunge Claude durante l'aggiornamento. Per i quiz già scritti, chiedi a Claude di caricare le immagini, con la cartella collegata o i file allegati.
- Prove superate.

## 0.16.16 — 16/12/2026

Nella dashboard non si perde più il testo che stavi modificando, e due correzioni negli script.

- **Dashboard** (pagina 0.8.9), **modifiche non salvate**: se hai cambiato il testo di una domanda con «Modifica» e passi a un'altra domanda, a un'altra vista o a un altro quiz, la approvi o le cambi stato, la pagina ti chiede che cosa fare: «Salva e continua», «Scarta le modifiche» o «Resta qui». Prima il testo si perdeva senza avviso. Se non hai cambiato niente, non chiede niente.
- **Codice CSS colorato**: una proprietà a cui mancano i due punti (`color brown;`) ora ha lo stesso colore delle altre. Prima era l'unica senza colore, e in una domanda «trova l'errore» svelava la risposta. Le domande già importate in Moodle restano come sono: per correggerle va cambiato il testo in Moodle o rigenerato il quiz.
- **Importazione da un backup di Moodle**: il sito di partenza degli esercizi con l'editor ora si importa; prima andava perso. Anche nel confronto tra un quiz della dashboard e il suo backup, queste domande non risultano più diverse quando sono uguali.
- **Da fare**: aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.15 — 15/12/2026

In una verifica con l'editor del sito si può dare una parte già pronta, per esempio l'HTML in una verifica di CSS.

- **Sito di partenza anche nelle verifiche, se lo decidi tu**: di norma nelle verifiche gli studenti partono da un sito vuoto, e resta così. Quando vuoi valutare solo una parte del lavoro, dillo a Claude: nella domanda mette il sito già pronto, e gli studenti aggiungono il resto (per esempio foglio di stile, classi, id). Chi non ha il sito del passo precedente da incollare trova comunque nell'editor le pagine da cui lavorare.
- **Dashboard** (pagina 0.8.8): non segnala più come errore il sito di partenza di una verifica, quando è una tua scelta.
- **Da fare**: aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.14 — 15/12/2026

Le risposte di una domanda si cambiano con un clic dalla dashboard, e i distrattori delle verifiche sono più vicini al vero.

- **Dashboard** (pagina 0.8.7), **cambiare una risposta**: nella vista Dettaglio fai clic su un menù a tendina o su un campo da completare e si apre una finestrella con tutte le risposte possibili e i loro feedback. La matita accanto a ogni risposta ne cambia il testo, senza toccare la sintassi delle Cloze. La matita c'è anche accanto alle opzioni delle domande a risposta multipla. Se più menù hanno le stesse risposte, puoi cambiarle in tutti insieme.
- **Feedback adeguati da Claude**: dopo una modifica la domanda mostra che cosa hai cambiato e il pulsante «Copia il messaggio per Claude». Incollalo in chat: Claude controlla le risposte nuove, adegua feedback, correzione e note interne, e segna la domanda «da rivedere». Finché non lo fa, un avviso ricorda che i feedback sono quelli di prima.
- **Distrattori delle verifiche** (solo verifiche con voto, di programmazione e teoriche): le risposte sbagliate contengono una parte giusta più un errore, parlano tutte della stessa questione, riprendono equivoci reali degli studenti e non si scartano da sole per un «solo» o un «sempre». Di ogni distrattore Claude controlla che si possa dire in una frase perché è sbagliato. Nelle esercitazioni e nei ripassi non cambia niente: le domande restano più facili.
- **Da fare**: aggiornare la pagina «Bozze dei quiz». I quiz già scritti restano come sono.
- Prove superate.

## 0.16.13 — 13/12/2026

Nelle tracce di progettazione, griglia, copia PDP e consegna seguono quello che la traccia chiede davvero di consegnare.

- **Griglia**: se la traccia non chiede la documentazione, la sua riga sparisce; se chiede la definizione SQL delle tabelle, c'è la riga «Definizione SQL delle tabelle», con descrittori suoi. I 10 punti della documentazione si spostano da soli: documentazione e definizione SQL valgono 5 e 5; con la sola definizione SQL i 10 punti vanno a lei; senza nessuna delle due vanno al modello relazionale. Nella vista «Uscite» i pesi si cambiano come prima, anche quello della definizione SQL.
- **Consegna** (pagina «Tracce di progettazione» 1.3.0): nella scheda della traccia, per la definizione SQL scegli «di alcune tabelle» o «di tutte le tabelle». Ogni voce di «Presentare» può avere una frase tua (per esempio «Definizione in SQL delle tabelle Turni e Raccolte»); se la lasci vuota resta la frase solita.
- **Copia PDP**: il promemoria delle colonne della documentazione compare solo se la traccia chiede la documentazione. Nella vista «Uscite» si propone la riduzione anche per la definizione SQL («definire in SQL solo due tabelle, di cui almeno una con una chiave esterna»).
- **Attenzione**: le tracce che chiedono sia la documentazione sia la definizione SQL (per esempio quella delle biblioteche e il preset Esame) ora hanno nella griglia 5 punti alla documentazione e 5 alla definizione SQL, invece di 10 alla sola documentazione. Se una di queste griglie è già stata data agli studenti, rimetti i pesi di prima nella vista «Uscite».
- **Da fare**: aggiornare la pagina «Tracce di progettazione». Anche «Bozze dei quiz» (0.8.6) e «Correzione verifiche» (1.8.2) hanno una versione nuova, perché contengono il modulo comune delle griglie, ma per loro non cambia niente di visibile: aggiornale quando ti capita.
- Prove superate.

## 0.16.12 — 13/12/2026

Per una traccia di progettazione senza contesto indicato, Claude propone prima tre contesti e scrive la traccia solo dopo la tua scelta.

- **Scelta del contesto**: se nel modulo il contesto è vuoto e la richiesta non ne nomina uno, Claude non scrive subito la traccia. Propone tre contesti nuovi, diversi da quelli già usati. Per ognuno ci sono due righe sulla realtà e le indicazioni su dove stanno i costrutti richiesti e la difficoltà chiesta. Puoi sceglierne uno, chiedere altre proposte o scriverne uno tuo; solo dopo Claude scrive la traccia. In chat vale lo stesso: prima le proposte, poi la traccia.
- **Tracce** (pagina «Tracce di progettazione» 1.2.0): nuovo stato «Scegli il contesto». Nella scheda compaiono le tre proposte, ognuna con «Scegli questo», il campo «Proponi un altro contesto» e il pulsante «Chiedi altre proposte». Dopo la scelta si apre una nuova sessione che scrive la traccia. Se preferisci, rispondi nella chat in cui Claude ha fatto le proposte, e la traccia si scrive lì.
- **Da fare**: aggiornare la pagina «Tracce di progettazione».
- Prove superate.

## 0.16.11 — 11/12/2026

Le soluzioni delle tracce di progettazione sono scritte e provate in MySQL, e quando la traccia chiede la definizione SQL delle tabelle la soluzione ha anche i CREATE TABLE.

- **Dialetto MySQL** (in classe si usa MySQL): le query delle tracce e delle soluzioni si scrivono per MySQL 8 e Claude le prova su MySQL, non più solo su SQLite, che accetta cose che MySQL rifiuta.
- **CREATE TABLE nella soluzione** (pagina «Tracce di progettazione» 1.1.4): se la traccia chiede la definizione SQL delle tabelle, la soluzione ha la sezione «Definizione delle tabelle in SQL», tra lo schema relazionale e le query. Ci sono tutte le tabelle, con chiavi primarie ed esterne, NOT NULL e i CHECK dei vincoli della documentazione (valori ammessi, valori positivi, date). Claude le prova su MySQL anche con righe che devono essere respinte. La sezione compare nella scheda, nel Word e nell'HTML della soluzione; nel Word ogni tabella è un blocco a sé, così il codice non resta staccato dal titolo.
- **Da fare**: aggiornare la pagina «Tracce di progettazione».
- Prove superate.

## 0.16.10 — 11/12/2026

Le tracce già scritte si possono aggiungere alla dashboard «Tracce di progettazione» chiedendo in chat.

- **Importare una traccia** (pagina «Tracce di progettazione» 1.1.3): una verifica passata (Word, PDF, testo incollato) o una traccia risolta in chat si mette nella dashboard chiedendo a Claude «importa questa traccia nella dashboard». Claude chiede classe, data, uso e stato, divide il testo nei blocchi della traccia senza riscriverlo, ricostruisce il modello se manca, prova le query, scrive le note per il docente e genera la soluzione. Non serve nessun pulsante né attività programmata. La traccia importata è come le altre: scheda, Word, Word PDP, HTML per Moodle, griglia. Le query con sottopunti (3b, 3c) diventano query numerate a parte. Sotto l'elenco delle tracce una frase lo ricorda.
- **Soluzione nella dashboard più regolare**: ipotesi, documentazione, schema e query della soluzione ora li compone sempre lo stesso script, sia per «Genera la soluzione» sia per le tracce importate.
- **Da fare**: aggiornare la pagina «Tracce di progettazione».
- Prove superate.

## 0.16.9 — 11/12/2026

La griglia di valutazione incollata in Moodle mostra il livello raggiunto, e i testi da leggere per intero vanno a capo da soli.

- **Livello raggiunto visibile in Moodle** (pagine «Correzione verifiche» 1.8.1, «Bozze dei quiz» 0.8.5, «Tracce di progettazione» 1.1.2): incollando la griglia compilata nel commento, l'editor di Moodle toglieva sfondi e bordi, e la casella del livello raggiunto non si distingueva più. Ora quella casella comincia con ✔ e ha la descrizione in grassetto, che restano sempre; sfondi e bordi sono scritti anche in una forma che Moodle conserva. Provato in Moodle. I feedback già incollati restano come sono: per avere il ✔ vanno copiati di nuovo.
- **Testo da leggere per intero** (un prompt da analizzare, un messaggio da commentare): nella traccia si scrive in un blocco ```` ```testo ````. In Moodle diventa il solito riquadro scuro, senza colori, che va a capo da solo invece di mostrare la barra di scorrimento orizzontale. I campi Cloze dentro il riquadro restano come sono. Nella dashboard l'anteprima va a capo allo stesso modo.
- **Da fare**: aggiornare le pagine «Correzione verifiche», «Bozze dei quiz» e «Tracce di progettazione».
- Prove superate.

## 0.16.8 — 10/12/2026

I controlli delle domande CodeRunner si vedono sempre con «Mostra sempre», anche quando sono nascosti durante la prova. Nell'editor del sito la chiusura dei tag è attiva di norma, e ogni docente sceglie i suoi aiuti.

- **Aiuti dell'editor scelti dal docente** (dashboard «Bozze dei quiz», pagina 0.8.4): nel pannello «Impostazioni» c'è il riquadro «Aiuti dell'editor del sito», con una scelta per le verifiche e una per le esercitazioni (chiusura dei tag, completamento, errori nel margine). Vale per le domande «Sito con l'editor» e «Sito PHP con l'editor» quando nella traccia non si sceglie altro, e si salva subito. Finché non scegli è attiva la **chiusura dei tag**, anche nelle verifiche (prima il predefinito era «nessun aiuto»). Alla prima domanda con l'editor in una verifica, e alla prima in un'esercitazione, Claude ti chiede che cosa preferisci e salva la risposta.
- **Domande ripristinate da un backup**: tengono gli aiuti che avevano, anche «nessuno», e non prendono la preferenza.

- **Mostra feedback: «Mostra sempre»** in tutte le domande con i controlli (sito con l'editor ed esercizio con controllo), con il controllo visibile o nascosto e in ogni tipo di quiz, come già nelle domande JavaScript. Con il controllo nascosto il pulsante Verifica non c'è, quindi durante la prova lo studente non vede i controlli (provato in Moodle). Dopo la consegna li vede quando può aprire la revisione del tentativo, senza dover accendere il feedback specifico, che varrebbe per tutte le domande del quiz. Tu li vedi sempre in correzione.
- Prende il posto della regola della 0.16.7 («Impostato dal quiz» nelle verifiche). «Forza nascondi» non si usa più, perché nascondeva i controlli anche al docente.
- **Domande già in Moodle**: quelle generate prima restano come sono. Per una verifica già svolta, Claude spiega come cambiare l'impostazione sulle versioni usate.
- **Descrizione del prototipo «css_con_test»** aggiornata. Reimportarlo serve solo se vuoi vedere in Moodle la descrizione nuova: le domande non cambiano.
- **Da fare**: aggiornare la pagina «Bozze dei quiz».
- Prove superate. Nel quiz di prova cambiano tre domande, come previsto: quella con il controllo nascosto ha «Mostra sempre» invece di «Forza nascondi», e due siti con l'editor senza aiuti scelti hanno la chiusura dei tag.

## 0.16.7 — 10/12/2026

Nelle verifiche con il «Sito con l'editor» il docente vede di nuovo i controlli automatici in correzione; dalla dashboard delle correzioni si torna alla chat della correzione, e i commenti dicono più chiaramente dov'è l'errore.

- **Controlli nascosti solo agli studenti**: con il controllo nascosto, la domanda era impostata in Moodle con «Mostra feedback: Forza nascondi». Così la tabella dei controlli spariva per tutti, anche per il docente in revisione e in Valutazione manuale. Ora nelle verifiche il feedback è «Impostato dal quiz»: durante la prova gli studenti non vedono né il pulsante Verifica né i controlli (le impostazioni della verifica spengono già il feedback specifico), il docente li vede in correzione e alla restituzione li mostra agli studenti accendendo il «Feedback specifico» nelle opzioni di revisione del quiz, come per le altre domande CodeRunner. Vale anche per l'«Esercizio con controllo» con il controllo nascosto. Nelle esercitazioni il controllo nascosto resta «Forza nascondi». Provato in Moodle con un quiz di una domanda.
- **Verifiche già in Moodle**: le domande generate prima restano con «Forza nascondi». Cambiarle dall'interfaccia non serve per i tentativi già svolti, perché Moodle crea una nuova versione della domanda; per una verifica già fatta Claude spiega come cambiare l'impostazione sulle versioni usate.
- **Chat della correzione** (dashboard «Correzione verifiche», pagina 1.8.0): sotto il titolo di una verifica ci sono i link alle chat con Claude che ci hanno lavorato, dalla più recente, con la data e che cosa si è fatto. Così si continua nella stessa chat, come già succede con «Chat di questo quiz» nelle «Bozze dei quiz». Claude registra la chat ogni volta che scrive in una verifica; per le verifiche corrette prima, se gli chiedi la chat la cerca e la registra.
- **Commenti più chiari**: in ogni frase si capisce se si parla del codice dello studente o di come deve essere. Il codice dello studente si dice al passato («hai usato `name` diversi»), la forma richiesta con «deve», «va», «serve» («i pallini devono avere tutti `name="livello"`»), e meglio ancora le due cose insieme. Niente più frasi come «I pallini hanno tutti `name="livello"`», che sembrano descrivere il codice dello studente. Vale anche per il feedback complessivo.
- **Da fare**: aggiornare la pagina «Correzione verifiche».
- Prove superate.

## 0.16.6 — 26/11/2026

Le verifiche con il «Sito con l'editor» si correggono come le altre, anche quando il sito cresce di domanda in domanda.

- **La risposta si legge** (dashboard «Correzione verifiche», pagina 1.7.0): il sito non compare più come una riga di JSON, ma un file sotto l'altro. Nei passi dello stesso sito («Copia sito» e «Incolla sito») ogni file è segnato «nuovo», «modificato» o «tolto» rispetto alla domanda prima dello stesso studente, e i file uguali restano chiusi. Niente anteprima: il sito si vede già in Moodle, in Valutazione manuale.
- **Tag recuperati**: l'Excel «Risposte» toglie i tag anche dai siti (resta solo `<!DOCTYPE html>`), e prima Claude non se ne accorgeva. Ora lo segnala, e con la tabella incollata in «Importa da Moodle» il sito torna con tag, a capo e rientri. Provato sulla consegna vera di un'esercitazione.
- **Controlli**: l'esito dice quanti controlli sono superati, e Claude li vede tutti, non solo il primo che manca.
- **Passi dello stesso sito**: ogni domanda si valuta solo sulla parte nuova del suo passo, formattazione compresa. Un errore si conta solo nel passo in cui compare la prima volta: se resta nei passi dopo non si toglie di nuovo, e se lo studente lo corregge dopo il punteggio del passo prima non cambia.
- **Somiglianze**: il controllo confronta il codice delle pagine e non il JSON, e nei passi solo la parte nuova, così il codice incollato dal passo prima non conta tre volte. Il codice della soluzione e del sito di partenza non si segnala. Due risposte giuste e identiche (stessi testi inventati, stessa forma) ora si segnalano come «quasi uguali»: prima il punteggio pieno le nascondeva.
- **Da fare**: aggiornare la pagina «Correzione verifiche».
- Prove superate.

## 0.16.5 — 25/11/2026

Gli studenti che fanno la verifica dopo, nello stesso quiz, si aggiungono a una correzione già fatta.

- **Aggiungi studenti che hanno recuperato** (dashboard «Correzione verifiche», pagina 1.6.0): un riquadro nuovo in «Importa da Moodle». Dopo il recupero si scarica di nuovo l'Excel «Risposte» del quiz, completo o con i soli tentativi nuovi, e lo si trascina nel riquadro, anche con i nomi (restano nel browser). Chi è già nella verifica non viene toccato; i nuovi entrano come studenti della classe, non come PDP, con le righe da correggere. Se due studenti hanno le stesse iniziali, la pagina chiede se sono la stessa persona.
- **Ordine per cognome**: con l'Excel completo è esatto, come in Valutazione manuale. Con i soli tentativi nuovi lo studente va tra le sigle vicine; quando le prime lettere del cognome coincidono la pagina lo segnala e la posizione si cambia da un menù.
- **Elenco delle verifiche**: una verifica con studenti ancora senza punteggio mostra «N studenti da correggere».
- **Correzione**: con «correggi i nuovi» Claude corregge solo gli studenti aggiunti, con lo stesso metro usato per la classe, e senza toccare le altre righe. Poi rifà il controllo delle somiglianze.
- **Da fare**: aggiornare la pagina «Correzione verifiche».
- Prove superate.

## 0.16.4 — 25/11/2026

Le esercitazioni arrivano in Moodle con il completamento già impostato, e la dashboard delle correzioni riporta i punteggi cambiati in Moodle.

- **Completamento automatico**: nelle esercitazioni (impostazioni da esercitazione e da studio) il quiz ripristinato ha come criterio «Ricevere una valutazione» con «Ricevere una valutazione sufficiente», cioè la sufficienza del quiz (6 su 10). Le verifiche restano senza criteri di completamento. Il criterio vale solo nei corsi con il tracciamento del completamento attivo.
- **Importa valutazioni** (dashboard «Correzione verifiche», pagina 1.5.2): un riquadro nuovo in «Importa da Moodle». Dopo aver inserito i voti in Moodle si trascina l'export Valutazioni del quiz: dove il punteggio di Moodle è uguale alla correzione la riga diventa «inserita», dove è diverso la pagina prende il tuo punteggio e sulla scheda resta «Proposta di Claude: …». Le colonne si abbinano da sole alle domande (anche nella copia PDP, che ha una domanda in più all'inizio) e l'abbinamento si corregge dalla tabella. I nomi restano nel browser. I commenti non sono nell'export.
- **Copie PDP**: nella riduzione resta almeno una domanda per argomento, magari la più guidata, così nessun argomento resta senza valutazione.
- **Correzione delle verifiche di HTML**: `lang="it"` non è richiesto; la formattazione del codice (rientri, una riga per elemento, niente righe vuote in mezzo) vale 2 punti su 15, quindi un codice giusto ma disordinato vale 13.
- **Da fare**: aggiornare la pagina «Correzione verifiche» (chi l'ha già alla 1.5.2 non deve fare niente).
- Prove superate.

## 0.16.3 — 24/11/2026

Nelle esercitazioni un sito con l'editor può partire da un sito già pronto.

- **Sito di partenza** (sito con l'editor e sito PHP con l'editor, solo nelle esercitazioni): nella riga, con le stesse sezioni della soluzione precedute da `partenza` (`=== partenza file index.html`, `=== partenza cartella immagini`, `=== partenza immagine immagini/logo.png`). Diventa il preload della domanda: alla prima apertura lo studente trova il sito nell'editor. Serve per far ripartire tutti dallo stesso sito, per esempio quello della lezione prima. La generazione si ferma se il sito di partenza supera già tutti i controlli, e lo rifiuta nelle verifiche, dove resta la regola del sito vuoto.
- **Pulsante di ripristino** (interfaccia `html_sito` 0.12.1): il pulsante di CodeRunner che riporta la risposta all'inizio ora rimette davvero il sito di partenza. Prima l'editor ripartiva dalla copia di sicurezza nel browser, cioè dal lavoro dello studente. La copia di sicurezza resta per la pagina riaperta dopo che il PC si è spento.
- **Dashboard** (pagina 0.8.3): il sito di partenza nel dettaglio della riga, sotto la soluzione, e i suoi controlli negli avvisi.
- **Da fare in Moodle**: reinstallare l'interfaccia con `installa.sh` e svuotare le cache. Aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.2 — 22/11/2026

L'editor del sito diventa un piccolo ambiente di lavoro: traccia sempre a portata, anteprima che si comporta come un browser, pagine PHP eseguite anche nell'anteprima.

- **Tre blocchi** (interfaccia `html_sito` 0.12.0): **Traccia** (una copia del testo della domanda, letta dalla pagina del quiz: non si scrive due volte e non finisce nella risposta), **Editor** (barra dei file, elenco, codice) e **Anteprima del browser**, ognuno con la sua intestazione. Traccia e anteprima si chiudono a scomparsa e si allargano trascinando il bordo; la scelta resta nel browser per tutte le domande. Nelle domande strette editor e anteprima vanno uno sopra l'altro. Il pannello della traccia si toglie con `traccia: no` nella riga.
- **L'anteprima è un browser**: non segue più il file aperto nell'editor. Una pagina si apre con «▶ Apri nel browser» sopra il codice (o Ctrl+Invio), con i link e i moduli, oppure scrivendo l'indirizzo nella barra (`pagine/libri.php?genere=Giallo` e Invio). Così aprire una pagina PHP per modificarla non la esegue. Le pagine HTML si aggiornano da sole mentre si scrive.
- **Pagine PHP eseguite nell'anteprima** (opzione `anteprima_php: sì` del sito PHP con l'editor): l'anteprima manda il sito a Jobe con il servizio web di CodeRunner e mostra quello che la pagina stampa, errori di PHP compresi, come XAMPP; con il database, le pagine usano mysqli e lo stato resta tra una pagina e l'altra (🗄 riparte dai dati iniziali). Il PHP è lo stesso del controllo, quindi anteprima e Verifica danno lo stesso risultato. La valutazione non cambia.
- **Messaggi**: l'editor nomina il pulsante «Verifica», come in Moodle.
- **Dashboard** (pagina 0.8.2): le opzioni `anteprima_php` e `traccia` nel sito con l'editor.
- **Da fare in Moodle**: reinstallare l'interfaccia con `installa.sh` (ci sono tre parametri nuovi) e svuotare le cache. Per `anteprima_php`, una volta: Amministrazione del sito → Plugin → Tipi di domanda → CodeRunner, «Sandbox web-service settings», spuntare «Enable sandbox web service» (il limite di pagine eseguite per studente all'ora è «Max hourly rate of submissions», 200 di default). Il prototipo `php_sito` non cambia. Aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.16.1 — 22/11/2026

Le pagine del sito PHP possono usare il database con mysqli.

- **Sito PHP con il database** (sito con l'editor e consegna .zip): con `database: nome` nella riga (un database del quiz) le pagine PHP usano mysqli, con la stessa simulazione delle domande `pagina_php`: le query si eseguono davvero su SQLite, con gli stessi messaggi di errore. Il database è allegato alla domanda, e in fondo al testo compare il riquadro «N.B. questa è una simulazione».
- **Lo stato del database**: ogni controllo riparte dai dati originali; dentro lo stesso controllo le richieste si sommano, così si prova il percorso completo (il modulo che inserisce, poi l'elenco che mostra la riga nuova). Lo studente e la soluzione hanno ciascuno la sua copia.
- **Controllo nuovo** `stessa_tabella("SELECT …")`: dopo un invio confronta la tabella dello studente con quella della soluzione, come guardare phpMyAdmin.
- **Credenziali**: utente `root` e password vuota sempre controllati; il nome del database solo nelle verifiche (con il controllo tollerante è libero, perché con XAMPP lo studente può averlo chiamato in un altro modo).
- **Un solo esito per controllo**: un controllo che ne contiene più d'uno (l'invio e poi la tabella) mostra un solo «OK» o l'elenco dei problemi.
- **Dashboard** (pagina 0.8.1): l'opzione `database` nel sito PHP e nella consegna PHP, con il controllo che il database esista nel quiz.
- **Da fare in Moodle**: nel prototipo `php_sito` sostituire il Template con quello di `prototipo-php-sito.xml` (senza reimportarlo). Il prototipo `php_mysqli_sqlite` non cambia. Aggiornare la pagina «Bozze dei quiz».
- **Domande generate**: nel quiz di prova una riga nuova, un sito PHP con il database.
- Prove superate.

## 0.16.0 — 22/11/2026

Siti con pagine PHP che girano davvero: gli studenti scrivono la pagina con il modulo e la pagina PHP che riceve i dati, e i controlli le eseguono.

- **Sito PHP con l'editor** (`sito_php`, prototipo nuovo `php_sito`): lo stesso editor del sito, con pagine HTML e PHP. Premendo Verifica il prototipo esegue davvero le pagine PHP su Jobe, con i dati in `$_GET` e `$_POST`, e confronta quello che stampano con la soluzione; errori e avvisi di PHP si vedono con la pagina e la riga. Nei test: `invia` (compila e invia il modulo dello studente), `stessa_uscita`, `php_senza_errori`, `modulo`, `usa_uscita`. Per ora senza database, sessioni e reindirizzamenti.
- **Consegna PHP (.zip)** (`consegna_php`), solo nelle esercitazioni: lo studente fa il sito con XAMPP e carica la cartella compressa; gli stessi controlli del sito PHP, senza editor. Dopo la consegna il feedback mostra una soluzione, file per file. Si può anche importare lo .zip nell'editor del sito PHP, con `file_pc: sì`.
- **Controllo tollerante** (`tollerante: sì`, predefinito nelle esercitazioni, spento nelle verifiche): le pagine si trovano anche con altri nomi, seguendo il modulo e i link dello studente; i campi del modulo si abbinano per nome, etichetta o posizione, e ai test arrivano i dati con i nomi dello studente; con `cerca=["Mario", "Junior"]` si controlla solo che la pagina mostri quei dati, e le frasi sono libere. Così gli studenti non perdono tempo a ricopiare esattamente nomi e frasi.
- **Editor del sito** (interfaccia `html_sito` 0.9.1): nell'anteprima i moduli si possono inviare (il browser controlla i campi obbligatori e mostra i dati che arrivano alla pagina; le pagine PHP le esegue Verifica); colori del PHP nell'editor; sopra l'anteprima una scheda con il titolo della pagina (`<title>`), in grigio il nome del file se il titolo manca; «Importa» accetta anche i file `.php`.
- **Dashboard** (pagina 0.8.0): le due tipologie nuove nel catalogo, con anteprima, controlli sulla riga e aiuto di «Soluzione e test».
- **Correzione delle verifiche**: le risposte del sito PHP con l'editor si rieseguono con i controlli. Le consegne .zip no, perché lo .zip non è nell'export di Moodle.
- **Importazione dei backup**: le domande dei due tipi tornano righe della dashboard, con le opzioni.
- **Da fare in Moodle**: reinstallare l'interfaccia con `installa.sh` e svuotare le cache; importare una volta il prototipo `prototipo-php-sito.xml` (skill `materiali-moodle`, `assets/`), che ha un nome nuovo. Chi l'ha già importato in prova aggiorna il Template in quello che c'è, senza reimportarlo. `html_con_file` e `css_con_test` non vanno toccati. Aggiornare la pagina «Bozze dei quiz».
- **Domande generate**: nel quiz di prova due righe nuove, un sito PHP con l'editor e una consegna PHP.
- Prove superate.

## 0.15.1 — 19/11/2026

Nel sito con l'editor si può ripartire dal sito di un'altra domanda (esercizi a passi) e, nelle esercitazioni, lavorare con i file del computer.

- **Copia sito e Incolla sito** (interfaccia `html_sito` 0.8.0): due pulsanti nuovi nell'editor. «Copia sito» copia file, cartelle e immagini; «Incolla sito», in un'altra domanda dello stesso quiz, mette lì il sito copiato (chiede conferma se l'editor non è vuoto). Gli appunti valgono solo nello stesso tentativo: il sito di uno studente non si incolla nel tentativo di un altro, anche sullo stesso computer. Servono agli esercizi in cui lo stesso sito cresce di domanda in domanda (come HTML7).
- **File del computer** (opzione `file_pc: sì` della riga, mai nelle verifiche): «Scarica .zip» scarica tutto il sito in uno .zip; «Importa» aggiunge nella cartella selezionata file sciolti (.html, .css, .js, immagini) o il contenuto di uno .zip, anche fatto con «Comprimi» di Windows (se tutto sta in una cartella, la cartella si toglie; i nomi si sistemano in minuscolo, senza spazi né accenti, e la finestra dice quali; i file che ci sono già si sostituiscono solo dopo conferma); «+ Immagine» carica anche immagini dal computer. Prende il posto di `carica_immagini`, che resta valido per le domande già fatte.
- **Dashboard** (pagina 0.7.1): l'opzione `file_pc` nei controlli e nell'aiuto di «Soluzione e test» del sito con l'editor.
- **Tracce**: in `tracce-html.md` la regola degli esercizi a passi con l'editor, e il limite dell'anteprima: il pulsante di un modulo non invia i dati, quindi le tracce fanno provare etichette e menù.
- **Correzione delle istruzioni della 0.15.0**: il prototipo `html_con_file` non si reimporta (due prototipi con lo stesso nome mandano in errore CodeRunner): si aggiorna quello che c'è, sostituendo il Template e il testo della domanda con quelli di `prototipo-html-con-file.xml`.
- **Da fare in Moodle**: reinstallare l'interfaccia con `installa.sh` (skill `materiali-moodle`, `assets/interfaccia-html-sito`) e svuotare le cache. Il prototipo non cambia. Aggiornare la pagina «Bozze dei quiz».
- Prove superate.

## 0.15.0 — 19/11/2026

Una tipologia nuova per l'HTML: il **sito con l'editor**, scritto dagli studenti dentro Moodle, pensato per le verifiche con Safe Exam Browser. Tolte le tipologie e i prototipi che non servono più.

- **Sito con l'editor** (`sito_html`): al posto della casella di risposta lo studente ha un editor del sito, con l'albero di file e cartelle, il codice colorato (Ace, lo stesso di CodeRunner) e l'anteprima delle pagine, link compresi. Può creare, rinominare, spostare (anche trascinando) ed eliminare file e cartelle, e inserire nel sito le immagini fornite con la domanda. Non usa i file del PC, quindi va bene con Safe Exam Browser. Il lavoro si salva da solo nella risposta, con una copia di sicurezza nel browser se la pagina si chiude. I controlli sono quelli della consegna con controllo automatico (struttura, tag, link, CSS…), e i punti si dividono in proporzione ai pesi.
- **Quando si usa**: nelle verifiche sempre, con i controlli nascosti (il punteggio si calcola alla consegna; per una domanda si possono rendere visibili con «controllo: visibile»). Nelle esercitazioni resta la consegna della cartella dal PC, perché gli studenti lavorino con i file; il sito con l'editor solo quando lo chiedi, per esempio per prepararsi alla verifica. Gli aiuti dell'editor (chiusura automatica dei tag, completamento, segnalazione degli errori) si scelgono domanda per domanda: senza indicazioni sono spenti.
- **Tolte**: le tipologie «Esercizio HTML» e «Esercizio CSS» (senza test, a correzione manuale), con il campo «Esercizi HTML» del quiz e i prototipi `php_con_test` e `css`; il prototipo PHP `php_mysqli_mock` (mappa delle query): le domande PHP si fanno solo con `php_mysqli_sqlite`. Le domande già in Moodle che li usano restano e funzionano: **non cancellare i vecchi prototipi** finché ci sono quiz che li usano. Importando un backup vecchio, gli esercizi HTML e CSS senza test diventano «Esercizio con controllo», segnati da rivedere: si completano con i controlli o si trasformano in «Sito con l'editor».
- **Correzione delle verifiche**: le risposte del sito con l'editor si rieseguono con i controlli; nei file di lettura il sito si legge file per file. L'export Excel toglie i tag anche qui: queste risposte vanno sempre importate da Moodle (la tabella Risposte copiata dal browser), e Claude lo segnala.
- **Importazione dei backup**: le domande del sito con l'editor tornano righe della dashboard con file, cartelle, immagini e opzioni.
- **Dashboard** (pagina 0.7.0): la tipologia nuova nel catalogo, con l'anteprima di quello che vede lo studente, la soluzione file per file, i controlli e le verifiche sulla riga; tolti «Esercizio HTML», «Esercizio CSS» e il campo «Esercizi HTML».
- **Da fare in Moodle** (una volta, da amministratore): installare l'interfaccia `html_sito` con lo script `installa.sh` (skill `materiali-moodle`, cartella `assets/interfaccia-html-sito`; chiedi a Claude «installa l'interfaccia del sito con l'editor» per i passi), poi svuotare le cache. **Aggiornare il prototipo `html_con_file`**: è cambiato il template (legge anche il sito dell'editor), da reimportare con `prototipo-html-con-file.xml`; le consegne con controllo automatico funzionano come prima.
- **Domande generate**: nel quiz di prova le due righe «Esercizio HTML» ed «Esercizio CSS» sono diventate due «Sito con l'editor» (una con i controlli visibili, una nascosti con gli aiuti).
- Prove superate.

## 0.14.3 — 16/11/2026

Nelle esercitazioni con spiegazione le domande dopo ogni pagina salgono di livello, e la prima può chiedere di ricordare.

- **Domande in ordine di livello** (esercitazioni con spiegazione, anche solo teoria, e complessive di ripasso): dopo ogni pagina le domande seguono la tassonomia (ricordare, comprendere, applicare, analizzare) e il livello non scende mai. Non servono tutti i livelli in ogni blocco.
- **La domanda di ricordare**: di norma una per pagina (due se la pagina ha due concetti fondanti), subito sotto la spiegazione, per far leggere davvero il testo: rimettere in ordine delle fasi, completare le frasi chiave, vero/falso sulla pagina. Claude la propone sulle pagine lunghe o con sequenze e definizioni, non su quelle brevi; non è obbligatoria e nella scaletta scrive perché l'ha messa, così la togli o la aggiungi tu. Nelle esercitazioni di programmazione spesso questo ruolo lo fa già il completamento dopo la pagina.
- **Che cosa resta vietato**: la frase copiata dalla pagina da dichiarare vera e l'abbinamento che si risolve perché due parole stanno vicine nel testo. Questa regola prende il posto del vecchio criterio «chiedere di capire, non di riconoscere».
- **Punti**: ogni domanda di ricordare vale di norma 5 punti, divisi tra i suoi campi, anche se il totale supera 100 (le esercitazioni non sono valutate; Moodle riporta il voto in decimi).
- **Nome dei quiz di teoria**: le esercitazioni prevalentemente di teoria si chiamano «TEORIA - Capitolo N. titolo»; lo schema «In classe🛠️ - N.» resta per quelle pratiche.
- **Dashboard** (pagina 0.6.5): nelle esercitazioni con spiegazione un totale oltre 100 punti non è più un errore ma un'informazione; nella spiegazione solo teoria una Cloze da 5 punti con più campi (la domanda di ricordare) non dà più l'avviso «ogni campo vale 5 punti».
- Prove superate.

## 0.14.2 — 12/11/2026

Dalla dashboard si ritrova la chat in cui un quiz è stato fatto.

- **Dashboard** (pagina 0.6.4): nella scheda del quiz, sotto «Avanzamento», l'elenco **«Chat di questo quiz»**: un link per ogni conversazione con Claude che ha lavorato su quel quiz, con la data e che cosa è stato fatto (scaletta, tracce, una revisione, il backup), dalla più recente. Il link apre la chat in una nuova scheda.
- **Chi lo scrive**: Claude, ogni volta che in una conversazione scrive in un quiz. Vale anche per le sessioni avviate da «Inizia» ed «Esporta» (il testo nuovo dell'attività programmata è in `installazione.md`).
- **Limiti**: i quiz fatti prima di questa versione non hanno link; e se una conversazione non conosce il proprio indirizzo, Claude non registra niente invece di inventarlo.
- Prove superate.

## 0.14.1 — 12/11/2026

Generare il backup anche nelle chat in cui Claude non riesce a salvare la dashboard su file.

- **Dashboard** (pagina 0.6.3): nel riquadro «Avanzamento» del quiz, quando ci sono le tracce, i pulsanti **«Scarica il quiz»** e **«Copia il quiz»**. Il primo scarica un file solo (`<id>.quiz.json`) con il quiz, tutte le righe e le impostazioni che servono a generare (depositi, Safe Exam Browser, domanda delle note, PDP). Lo alleghi in chat, oppure lo metti nella cartella collegata, e Claude genera il backup da lì. «Copia il quiz» serve se lo scaricamento non parte. Per scaricare, la pagina ha bisogno di una capacità in più (`downloads`): Claude la dichiara quando aggiorna la pagina, e al momento del salvataggio compare una conferma.
- **Perché**: in alcune chat Claude legge la dashboard ma non può salvarla su file, e fin qui doveva ricopiare le righe a mano, con il rischio che il backup non fosse identico alla dashboard. Ora in quel caso chiede il file e non ricopia più niente.
- **Generatore**: `genera_quiz.py` accetta direttamente il file scaricato al posto della cartella di esportazione. Il risultato è lo stesso: provato sui due quiz di prova, l'XML è identico byte per byte. Se il file ha più di un'ora, lo script avvisa di chiederne uno nuovo.
- **«Esporta» dalla pagina**: se la sessione avviata non può salvare la dashboard su file, si ferma e scrive nell'esito che serve il file scaricato, invece di arrangiarsi. Il testo nuovo dell'attività programmata è in `installazione.md`.
- **Il nome dei quiz delle esercitazioni** («In classe🛠️ - N. argomento: titolo», «Per casa🏠 - N. …»): la regola dell'11/11 non era arrivata nel plugin, ora è nel preset delle esercitazioni.
- Prove superate.

## 0.14.0 — 11/11/2026

Chiude il lavoro di riordino delle skill cominciato con la 0.13.5. Il plugin riordinato è stato provato su tre quiz veri, uno per tipo, dalla scaletta al ripristino in Moodle: uno studio con domande (quinta, «Il mondo dei dati»), una verifica SQL (quinta, JOIN e aggregazione) e un'esercitazione (quarta, introduzione a CSS). In questa versione entrano le regole nate da quelle prove.

- **La ripetizione nelle esercitazioni**: le domande di comprensione che chiedono di eseguire un procedimento (classificare, leggere il codice, riconoscere un errore, prevedere un risultato) si fanno due volte sulla stessa pagina del quiz, la seconda su un caso nuovo con una risposta diversa; le domande su un principio restano singole. Gli esercizi brevi svolti in Moodle si fanno due volte, prima con lo strumento suggerito e poi con il solo obiettivo; le consegne di file una volta sola. L'esercizio finale ha un doppio per casa, in un quiz separato con il titolo che lo dice, e la soluzione si vede nella revisione dopo la consegna.
- **Alternative A, B, C non mescolate**: nelle risposte multiple in cui le opzioni rimandano ai codici della traccia («Il codice A», «La regola B»…), Moodle non mescola più le risposte e non le numera, così restano nell'ordine dei codici.
- **Cornice «Visualizzazione nel browser» solo per le pagine web**: figure del libro e schemi che spiegano un concetto si mettono nel testo come immagini semplici. Nelle pagine di teoria immagini e schemi sono consigliati.
- **Risultato di una pagina con il CSS**: nelle domande si mostra con lo stile in linea, perché un `<style>` nel testo cambierebbe tutta la pagina del quiz.
- **Database didattici**: se la pubblicazione rifiuta i file `.sql` e `.py`, si pubblicano con `.txt` in più nel nome, e la pagina «Database didattici» li legge lo stesso.
- **Verifiche, debug con motivazione**: lo schema «che cosa succede, perché, correzione» sta nella traccia; le istruzioni non promettono più che compaia già nella casella di risposta.
- Prove superate. In Moodle non c'è niente da reimportare.

## 0.13.12 — 11/11/2026

Il CSS con il controllo automatico, e i file da scaricare dentro le domande. Serve alla prima esercitazione di CSS.

- **Esercizio con controllo** (`esercizio_controllo`), tipologia nuova: lo studente scrive nella casella di risposta una regola CSS, oppure codice HTML con lo stile in linea o il `<style>`. Premendo **Verifica** vede, controllo per controllo, se il codice è scritto bene e se c'è quello che la traccia chiede, con il numero di riga (per esempio «regola «p» (riga 2): manca il ; dopo «color: blue»»). Domanda per domanda il controllo è **visibile** (lo studente corregge e riprova) o **nascosto** (niente Verifica: il punteggio si calcola alla consegna, come in una verifica). Il codice di partenza nella casella serve per gli esercizi di correzione di una regola sbagliata. Prima di creare la domanda, il plugin controlla che la soluzione superi tutti i controlli.
- **Controlli nuovi** per la consegna con controllo automatico e per l'esercizio con controllo: `stile_interno()`, `stile_interno_senza_errori()` e `stile_interno_regola(...)` per il `<style>` nella pagina, `in_linea(...)` e `in_linea_senza_errori()` per l'attributo `style`. I controlli che c'erano restano uguali, quindi le domande già fatte non cambiano voto.
- **File da scaricare**: nel testo di una domanda o di una pagina, `[testo](sito-scuola.zip)` diventa un link che scarica il file allegato alla domanda (una pagina `.html` da modificare, la cartella di un sito in `.zip`). Il file sta nella cartella delle immagini del quiz e finisce nel backup come le immagini.
- **Dashboard** (pagina 0.6.2): la tipologia nuova nel catalogo, nel dettaglio (casella, controlli e pesi, controllo visibile o nascosto) e negli avvisi; i link ai file da scaricare nell'anteprima.
- **Prototipi da importare in Moodle** (Banca delle domande → Importa, formato Moodle XML, nella categoria dei prototipi): `css_con_test` (file `prototipo-css-con-test.xml`, nuovo) e di nuovo `html_con_file` (file `prototipo-html-con-file.xml`), che ha i controlli nuovi.
- Nella descrizione del prototipo `html_con_file` e in `tracce-consegna.md` la tabella dei controlli mostrava vuoti i tag (`<link>`, `<style>`, `<script>`): ora si vedono.
- Prove superate; il quiz di prova ha una domanda in più, per la tipologia nuova.

## 0.13.11 — 11/11/2026

Una tipologia nuova per le consegne di file nelle esercitazioni, e l'esportazione che consegna solo il backup.

- **Consegna con controllo automatico** (`consegna_auto`): lo studente carica una pagina `.html` o la cartella del sito in `.zip`, preme **Controlla** e vede, controllo per controllo, che cosa c'è e che cosa manca (cartelle `css`, `img`, `js`, nomi dei file, link e immagini che portano a file esistenti, foglio di stile collegato e scritto bene, script senza errori, tag e attributi richiesti). Può correggere e ricaricare quante volte vuole. Il nome del file è scritto in grassetto sotto la traccia e Moodle accetta solo quello. Il messaggio dice chiaramente che il controllo verifica la consegna, non che il lavoro sia corretto. Provata in Moodle sull'esercitazione HTML3 (file, percorsi e link).
- **Nelle esercitazioni** ogni consegna di file usa questa tipologia; la «Consegna di un file» a correzione manuale resta per le verifiche. Gli esercizi HTML e CSS nella casella di risposta restano per gli esercizi brevi.
- **Le domande aperte a parole nelle esercitazioni valgono 0 punti**, così il voto arriva subito alla consegna e non resta in sospeso finché non correggi a mano. Il voto attesta che l'esercitazione è stata consegnata, non che sia corretta.
- **Dashboard** (pagina 0.6.1): la tipologia nuova nel catalogo, nel dettaglio (che cosa vede lo studente, controlli e pesi) e negli avvisi: avvisa se in un'esercitazione una domanda aperta ha punti, se un controllo ha peso 0 (in Moodle darebbe l'errore «Division by zero») o se il nome del file non va bene.
- **Prototipo da importare una volta**: in Moodle va importato il prototipo `html_con_file` (file `prototipo-html-con-file.xml` del plugin) nella categoria dei prototipi. Se l'hai già importato per HTML3, è lo stesso.
- **Esportazione**: alla fine si consegna solo il `.mbz`. L'XML si consegna solo se lo chiedi o se serve per un motivo preciso (per esempio aggiornare un quiz già in Moodle). Cambia anche l'istruzione dell'attività programmata che esporta dalla pagina.
- Prove prima del rilascio superate; il quiz di prova ha una domanda in più, per la tipologia nuova.

## 0.13.10 — 10/11/2026

Ristrutturazione delle skill, quinto passo: i preset divisi per gruppo. Nessuna pagina cambia e le regole sono le stesse.

- **Preset in tre gruppi**: `preset.md` tiene la tabella dei tipi, le impostazioni dell'`.mbz` e il tipo Libero; i preset sono passati, parola per parola, in `preset-esercitazioni.md` (ED, EDT, EP, ER), `preset-verifiche.md` (V, VT, RT) e `preset-studio.md` (SD). Un quiz legge solo il gruppo del suo tipo: chi scrive un'esercitazione non ha più davanti le regole delle verifiche e dello studio sequenziale.
- I preset che rimandano l'uno all'altro (EDT a ED, VT a V, RT a VT) stanno nello stesso file.
- Controllo fatto prima del rilascio: ogni riga di prima è presente identica (cambiano solo la tabella dei tipi, che ha una colonna in più, e due rimandi), e le prove sono superate.

## 0.13.9 — 10/11/2026

Ristrutturazione delle skill, quarto passo: le regole comuni in un file solo. Nessuna pagina cambia.

- **`regole-comuni.md`**: le sei regole che valgono per ogni domanda (tracce degli esercizi, Cloze, feedback, risposta multipla con più risposte giuste, alternative ammesse, nomi) erano scritte in modo un po' diverso in `progettazione-quiz` e in `materiali-moodle`. Ora c'è un testo solo, che le due skill leggono sempre: l'originale sta in `materiali-moodle` e la copia si rigenera da lì, quindi non possono più divergere.
- Il testo comune tiene tutto quello che dicevano le due versioni: per le Cloze anche «mai `\/` né `\"`» e «`<pre>` senza `<code>`», per il feedback «senza svelare altre domande della stessa pagina», per le verifiche «niente codice copiabile, niente gapfiller». I nomi delle domande usano le parole della dashboard (`<pos> - <prefisso>`).
- Il blocco «Il percorso dei quiz», uguale in sei skill, è ora tenuto allineato dallo strumento del repository.
- Prove prima del rilascio superate: le domande generate sono le stesse.

## 0.13.8 — 10/11/2026

Ristrutturazione delle skill, terzo passo: un file solo per linguaggio in `progettazione-quiz`. Nessuna pagina cambia.

- **Un file per linguaggio**: il formato del campo «Soluzione e test» e le regole di JavaScript, SQL, PHP e degli esercizi HTML e CSS stavano in due posti (un riassunto e la sezione completa di `formato-consegna.md`). Ora la sezione completa sta nel file del suo linguaggio (`tracce-javascript.md`, `tracce-sql.md`, `tracce-php.md`, `tracce-html.md`), e del riassunto restano solo le frasi che la sezione non diceva già, sotto «In più, scrivendo le tracce».
- `formato-consegna.md` tiene le convenzioni generali (da 3.800 a 2.100 parole): un quiz di JavaScript non legge più il formato di SQL, PHP e HTML.
- **Test delle domande JavaScript: almeno tre.** I due testi dicevano cose diverse («almeno tre» e «almeno una, meglio tre o più»): vale «almeno tre».
- Prove prima del rilascio superate: le domande generate sono le stesse.

## Strumenti di sviluppo — 10/11/2026

Nessuna versione nuova: il plugin non cambia.

- **Prove prima di ogni rilascio** (`sviluppo/prove/`): un comando genera due quiz di prova, uno con una riga per ogni tipologia di domanda e una verifica con varianti, e controlla che le domande prodotte siano quelle attese, che le copie dei file condivisi siano allineate e che le skill non citino file che non esistono.
- **`CLAUDE.md`** nella radice del repository: le regole per modificare e rilasciare il plugin, che Claude riceve ogni volta che ci lavora.

## 0.13.7 — 10/11/2026

Ristrutturazione delle skill, secondo passo: `materiali-moodle` più leggera. Nessuna pagina cambia e le regole sono le stesse.

- **`materiali-moodle` divisa per occasione**: le parti che servono solo a volte sono passate, parola per parola, da `SKILL.md` a cinque file di `references/`: `verifiche.md` (copia PDP, domanda delle note, Safe Exam Browser, varianti per tag), `depositi.md`, `righe-coderunner.md`, `aggiornare-quiz.md` (quiz già in Moodle e riallineamento della dashboard), `fuori-dashboard.md` (domande sciolte, pagine, controllo di un export). `SKILL.md` scende da 4.800 a 2.400 parole.
- Nei passi «Dalla dashboard: XML e .mbz» un elenco dice quali file leggere secondo il quiz (verifica, deposito, CodeRunner, quiz già in Moodle): vale anche per la sessione avviata dal pulsante «Esporta».
- I rimandi dalle altre skill (`progettazione-quiz`, `verifiche-programmazione`) puntano ai file nuovi.
- Controllo fatto prima del rilascio: ogni riga della skill di prima è presente identica dopo lo spostamento (cambia solo un rimando in `backup-mbz.md`), e i quiz di prova generano lo stesso XML.

## 0.13.6 — 10/11/2026

Ristrutturazione delle skill, primo passo: `progettazione-quiz` più leggera. Nessuna pagina cambia e le regole sono le stesse.

- **`progettazione-quiz` divisa per argomento**: le regole che valgono solo per un linguaggio o solo per le pagine di spiegazione sono passate, parola per parola, da `SKILL.md` a cinque file di `references/`, che Claude legge solo quando il quiz li riguarda: `tracce-html.md`, `tracce-javascript.md`, `tracce-sql.md`, `tracce-php.md`, `tracce-pagine.md`. `SKILL.md` scende da 5.300 a 3.500 parole: un quiz di teoria o una verifica di JavaScript non leggono più le regole di SQL, PHP e HTML.
- «Modifiche fatte in Moodle» e «Quiz vecchi da importare» stanno ora in `dashboard.md`, accanto a «Importare un quiz da un backup».
- **Regola nuova** (decisa il 09/11): nelle pagine di spiegazione HTML anche le figure del libro e le schermate stanno nella cornice «Visualizzazione nel browser» (blocco `html risultato`), non come immagini semplici. È l'unica regola aggiunta, in `tracce-html.md`.
- Controllo fatto prima del rilascio: ogni riga della skill di prima è presente identica dopo lo spostamento (cambia solo un rimando in `preset.md`), e i quiz di prova generano lo stesso XML.

## 0.13.5 — 10/11/2026

Revisione generale del plugin: correzioni ai testi delle skill, nessuna pagina cambia.

- **Esempi PHP allineati alle convenzioni**: nei modelli di `domande-php-mysqli-mock` (`esempio-sqlite.md`, `esempio-completo.md`), nel modello di pagina e nello stile HTML il codice ora ha i parametri di connessione in variabili separate e le variabili integrate nelle stringhe, come chiedono le skill. Prima gli esempi da cui Claude copia la forma usavano la concatenazione e i parametri dentro `mysqli_connect`.
- **Stile HTML delle skill CodeRunner**: le copie di `stile-html.md` in `domande-coderunner-js`, `domande-coderunner-sql` e `domande-php-mysqli-mock` erano rimaste indietro (mancavano i grassetti negli elenchi, il riquadro «Visualizzazione nel browser», il codice da leggere). Ora le prime due le rigenera `allinea_copie.py`.
- **Sequenza di un'esercitazione** (`sequenza.md`): il PHP con database usa `php_mysqli_sqlite`, e HTML e CSS hanno gli esercizi a correzione manuale («Esercizio HTML» / «Esercizio CSS»); la tabella diceva ancora `php_mysqli_mock` e «risposta aperta».
- **Correzione verifiche**: il rimando per le copie PDP puntava a una skill che non esiste (`verifiche-pdp`): ora a `verifiche-programmazione`, «Studenti con PDP». Passi del flusso rinumerati (il feedback è il passo 11, la tabella finale il 12).
- **Dashboard dei quiz** (`dashboard.md`): la tabella dei campi delle righe era spezzata dal paragrafo sulle varianti, e `docente`, `nota`, `pdp`, `stampOrigine` restavano fuori.
- **Domande già usate nei quiz**: correggendo domande esistenti le skill propongono i testi da incollare sulle domande in Moodle, invece di reimportarle come domande nuove.
- **Cartelle di lavoro**: tolti dalle istruzioni i percorsi fissi di un ambiente (`/home/claude`, `/mnt/user-data/outputs`): le skill funzionano allo stesso modo in chat, nell'app e nelle sessioni avviate dalla dashboard.
- Piccole cose: il riquadro degli esercizi HTML e CSS si chiama ovunque «Nessun controllo automatico»; l'esempio della barra di navigazione ha anche la pagina delle tracce; `php_attesi.py` dice quale client SQLite ha usato davvero; il README del plugin presenta anche le tracce di progettazione.

## 0.13.4 — 08/11/2026

Feedback per studente con la griglia compilata (pagina «Correzione verifiche» 1.4.0).

- **Correzione verifiche**: nuova vista **Feedback**, una scheda per studente come nella vista per domanda: il feedback complessivo scritto per lo studente (modificabile), l'anteprima come in Moodle, **Copia per Moodle** e la spunta «Inserito in Moodle». Si incolla nel commento della «Domanda per note e correzioni», in Valutazione manuale, per tutti gli studenti in una volta.
- **Griglia compilata**: la tabella completa delle competenze, con il livello di ogni riga evidenziato in base ai punti dello studente, il totale e il voto. Per gli studenti PDP mostra direttamente che cosa è stato tolto: esercizi barrati, massimi ridotti, «Non valutata» per una competenza con tutti gli esercizi tolti, voto sul massimo ridotto.
- La griglia viene dalla dashboard «Bozze dei quiz» (`prepara_revisione.py --griglia=…`); se manca, come nelle verifiche già svolte, la pagina la propone dalle tipologie e dalle posizioni delle domande. Nel riquadro **Griglia della verifica** si assegna ogni domanda a una competenza; gli avvisi segnalano le domande rimaste fuori.
- Il feedback per lo studente ha regole sue (`references/feedback.md`): seconda persona, punti forti e da riprendere per competenza, niente ipotesi sulle cause, niente confronti, niente cenni al PDP. I resoconti restano per il docente.
- La «Domanda per note e correzioni» si riconosce in tutti i passaggi (export, «Nuova correzione», caricamento, riepilogo, somiglianze): non si corregge e non entra nei totali. Le eventuali annotazioni degli studenti si vedono nella scheda del feedback.

## 0.13.3 — 08/11/2026

Griglia di valutazione per competenze nelle verifiche (pagina «Bozze dei quiz» 0.6.0).

- **Dashboard**: nella scaletta delle verifiche nuovo pannello **Griglia di valutazione**. Le righe sono le competenze (conoscenze teoriche, lettura e comprensione del codice, individuazione e correzione degli errori, scrittura di codice) e ognuna raccoglie gli esercizi che la verificano: per tipologia, e per le tipologie generiche (risposta multipla, Cloze…) secondo la lettera della posizione. La parte avanzata non è una riga. Le varianti contano una volta; i punti sono la somma degli esercizi; le posizioni «tolta nella PDP» danno la colonna PDP.
- **Personalizza**: nomi e descrittori delle competenze, esercizio per esercizio la competenza a cui appartiene, competenze aggiunte o tolte; «Torna alla griglia automatica» annulla. La griglia resta salvata nel quiz (campo `griglia`).
- **Anteprima** di come la griglia comparirà nel commento di Moodle, per la classe e per la copia PDP: nella PDP il riquadro con gli esercizi tolti, gli esercizi barrati e i punti «classe → PDP». È la tabella che «Correzione verifiche» compilerà per ogni studente.
- Il modulo comune `griglia.js` ha i descrittori delle competenze, il calcolo dalle domande e la tabella HTML con gli stili negli attributi; le copie stanno in `progettazione-quiz` e `correzione-verifiche`.
- **Correzione della 0.13.2**: il campo della domanda delle note si chiama `domandaNote`. Prima usava `note`, lo stesso del riquadro «Note sul quiz», e cambiando la scelta avrebbe sovrascritto le note (nessun quiz è stato toccato).

## 0.13.2 — 08/11/2026

La domanda delle note si sceglie quiz per quiz (pagina «Bozze dei quiz» 0.5.1).

- **Dashboard**: nel pannello **Impostazioni avanzate** nuovo campo **Domanda per note e correzioni** («Sì, in apertura» o «No»). Lo propone il tipo: sì nelle verifiche, no negli altri quiz; si cambia quiz per quiz, e nel quiz resta solo il valore diverso dal tipo (campo `domandaNote` dalla 0.13.3).
- `da_dashboard.py` scrive la scelta nell'impaginazione e `genera_quiz.py` aggiunge la domanda solo se è sì.

## 0.13.1 — 08/11/2026

Domanda delle note e correzioni in ogni verifica.

- Ogni verifica generata dalla dashboard (preset «verifica») ha in apertura la domanda aperta **«Domanda per note e correzioni»** della banca condivisa di sistema: primo slot, sulla pagina delle istruzioni, a 0 punti. Gli studenti possono scriverci annotazioni; dopo la correzione il docente scrive nel suo commento il feedback complessivo e la griglia compilata, che restano agli atti con il tentativo.
- La domanda resta quella della banca, con il suo stamp: Moodle la riusa al ripristino, come le descrizioni e le dichiarazioni PDP. C'è anche nella copia PDP.
- `crea_pdp.py --prepara-banca … --nomi=` legge da un backup le domande di una banca qualsiasi; `crea_pdp.py --aggiungi-note` mette la domanda in apertura di un backup. I dati della banca stanno nella dashboard in `impostazioni/note`; senza, la verifica esce senza la domanda e con un avviso. `genera_quiz.py --senza-note` la toglie apposta.
- L'importazione di un quiz da backup salta la domanda delle note, che non è una riga della scaletta.

## 0.13.0 — 07/11/2026

Griglie di valutazione flessibili, primo passo (pagina «Tracce di progettazione» 1.1.0).

- Nuovo modulo comune **`griglia.js`** (skill `tracce-progettazione`): livelli, descrittori predefiniti, fasce, voto. Lo usano lo script delle uscite e la pagina, e lo useranno «Bozze dei quiz» e «Correzione verifiche». Contiene già i descrittori delle competenze delle verifiche di programmazione (conoscenze teoriche, lettura del codice, individuazione degli errori, scrittura di codice), per il prossimo passo.
- **Domanda aperta dentro la griglia**: nuova area «Domanda aperta» con il suo peso (`aperta`, di norma 0). Con 10 punti si tolgono 10 punti ad altre aree e la griglia torna a 100, invece dei 90 più 10 «che si sommano».
- **Tracce**: nella vista *Uscite* il campo dei punti della domanda aperta e il pulsante **Personalizza le righe**. Le righe della griglia diventano modificabili per quella verifica: macroarea, area, punti, i cinque descrittori; si aggiungono, si spostano e si tolgono righe; «Torna alla griglia dai pesi» annulla. Le righe restano salvate nella traccia (`griglia.righe`).
- Lo script avvisa se una griglia personalizzata ha un numero di righe di query diverso dalle query della traccia. Se il totale non è 100, il Word spiega come si calcola il voto sul totale.

## 0.12.1 — 04/11/2026

Pagine che si fanno leggere, dalla revisione delle esercitazioni HTML della quarta:

- **Ogni pagina con la sua domanda**: nelle esercitazioni (ED, EDT, ER, EP) una pagina di spiegazione o di esempio svolto ha subito sotto, sulla stessa pagina del quiz, una domanda che si risolve solo con quello che la pagina dice; di solito è la prima domanda che ne dipende, spostata accanto. In fondo alla pagina l'invito «**Ora rispondete alla domanda qui sotto**». Il riquadro «Prima di andare avanti» non si usa più. SD resta com'è (teoria da sola).
- **Pagine che chiedono di fare qualcosa** (preparare una cartella, creare file, aprire uno strumento): diventano una Cloze con i passi e una sezione «Il controllo», con un campo che si riempie solo dopo averli fatti; per esempio l'indirizzo del file copiato dalla barra del browser, controllato con l'asterisco (`*sito-scuola/pagine/orari.html`).
- **Risultato nel browser con le immagini**: schermate di Chromium anche per le pagine con immagini, con immagini disegnate apposta (mai foto prese dal web), compresa l'immagine che non si trova.
- I **link nel riquadro del risultato** si scrivono normali: `da_dashboard.py` li disegna come nel browser ma senza indirizzo, così un clic non fa uscire dal quiz.
- **Aggiornare un quiz già in Moodle** (`materiali-moodle`): un quiz già svolto non si elimina; per la versione nuova si aggiorna una copia nel corso deposito, con una pagina che ha la tabella del quiz finale e i testi da incollare, e un XML con le sole domande nuove.

## 0.12.0 — 04/11/2026

Impostazioni avanzate dei quiz e Safe Exam Browser (pagina «Bozze dei quiz» 0.5.0).

- **Dashboard**: nuovo pannello richiudibile **Impostazioni avanzate**, in «Nuovo quiz» e nei dati del quiz, con scorrimento, feedback, Safe Exam Browser e password di accesso. Li propone il tipo di quiz e si cambiano quiz per quiz; il campo «Scorrimento del quiz» si è spostato qui e ora vale anche per «Studio e domande».
- Il backup porta le quattro impostazioni. **Feedback**: se è diverso da quello del tipo cambiano insieme comportamento e opzioni di revisione. **Password**: si scrive nel quiz dalla pagina.
- **Safe Exam Browser**: tre modi, no, manuale e con file. Di norma le verifiche di programmazione usano il file, le verifiche teoriche la configurazione manuale senza il pulsante per scaricare SEB, gli altri quiz niente. Il file sta nel documento `impostazioni/seb` della propria dashboard, non nel plugin.
- L'importazione da un backup legge feedback, SEB e password del quiz.

## 0.11.0 — 03/11/2026

Controllo delle somiglianze nella correzione delle verifiche (pagina «Correzione verifiche» 1.3.0).

- Nuovo passaggio automatico della correzione: lo script `controlla_somiglianze.py` trova i candidati, Claude legge le risposte e tiene solo le segnalazioni solide (`references/somiglianze.md`). Non cerca codice simile, ma gli stessi errori rari e le stesse stranezze. Non cambia punteggi e commenti.
- **Correzione verifiche**: nuovo pannello **Copiature**, intitolato «Somiglianze da controllare», con in cima che cosa conta e che cosa no, poi **Risposte simili** (coppie o gruppi, risposte affiancate e pezzi in comune evidenziati) e **Risposte fuori linea** (risposta stranamente corretta di chi sbaglia la stessa cosa altrove). Per ogni segnalazione «Da approfondire» o «Scartata»: la scelta resta salvata anche se il controllo si rifà.
- **Correzione verifiche**: eliminando una verifica si cancellano anche i resoconti e le segnalazioni, che prima restavano nel database; eliminando uno studente si cancellano le segnalazioni in cui compare.

## 0.10.1 — 03/11/2026

Commenti delle correzioni più espliciti sull'errore.

- Commenti delle correzioni: prima l'errore commesso, poi la forma corretta, con il blocco di codice legato al caso dello studente («Qui sarebbe:»). Il tono ammette la seconda persona per dire che cosa è stato fatto, senza giudizi (`correzione-verifiche`, `references/criteri.md`).

## 0.10.0 — 03/11/2026

Organizzazione dei quiz nella dashboard «Bozze dei quiz».

- **Dashboard** (0.4.0): «Tutti i quiz» è ordinata per classe e argomento, con sezioni richiudibili. In cima «Da finire o da esportare»: i quiz con il dettaglio non approvato o non ancora esportati, dal più recente.
- **Dashboard**: nuovo campo **Argomento** (`area`), breve, con i suggerimenti dei valori già usati e proposto dal linguaggio. Il vecchio campo Argomento si chiama ora **Categoria Moodle**: resta lo stesso campo e i nomi in Moodle non cambiano. Nei dati del quiz, in cima alla scaletta, si cambiano anche classe e argomento.
- **Dashboard**: dentro un argomento l'ordine automatico è per lezione o codice, con le verifiche in coda. «Riordina» sposta i quiz a mano, «Ordine automatico» annulla.
- **Dashboard**: etichetta «Verifica» sulle schede, ricavata dal tipo; gli archiviati restano nel loro argomento, in una riga chiusa; il menù in alto ha gli stessi gruppi («Quarta · HTML»).
- **Dashboard**: stato «Esportato» o «Da esportare» sulle schede. Riapprovando il dettaglio il quiz torna da esportare; «Segna come già esportato» e «Segna come da esportare» correggono a mano.
- Cambia il prompt dell'attività programmata «Avvia quiz dalla dashboard» (campo `area`): l'aggiornamento della dashboard lo sostituisce.
- Chi ha già dei quiz: dopo l'aggiornamento finiscono in «Senza argomento» finché non si compila l'argomento; lo può fare Claude su richiesta.

Esercizi HTML e scorrimento del quiz:

- **Dashboard** (0.4.1): nuovo campo **Scorrimento del quiz** (`navigazione`), nel modulo «Nuovo quiz» e nei dati del quiz: «Solo avanti» rende il quiz sequenziale con qualsiasi tipo. Di norma resta libero; l'importazione da un backup lo riconosce.
- Esercizi HTML e CSS senza test: il pulsante **Verifica risposta** è nascosto, perché il test è fittizio e dà sempre esito positivo. Con `php_con_test` lo Scratchpad parte aperto.
- Nuovo riquadro **Nessun controllo automatico** al posto di «Attenzione al controllo automatico»: spiega che cosa si salva e, con l'anteprima, come si prova la pagina.
- **Codice da leggere** anche in HTML: uno spazio a larghezza zero nel nome di ogni tag lascia il codice identico a schermo, ma copiato nell'anteprima o in un file i tag non vengono riconosciuti.

Correzione delle verifiche (pagina «Correzione verifiche» 1.2.0):

- **Correzione verifiche**: l'ordine per cognome è ora vero. La pagina ordina gli studenti per cognome e nome al caricamento, nel browser, qualunque sia l'ordine dell'Excel, e non salva i nomi. Vale per le verifiche nuove: quelle già caricate restano come sono.
- **Correzione verifiche**: gli studenti PDP stanno sempre in fondo, anche con «Z → A», in ordine di cognome tra loro (di sigla, se nel file non ci sono i nomi), con una numerazione loro: «PDP 2 di 4».
- **Correzione verifiche**: sigle uguali. Al posto di «GI MA2» più lettere del nome, «GI MAT» e «GI MAR», fino a quattro per parte; il numero solo quando le lettere non bastano. Sigle senza accenti.
- **Correzione verifiche**: **Rinomina o elimina lo studente**, in fondo alla vista per studente. L'eliminazione è definitiva e chiede conferma; in Moodle il tentativo resta.
- **Correzione verifiche**: se uno studente PDP ha le iniziali di uno della classe la pagina lo segnala, e con «stessa persona» elimina il tentativo della classe.
- **Correzione verifiche**: «Importa da Moodle» riconosce le sigle con più lettere e abbina da sola solo quando la sigla possibile è una: con due sigle possibili sceglie il docente, così due studenti simili non si scambiano.
- **Correzione verifiche**: i nomi con lettere accentate (Nicolò, Àlfieri) restavano nelle risposte: ora vengono tolti come gli altri.
- **Correzione verifiche**: nei commenti il grassetto può contenere del codice.
- `leggi_export.py`: le tracce di una domanda si cercano tra le righe di una sola posizione, una riga per traccia, e lo script si ferma se una traccia resta senza riga sicura (`--mappa=N:V=idRiga` per una sola variante). Prima due varianti simili potevano finire sulla stessa riga, con i test sbagliati.
- `prepara_revisione.py`: `--unisci=CARTELLA` al posto di `--esistente`, per le verifiche già nella dashboard: conserva sigle, ordine, varianti, PDP ed esclusioni.
- `progettazione-quiz`: nelle verifiche ogni esercizio CodeRunner ha la griglia dei punti parziali nelle note interne (riga `Griglia:`), che `correzione-verifiche` usa per chi non supera i test.
- Criteri di correzione: errore solo di stampa a punteggio pieno con il commento; un punto in meno se manca solo il caso del primo valore sentinella.

## 0.9.0 — 30/10/2026

Nuova skill **`tracce-progettazione`** e nuova pagina **«Tracce di progettazione»**: tracce di progettazione di database da dare agli studenti di quinta, con la soluzione nella stessa pagina.

- **Preset** Base, Intermedio, Avanzato, Esame, e le voci ritoccabili una per una: numero di entità, associazioni N a N (con o senza attributi), 1 a 1, ricorsive, entità deboli, gerarchie ISA, attributi opzionali, elementi da ristrutturare, chiavi date o da scegliere, livello del testo (guidato, intermedio, aperto), ipotesi aggiuntive, documentazione, SQL di alcune tabelle, numero e gradino delle query, requisiti aggiunti dalle query, pagina PHP facoltativa (`references/opzioni.md`).
- **Formato standard** della traccia, a blocchi: realtà, «Presentare:», query, pagina PHP, nota sull'ordine e sulle scelte dello studente; per l'Esame la premessa e «Il candidato, fatte le opportune ipotesi aggiuntive, sviluppi:» (`references/formato.md`).
- **Regole di progettazione**: Claude parte dal modello bersaglio (file `.er`), poi scrive il testo e lo rilegge come uno studente. Niente legami a tre né attributi multipli; chiavi semplici, con un codice artificiale e il vincolo di unicità sui campi naturali; chiave esterna composta solo quando serve davvero (entità deboli). Le ipotesi aggiuntive richieste contano solo quelle che cambiano lo schema relazionale.
- **Query mirate**: ognuna verifica un requisito preciso del progetto (per esempio la disponibilità di un libro), su tre gradini senza sottoquery; il gradino è un tetto, non una quota. LIMIT è ammesso. Una query può aggiungere un requisito, e allora la consegna lo dice. Le query si provano su SQLite prima di consegnare.
- **Uscite**: il **Word della verifica** sul modello delle tue tracce, con la griglia di valutazione su una pagina orizzontale; la **copia PDP** con le riduzioni sotto i punti scelti e il promemoria delle colonne della documentazione; l'**HTML per la descrizione di un Compito Moodle**, che fa eccezione allo stile delle pagine Moodle: stesso aspetto del Word, senza colori né riquadri, con in fondo la riga sulla consegna (foto dei fogli o un unico Word completo).
- **Griglia**: pesi predefiniti (entità 15, associazioni 15, vincoli 15 o 10, documentazione 10, relazionale 15, query 30 o 20 divise in parti uguali, PHP 15), personalizzabili per una singola verifica; il relazionale si valuta per coerenza con il proprio E/R (`references/griglia.md`).
- **Tracce**: la pagina, una per tutte le tracce. In cima la più recente; ricerca e filtro per stato; archivia ed elimina con conferma nella pagina. Nella scheda:
  - la **traccia** con i blocchi modificabili e «Chiedi a Claude» per le modifiche;
  - le **note per il docente**: costrutti, ipotesi attese, punti delicati, durata stimata, il modello;
  - la **soluzione**, con il diagramma, che «Genera la soluzione» prepara con `diagrammi-er`. Da lì «Scarica Word», «Scarica HTML» e «Copia HTML per Moodle», con lo stesso aspetto della soluzione completa di `diagrammi-er`;
  - le **uscite**: Word, Word PDP, HTML, riduzioni PDP e pesi della griglia.
- **Tracce**: «Inizia», «Chiedi a Claude» e «Genera la soluzione» aprono ogni volta una chat nuova (con l'attività programmata, come la dashboard dei quiz); in testa alla scheda il link alla chat in cui è stata scritta la traccia, dove si può continuare a discuterla. Le decisioni prese in chat si salvano subito nella traccia.
- Installazione: «installa la dashboard delle tracce» o il comando **`installa-tracce`**.

Barra di navigazione tra le pagine:

- **Dashboard**, **Editor mappe**, **Correzione verifiche** e **Tracce**: in cima una fascia chiara a tutta larghezza, «Quiz generator», fuori dai margini della pagina, con i link alle altre pagine del plugin installate (si aprono in una nuova scheda, con la freccia ↗); la pagina corrente è evidenziata. Compare solo se c'è almeno un'altra pagina; sul telefono resta su una riga e scorre di lato.
- Gli indirizzi li scrive Claude nel database di ogni pagina (`impostazioni/navigazione`) a ogni installazione o aggiornamento di una pagina: procedura in `references/navigazione.md`, la stessa in `progettazione-quiz`, `correzione-verifiche` e `mappe-prerequisiti`. Si possono aggiungere link a pagine proprie, fuori dal plugin.
- «Correzione verifiche» ha ora `VERSIONE_PAGINA` (1.1.0), come le altre pagine, per gli aggiornamenti.
- Per chi modifica il plugin: il codice della barra è uno solo (`sviluppo/strumenti/barra-navigazione.html`) e `allinea_copie.py` lo copia nelle pagine, insieme a `uscite_traccia.js` nella pagina delle tracce.

Progettazione dei database (`diagrammi-er`):

- **Entità di grandezza paragonabile** nei diagrammi: da 5 attributi in su, sopra o sotto, le etichette vanno su due file; lo spazio in più ai fianchi solo per gli attributi opzionali; lo script avvisa quando un'entità è molto più grande delle altre.
- Chiavi semplici con codice artificiale e vincolo di unicità; la coppia che si ripete (lo stesso spettatore prenota due volte lo stesso concerto) diventa un'entità. LIMIT ammesso nelle query («i primi N», «il massimo»).
- La **soluzione completa in HTML** ha gli stili dentro i tag, non più in un blocco `<style>`: si incolla in Moodle senza perdere l'aspetto.
- Le tracce da dare agli studenti si creano con `tracce-progettazione`; `progettazione-quiz` e `diagrammi-er` rimandano lì.

## 0.8.6 — 30/10/2026

Risultato nel browser nei materiali HTML (sostituisce la regola «mai l'anteprima nell'esempio svolto»):

- Nuovo blocco ```` ```html risultato ````: il **solo risultato**, senza il codice, in un riquadro a forma di finestra del browser (barra grigia con tre pallini e la scritta «Visualizzazione nel browser», pagina bianca sotto), così la scritta non si scambia per parte della pagina. Per esempi svolti, consegne (anche il risultato parziale) ed esercizi «dal risultato al codice»; solo quando l'output ha più elementi, mai per una scritta, un paragrafo o un titolo. Dentro può esserci una sola immagine: per i **form** il risultato è una schermata, perché la pagina del quiz è già un form.
- **Dashboard**: nel Dettaglio il blocco compare con la stessa cornice; con una schermata, il nome del file. L'anteprima accanto al codice (```` ```html anteprima ````) resta com'è, con «Nel browser».
- `importa_mbz.py` riconosce il riquadro nei backup e lo riporta nel blocco ```` ```html risultato ````; il controllo dell'HTML non segnala più i titoli `h1`/`h2` che stanno dentro il riquadro.
- Esercizi **«dal risultato al codice»**, già dalla prima esercitazione sui tag: risposta multipla tra codici quasi uguali (letture più complesse) oppure Cloze di lettura del risultato o della schermata (riconoscimento semplice), scelti volta per volta (`SKILL.md` di progettazione-quiz, `catalogo.md`).

Testi più facili da scorrere:

- **Grassetti**: negli elenchi di 4 o più voci (requisiti, passi, criteri) la parola chiave che distingue ogni voce, una per voce; nel testo continuo di più di 4-5 righe un grassetto lieve sulle azioni da fare e sui concetti nuovi; niente negli elenchi brevi e nelle domande corte.
- Il **grassetto che contiene codice in linea** (`**dentro `<body>`**`) ora diventa grassetto anche in Moodle e nella **Dashboard** (prima restavano gli asterischi).
- **Esercitazioni autoportanti**: la parte svolta insieme in classe sta all'inizio della lezione e non si formalizza negli esercizi; al massimo un richiamo in apertura, «Dopo aver visto insieme…».

## 0.8.5 — 27/10/2026

Codice da leggere non eseguibile:

- Nelle **domande di lettura** (teoria su un codice, debug con motivazione, tracciamento, lettura dell'output, trova l'errore) il codice JavaScript, PHP e SQL della traccia esce **identico a schermo ma non eseguibile**: lettere cirilliche nelle parole chiave e spazi a larghezza zero dopo gli operatori, circa uno per riga. Copiato in una domanda CodeRunner o nella console dà un errore di sintassi. Ogni sostituzione è controllata con l'interprete (`node --check`, `php -l`, SQLite): da sola blocca il codice, quindi correggerne una non basta. I colori non cambiano.
- **Mai** negli esempi da usare come riferimento: pagine, esempi svolti, correzione, feedback.
- Marcatori nella traccia per i casi particolari: ```` ```js leggere ```` (codice da leggere in un'altra tipologia) e ```` ```js esempio ```` (codice di riferimento dentro una domanda di lettura). Regola in `verifiche-programmazione`, formato in `formato-consegna.md`, funzione `rendi_non_eseguibile` in `moodle_lib.py`.

Correzione delle verifiche, versione PDP nella stessa verifica:

- Dashboard **«Correzione verifiche»**: in «Importa da Moodle» il riquadro **«Aggiungi studenti da un altro export (versione PDP)»**. Si trascinano l'export «Risposte» della copia PDP (anche con i nomi: restano nel browser) e, consigliato, l'export «Valutazioni» della copia, di cui si legge solo l'intestazione.
  - Le colonne si abbinano alle domande della verifica **per somiglianza del testo** (parole e codice), perché la copia ha tracce riscritte e domande in più (la dichiarazione sulle mappe, le descrizioni): l'abbinamento si controlla e si corregge nell'anteprima.
  - Le **domande escluse** sono quelle a 0 punti nell'export «Valutazioni»; senza quel file, quelle non svolte da nessuno. Avviso se i punti della copia non sono in proporzione con quelli della verifica.
  - Reimportando, gli studenti PDP con la stessa sigla si sostituiscono, non si duplicano; i nuovi vanno in coda alla classe, in ordine di sigla.
- Nelle viste: le domande escluse sono schede tratteggiate, senza punteggio e senza niente da inserire in Moodle; il voto degli studenti PDP è sul loro massimo ridotto; nel riepilogo l'etichetta PDP e «×» per le escluse; media e istogramma senza chi non ha ancora punteggi.
- Nelle schede il **titolo della variante** che lo studente ha avuto davvero (domande casuali e copie PDP), non quello della prima.
- `riepilogo.py` conta le domande escluse; nella skill: le proposte per gli studenti PDP si scrivono solo con `update`.

## 0.8.4 — 27/10/2026

Correzione delle verifiche:

- **Resoconti** per il docente, su richiesta: uno per studente e uno della classe, con l'andamento e gli errori ricorrenti (regole in `resoconti.md`). Si leggono e si modificano nella dashboard «Correzione verifiche», nella vista per studente e nel riepilogo voti. A correzione finita in Moodle i voti si prendono dall'export «Valutazioni».
- Dashboard **«Correzione verifiche»**: nel riepilogo voti l'istogramma dei voti a fasce di mezzo voto, con la linea della sufficienza, media, mediana e sufficienti.
- **Commenti più facili da scorrere** (`criteri.md`):
  - un concetto per riga, anche nei commenti brevi;
  - due concetti scollegati non si uniscono con il punto e virgola;
  - grassetto per le etichette («**Richiesta 2:**») e per poche parole chiave. La pagina lo copia in Moodle come grassetto.

Dashboard dei quiz:

- **Dashboard** 0.3.13: pulsante **«Esporta»** nel riquadro «Avanzamento», attivo solo con il dettaglio approvato. Avvia la stessa attività programmata di «Inizia» con «Quiz da esportare: <id>»: la sessione genera il backup `.mbz` e il Moodle XML, li consegna nella sua chat (con la notifica) e scrive l'esito nel quiz (campo `esportazione`). La pagina mostra se l'esportazione è richiesta, in corso, fatta o non riuscita; se l'attività non parte, dà la frase da incollare in chat.
- **Prompt dell'attività cambiato** (`installazione.md`): ha la sezione «Esportare». Con l'aggiornamento della dashboard Claude aggiorna anche il prompt dell'attività programmata già creata (`update_trigger`).
- `materiali-moodle`: dopo una generazione dalla dashboard si scrive l'esito in `esportazione`, anche quando si genera in chat.

## 0.8.3 — 26/10/2026

Correzione delle verifiche: il codice nei commenti si vede come codice.

- **Codice in linea** tra apici inversi (`let i = 0`): «Copia commento per Moodle» lo incolla come `<code>`, nel testo semplice gli apici si tolgono. Sotto il commento la pagina mostra l'anteprima.
- **Blocchi di codice**: quando la correzione ha più di due istruzioni si scrive come blocco, tra una riga ```js e una riga ```, con a capo e rientri; arriva in Moodle come `<pre><code>`. Le spiegazioni brevi possono stare nel codice come commenti in linea.
- **CodeRunner non svolte o completamente sbagliate** (fino al 20% del massimo, o con il codice di un'altra domanda): niente soluzione intera nel commento, una o due frasi sull'errore principale e il rimando «Clicca su «Mostra/Nascondi soluzione dell'autore» per vedere un esempio di soluzione corretta.»
- Dashboard **«Correzione verifiche»**: nelle domande automatiche una riga con lo stesso punteggio ma un commento da dare è segnata «commento da inserire».

## 0.8.2 — 26/10/2026

Correzione delle verifiche: commenti a paragrafi e niente più spunta «Rivisto».

- **Commenti a paragrafi**: con più richieste un paragrafo per richiesta, «Sintassi:» in un paragrafo a parte, un paragrafo per parte nei commenti lunghi sulle pagine HTML e PHP (regola in `criteri.md`).
- Dashboard **«Correzione verifiche»**: «Copia commento per Moodle» trasforma ogni riga del commento in un paragrafo, che arriva così nell'editor di Moodle (prima gli a capo si perdevano).
- Dashboard **«Correzione verifiche»**: tolta la spunta «Rivisto». Una riga è a posto quando ha il punteggio e, se va riportata in Moodle, è segnata «Inserito»; schede, elenco e intestazione mostrano quante righe restano da inserire o senza punteggio. `prepara_revisione.py` e `riepilogo.py` allineati.

## 0.8.1 — 25/10/2026

**Esercitazione con studio e domande sequenziale**: nuovo nome del tipo «Studio e domande» (la sigla resta SD), in linea con gli altri tipi, e regole sulle parti e sulle domande.

- Teoria divisa in **parti brevi, una per nucleo**: il numero di parti e di domande non è fisso, lo decide il materiale di partenza.
- Le **chiuse** verificano tutti gli aspetti di **conoscenza e comprensione puntuale** della parte, a cominciare dalle **definizioni**: per ogni definizione importante una chiusa che viene prima delle altre (riconoscere la definizione giusta, riformulata, tra opzioni che cambiano un solo elemento essenziale; trovare l'elemento mancante o scambiato; dire quali casi rientrano). Con gli appunti davanti non basta cercare la stessa frase.
- L'**aperta** (di norma una per parte) verifica l'**esposizione** del concetto generale: spiegarlo collegandone gli elementi dentro una situazione nuova o per un destinatario, mai riscrivere una definizione né riassumere la pagina. Nelle indicazioni per chi corregge i criteri dell'esposizione; una risposta che ricopia la teoria senza collegarla né rispondere alla situazione vale al massimo metà dei punti.
- **Dashboard** 0.3.12: nuovo nome e nuova guida del tipo; avviso sulle aperte che sembrano chiedere una definizione o un elenco, nota se una parte ha più di un'aperta.

## 0.8.0 — 25/10/2026

**Copia PDP delle verifiche**, generata dal plugin. Verificata con ripristini reali nel Moodle della scuola: la copia si aggancia alle domande della verifica e alle descrizioni della banca condivisa (riferimenti, non copie), anche da un corso diverso da quello delle banche.

- `crea_pdp.py`: le posizioni tolte restano a 0 punti, prima di ognuna una «Riduzione contenuti PDP -k» diversa (o PEI), in apertura la dichiarazione «Solo mappe concettuali» (o «Tempo aggiuntivo e mappe», «Generica»), nome con «(PDP)». Due modalità: **dalla dashboard** (`genera_quiz.py … --pdp`), quando le domande della verifica stanno in un deposito registrato, oppure **dal backup** della verifica ripristinata, sempre possibile.
- Quali domande togliere si decide in progettazione: nella dashboard, nelle verifiche, la casella **«tolta nella PDP»** sotto i punti di ogni riga (per le varianti, di tutta la posizione); gli avvisi mostrano la riduzione in minuti consigliati e avvisano oltre il 30%.
- La banca delle descrizioni PDP («Domande per riduzione PDP - DSA», deposito delle terze) è salvata nella dashboard (`impostazioni/pdp`): non serve rimandarla. La skill `verifiche-programmazione` diceva per errore che stava nel deposito delle quinte.
- `leggi_mbz.py --banche` mostra anche le attività «Banca delle domande» contenute nel backup (backup dei corsi deposito o di una singola banca).
- **Dashboard** 0.3.11: casella «tolta nella PDP» e avvisi della copia PDP.

## 0.7.0 — 24/10/2026

**Depositi**: le domande possono andare direttamente nella banca di un corso deposito, senza spostarle a mano. Regole verificate con ripristini reali nel Moodle della scuola.

- Moodle scrive in una banca che sta fuori dal backup solo se si ripristina **nel corso in cui la banca sta** (altrimenti mette tutto, nascosto, nella banca di sistema) e **non crea categorie nuove** lì: la categoria deve esistere già. Due casi funzionano: una categoria nota del deposito, oppure la categoria che un quiz della dashboard ha creato nella sua banca e che hai spostato tu nel deposito; i quiz successivi con la stessa categoria la ritrovano.
- Le domande già presenti nel deposito vengono **riusate senza doppioni**. Gli identificativi (stamp) di categorie e domande ora sono stabili: la categoria dal nome, la domanda dal contenuto (una domanda cambiata diventa una domanda nuova). Rigenerare un quiz o farne la copia PDP nel deposito non duplica le domande invariate.
- Nelle impostazioni della dashboard i **depositi** registrati (`impostazioni/depositi`), che Claude scrive da un backup con `leggi_mbz.py --banche`; nei dati del quiz «Dove vanno le domande»: la banca del quiz (come prima) o un deposito.
- Importando un quiz da un backup, le domande che vengono da un deposito tengono lo stamp d'origine (`stampOrigine`): rigenerate nel deposito si riusano.
- `crea_mbz.py`: impaginazione `banca` (contesto, modulo, categoria «top» e, se c'è, la categoria esistente) e `stamp`; `leggi_mbz.py --banche`.
- **Dashboard** 0.3.10: scelta del deposito nei dati del quiz, elenco dei depositi nelle impostazioni, avvisi se la categoria non è tra quelle note del deposito e promemoria del corso in cui ripristinare.

## 0.6.1 — 24/10/2026

Nuovo tipo di quiz **Studio e domande** (sigla SD), provato con due bozze ripristinate in Moodle.

- La teoria è divisa in parti: gli studenti leggono e prendono appunti, poi rispondono alle domande su quella parte, prima le chiuse (vero/falso, risposta multipla, corrispondenza, risposta breve; niente completamenti, che suggerirebbero la risposta aperta) e poi le aperte. Formativo, senza versione PDP.
- Impostazioni dell'.mbz, preset nuovo **studio**: navigazione sequenziale (non si torna alla teoria), un tentativo, feedback differito, tempo unico gestito dagli studenti (40 minuti se il quiz non dice altro); durante il tentativo nessuna verifica, revisione completa subito dopo la consegna e dopo, a quiz aperto.
- Pagine e nomi: la pagina di teoria sta da sola su una pagina del quiz, apre (la prima) con «Come si svolge» e chiude con «Prima di andare avanti»; le chiuse di una parte insieme sulla pagina dopo, ogni aperta su una pagina sua; una sezione per parte; la pagina di teoria ha il prefisso «Teoria».
- Voto ed elementi di valutazione compaiono solo dopo la correzione delle aperte (limite di Moodle): l'esito delle chiuse si vede subito domanda per domanda; la consegna lo ricorda.
- **Dashboard** 0.3.9: il tipo «Studio e domande» nel modulo «Nuovo quiz» e nella guida dei tipi, con 40 minuti proposti; avvisi se una parte di teoria non ha domande chiuse o aperte, se una chiusa viene dopo l'aperta, se la teoria condivide la pagina con una domanda o se una domanda viene prima della prima teoria.

## 0.6.0 — 24/10/2026

Nuova skill **correzione-verifiche**: correzione di una verifica già svolta, dall'export «Risposte» di Moodle anonimizzato.

- **Nuova correzione**, nella dashboard: si trascina l'Excel «Risposte» di Moodle così com'è, con i nomi; la pagina lo legge nel browser (senza librerie esterne), crea le sigle, scarta email e username, cancella i nomi anche dentro le risposte e salva solo dati anonimi. Facoltativa la tabella Risposte incollata dal browser, abbinata per nome completo, per i tag HTML. Poi in chat «correggi la verifica …» (`leggi_export.py` legge anche una verifica della dashboard; `prepara_revisione.py --esistente`).
- In alternativa, indicazioni per il docente su come preparare l'export a mano: risposte dettagliate in Excel, colonne con email e username eliminate, cognome e nome ridotti alle prime due lettere con `=STRINGA.ESTRAI(A2;1;2)` e incollati come valori (anche nella guida).
- `leggi_export.py` legge l'export (Excel, CSV; una sigla «NA» resta una sigla e non diventa un dato mancante), si ferma se ci sono nomi completi o colonne con email e username e abbina ogni domanda alla riga della dashboard con la traccia più simile.
- `esegui_risposte.py` riesegue le risposte SQL, PHP (`php_mysqli_sqlite`) e JavaScript con prompt con tutti i test, nascosti compresi, e stima il punteggio automatico di Moodle (tutto o niente, oppure frazione dei test con `allornothing: 0`).
- La correzione si fa domanda per domanda, con la griglia della riga e la griglia generale (100 / 80 / 60 / 40%) e i casi già decisi: date confrontate con un numero, pari merito, JOIN interna con IS NULL, GROUP BY sul nome, refusi. Commenti brevi solo dove il punteggio non è pieno.
- Dashboard **«Correzione verifiche»**, privata, una per tutte le verifiche: elenco dalla più recente con l'avanzamento; archiviare (reversibile) ed eliminare (con conferma nella pagina) dal riepilogo della verifica. Dentro una verifica tre viste: **per domanda** (studenti in ordine di cognome, come in Valutazione manuale), **per studente** (tutte le domande, totale e voto) e **riepilogo voti**. Punteggio e commento modificabili, «Copia commento per Moodle» con la frase sull'IA in corsivo, righe da modificare in Moodle evidenziate, studenti in ordine di cognome crescente o decrescente.
- **Importa da Moodle**, nella dashboard: si incolla la tabella «Risposte» copiata dal browser, che ha il codice HTML completo; i nomi diventano le sigle dell'export nel browser dell'utente e non si salvano, si salvano solo le risposte delle domande scelte. La copia dal browser perde a capo e rientri: la pagina li recupera dall'export (controllato su 36 risposte HTML e PHP, nessun carattere perso), e avvisa se una sigla resta senza tentativo.
- **Varianti** (domande casuali per tag): `leggi_export.py` abbina ogni studente alla variante che gli è capitata, `esegui_risposte.py` esegue la sua risposta con i test di quella variante e la pagina mostra la variante accanto alla risposta. Provato su una verifica JavaScript con tre varianti per domanda.
- `riepilogo.py` rilegge il database di una verifica e calcola totali, voti e media, con le righe ancora da rivedere o da inserire in Moodle.

## 0.5.0 — 23/10/2026

Nuova skill **mappe-prerequisiti**: mappe dei prerequisiti (gerarchie di apprendimento) per l'autovalutazione degli studenti.

- Una mappa scompone un traguardo in competenze minime collegate da prerequisiti. In Moodle diventa un'attività Database: lo studente spunta le voci che sa fare e vede quelle che è pronto a imparare; il docente, nella vista elenco, vede il riepilogo della classe (quanti sanno fare ogni voce, chi è pronto, chi no) e la tabella degli studenti.
- **Editor mappe** 1.0.0: la pagina «Mappe dei prerequisiti», privata, per creare e correggere le mappe (voci, prerequisiti, «da saper scrivere» o «da saper leggere»), provarle con «Prova come studente» e scaricare il backup o il preset. Come la dashboard: mappe dalla più recente alla più vecchia, una mappa nuova creata in chat si apre da sola, archiviare ed eliminare nel riquadro in fondo.
- Spunte con i vincoli (attivi di default, si spengono mappa per mappa): una voce si spunta solo dopo i suoi prerequisiti, e togliendo una spunta si tolgono le voci che la richiedono.
- Backup `.mbz` di un'attività già impostata (approvazione richiesta, una scheda per studente, nessun gruppo), da Claude (`scripts/crea_mbz.js`, che controlla la mappa) o dall'editor. Per aggiornare un'attività già in uso si importa il preset: le spunte restano.
- Comando `installa-mappe`: installa o aggiorna l'editor.
- Sorgenti dell'editor in `sviluppo/mappe-prerequisiti`, con lo script che ricostruisce la pagina.

## 0.4.2 — 22/10/2026

- **Dashboard** 0.3.8: l'elenco dei quiz va dal più recente al più vecchio (data di creazione; i quiz senza data in fondo); quando compare un quiz nuovo, pronto, la pagina lo apre da sola nella scaletta (se si sta modificando qualcosa avvisa soltanto, e il quiz resta in cima all'elenco). Nel modulo «Nuovo quiz» un'esercitazione con spiegazione propone 105 minuti; la guida dei tipi dice «una lezione di due ore: 105 minuti».
- `progettazione-quiz`: il campo `creato` è obbligatorio anche per i quiz creati in chat, perché l'elenco si ordina con quello. Preset ED: una lezione di due ore ha 105 minuti disponibili, non 90 (con almeno 5 minuti di margine). Ogni blocco di un'ED chiude con almeno un esercizio libero, da scrivere da zero.
- `domande-coderunner-js`, regole sui test:
  - le funzioni da creare si controllano chiamandole nei test, anche dentro un programma (l'ultimo test, dopo il programma), con una «Nota bene» nella traccia;
  - una funzione predefinita vietata (`includes`, `indexOf`…) si controlla con un test che la disattiva su un solo array, non su tutti;
  - un test che fa qualcosa di non ovvio ha un commento che spiega a parole che cosa controlla e quale riga dell'output è il risultato;
  - la sequenza random predefinita va da 0.01 a 0.92: in un intervallo largo gli estremi non escono (0–100 non arriva a 100); per provarli serve `random:`.

## 0.4.1 — 18/10/2026

Skill **diagrammi-er**:

- **Attributo opzionale**: si scrive `Email (0,1)` nella descrizione; nel diagramma la cardinalità (0,1) sta sul gambetto (sotto per gli attributi ai fianchi, a destra per quelli sopra e sotto), nella documentazione «Opzionale» tra i vincoli, nello schema relazionale il vincolo «può essere NULL». Non vale per la chiave primaria.
- **Strumenti che non si usano**: niente associazioni ternarie né attributi multipli. Un legame tra tre entità diventa un'entità collegata alle tre con associazioni 1 a N (mai tre associazioni binarie); un attributo con più valori diventa un'entità a parte (lo script rifiuta una cardinalità diversa da (0,1) su un attributo). Le tracce da dare agli studenti evitano le realtà con legami tra tre entità, salvo un punto opzionale in un'esercitazione difficile.
- **Query SQL nella soluzione completa**: blocchi `query:` nella descrizione (la richiesta sulla riga, il codice sotto) e una parte «Query SQL» nell'HTML, nel Word e nel Markdown; la skill controlla prima che il modello permetta tutte le query e le prova su un piccolo database SQLite.
- **Più linee sullo stesso lato di un'entità**, per le entità collegate a molte altre: ogni linea parte di fronte al suo rombo, con un avviso se viene obliqua o troppo vicina a un'altra; `larghezza:` allarga il rettangolo quando servono più attacchi.
- Nella strategia «tutto su» gli attributi delle specializzazioni sono detti «opzionali», come nel libro.

`progettazione-quiz`: per le tracce e le domande di progettazione rimanda alle regole di `diagrammi-er`, anche quando la domanda non ha un diagramma.

## 0.4.0 — 17/10/2026

La skill **diagrammi-er** diventa la skill della progettazione: dalla stessa descrizione testuale (file `.er`) quattro moduli indipendenti, e si produce solo ciò che serve (per un quiz basta il diagramma).

- **Diagramma**: gerarchie ISA (linea a T con la freccia verso la generalizzazione e la classificazione tra parentesi); attributi delle associazioni anche ai lati del rombo; le posizioni sulla griglia servono solo al diagramma.
- **Schema relazionale** (`schema_relazionale.py`): le regole di traduzione del libro (1 a N, 1 a 1, N a N, entità deboli, ricorsive) e le tre strategie per le gerarchie (tutto su, tutto giù, lasciare tutto), con gli avvisi dove il libro le sconsiglia; formato del libro o delle tracce dei quiz. Nomi delle chiavi esterne con la regola dell'autore: mai un nome generico come Codice o Id ripetuto così com'è (Codice_compagnia, Codice_veicolo).
- **Documentazione** (`documentazione.py`): ipotesi aggiuntive, tabelle delle entità (NOME, SINONIMI, DESCRIZIONE, ATTRIBUTO, TIPO DI DATO, VINCOLI) e delle associazioni (con i vincoli anche qui), vincoli non esprimibili; gerarchie con «Generalizzazione di…» e «Specializzazione di…».
- **Soluzione completa** (`soluzione.py`): traccia, ipotesi, diagramma, documentazione e schema in un file solo, in HTML (predefinito, con il diagramma dentro il file) o in Word; Markdown per il libro. La traccia si scrive nella descrizione, nel blocco `traccia:`.
- Esempi nuovi: `hotel.er` (soluzione completa dalla traccia del libro) e `veicoli.er` (gerarchia con associazioni «su» e «giù»).

## 0.3.9 — 17/10/2026

- Nuova skill **diagrammi-er**: disegna diagrammi E/R nella notazione del libro (entità, associazioni, attributi a pallino, chiave semplice e composta, entità deboli, associazioni ricorsive, cardinalità) da una descrizione testuale breve. Produce il file `.drawio`, da aprire e ritoccare in draw.io, e il PNG; dopo un ritocco il PNG si rifà dal `.drawio` con `drawio_png.py`. Colori fissi per i diagrammi nuovi: entità azzurre, associazioni bianche. Entità al singolare: lo script avvisa quando un nome o il verbo di un'associazione sembrano plurali, e quando una linea arriva sul lato degli attributi. Gerarchie ISA e associazioni tra tre entità non sono ancora gestite.
- `progettazione-quiz` e `materiali-moodle`: le domande e le pagine con un diagramma E/R usano la nuova skill, con la descrizione nelle note interne della domanda.

## 0.3.8 — 17/10/2026

- Immagini nelle tracce: nel testo di pagine e domande si scrive `![testo alternativo](nome.png)` e in Moodle diventa un'immagine, larga al massimo quanto la pagina. Le immagini di un quiz stanno tutte in una cartella, indicata nelle note del quiz e passata alla generazione con `--immagini=CARTELLA`.
- Nuovo `allega_immagini.py`: incorpora le immagini nel Moodle XML e si ferma se ne manca una; `crea_mbz.py` le mette nel backup insieme ai database delle domande SQL e PHP. Provato con un ripristino reale (quiz 5PR, 11 immagini).
- `genera_quiz.py`: una `/` nel nome del quiz (per esempio «E/R») non blocca più la generazione.
- Regola in `progettazione-quiz`: nelle pagine le figure del libro; nelle domande che chiedono di leggere un diagramma, immagini nuove disegnate nello stile del libro, con contesti diversi da quelli delle pagine.
- Nella dashboard le immagini compaiono ancora come testo.

## 0.3.7 — 15/10/2026

- «Consegna di un file»: i tipi di file si scelgono riga per riga, con «tipi: .zip» in === options (per esempio la cartella di un sito compressa); senza, restano .html, .htm e .css.
- Importazione da Moodle: la consegna di un file riporta i suoi tipi di file («tipi: .zip») e il titolo senza il prefisso «Consegna:»; nel confronto «zip» e «.zip» sono lo stesso tipo.
- **Dashboard** 0.3.6: nel Dettaglio la consegna di un file ha il campo «Opzioni della consegna» e il foglio dello studente dice quali file si caricano; nell'anteprima degli snippet i link si vedono come link (senza portare altrove); nei dati del quiz, nella Scaletta, si può cambiare il nome del quiz (quello del menù e dell'attività in Moodle).

## 0.3.6 — 12/10/2026

- Importazione da Moodle (`importa_mbz.py`): gli snippet con l'anteprima accanto tornano nella dashboard come ```` ```html anteprima ```` (prima tornavano come codice, «Nel browser» e un elenco). Nel confronto con la dashboard, negli esercizi HTML e CSS l'ordine delle sezioni di «Soluzione e test» non conta più.

## 0.3.5 — 12/10/2026

- Nomi delle domande in Moodle: se il titolo comincia già con un prefisso («Trova l'errore: …», «Consegna: …», «Esempio svolto: …»), il generatore non lo ripete più.
- Regola in `progettazione-quiz`: il codice HTML di tracce, correzioni e soluzioni si scrive indentato di 4 spazi.
- **Dashboard** 0.3.5: la pagina riapre dove era stata lasciata, nello stesso browser: vista (tutti i quiz, scaletta, dettaglio), quiz, domanda scelta nel dettaglio e posizione di scorrimento.

## 0.3.4 — 12/10/2026

- Snippet HTML con l'anteprima accanto: un blocco ```` ```html anteprima ```` mostra il codice e, a fianco, come lo mostra il browser (nella dashboard e in Moodle). Regola didattica in `progettazione-quiz`: nella pagina di teoria la prima volta che compaiono tag con un effetto da capire (liste, tabelle), mai nell'esempio svolto.
- **Dashboard** 0.3.4: anteprima degli snippet nel Dettaglio.

## 0.3.3 — 12/10/2026

- **Dashboard** 0.3.3: nel Dettaglio l'elenco delle domande non torna più in cima a ogni clic e la domanda scelta resta visibile; l'elenco resta fermo mentre la domanda scorre e occupa tutta l'altezza visibile della finestra (ha una sua barra solo se è più lungo); scegliendo una domanda, la pagina risale all'inizio della domanda.

## 0.3.2 — 12/10/2026

- **Dashboard** 0.3.2: una pagina di spiegazione può stare sulla stessa pagina del quiz di una domanda complessa (per esempio i passi da seguire e la consegna del file): l'avviso «le domande di programmazione stanno su una pagina da sole» conta solo le domande.

## 0.3.1 — 12/10/2026

- Nuova tipologia **Consegna di un file** (`consegna_file`): domanda aperta senza testo, con un file da caricare (.html, .htm, .css). Serve a verificare che gli studenti abbiano creato davvero il file, per esempio la pagina dell'esempio svolto.
- **Dashboard** 0.3.1: la tipologia nel catalogo e nel dettaglio.
- L'importazione da un backup riconosce le domande aperte con solo il file da caricare.

## 0.3.0 — 12/10/2026

- **Dashboard** 0.3.0: scelta «Esercizi HTML» nei dati del quiz e nel modulo «Nuovo quiz» (con linguaggio HTML e CSS): **con anteprima** (prototipo `php_con_test`, con l'area di prova) o **senza anteprima** (prototipo `html`: il campo serve solo a incollare il codice scritto nell'editor e provato nel browser). Il dettaglio mostra il prototipo scelto.
- La generazione del quiz usa il prototipo scelto (campo `prototipoHtml`); senza scelta resta `php_con_test`.
- L'importazione da un backup riconosce gli esercizi HTML con il prototipo `html` e imposta il quiz «senza anteprima».

## 0.2.0 — 12/10/2026

- **Dashboard** 0.2.0: nel modulo «Nuovo quiz» il primo tipo è «Libero (senza preset)», senza regole su tipi, quantità, punti e tempi, con la scelta del comportamento in Moodle (esercitazione o verifica).
- **Dashboard**: riquadro «Come scegliere il tipo di quiz» con la descrizione di ogni tipo.
- **Dashboard**: lezione o codice facoltativi; se mancano, il quiz riceve un codice di tre caratteri che comincia con la classe (per esempio 4K7).
- Un codice che comincia con una cifra non è più preso per un numero di lezione: «Lezione N» solo per i numeri.

## 0.1.1 — 12/10/2026

- Claude risponde sempre in italiano, anche quando un comando o una skill si avvia dal menù (l'app aggiunge da sola una frase in inglese).

## 0.1.0 — 12/10/2026

Prima versione del plugin, nata dalle skill usate finora a scuola.

- Sette skill: `progettazione-quiz`, `materiali-moodle`, `verifiche-programmazione`, `domande-coderunner-js`, `domande-coderunner-sql`, `domande-php-mysqli-mock`, `database-didattici`.
- Comando `installa-dashboard`: pubblica la dashboard dell'utente, crea l'attività programmata che avvia i quiz, salva le impostazioni; aggiorna una dashboard esistente senza toccare i quiz.
- **Dashboard** 0.1.0: l'avvio dei quiz legge l'attività dalle impostazioni della pagina (riquadro «Impostazioni» nella vista iniziale); benvenuto al primo avvio; tipo «Importato da Moodle» per i quiz portati da un backup.
- Importazione di un quiz da un backup `.mbz` e confronto tra un backup e la dashboard, per riportare le correzioni fatte in Moodle.
- Catalogo dei database didattici dentro il plugin (biblioteca, palestra, cinema, veterinario, in tre taglie); ogni utente ha la sua pagina «Database didattici» per quelli che crea.
