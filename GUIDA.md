# Guida breve

Come si usa «Moodle: quiz generator» giorno per giorno. Per l'installazione vedi il [README](README.md).

Si lavora in due posti: la **dashboard** «Bozze dei quiz» (una pagina tua, privata, dove vedi e correggi i quiz) e la **chat** con Claude (dove chiedi le cose). La pagina non avvisa Claude: quando hai finito di lavorarci, scrivilo in chat.

## Creare un quiz

1. Nella dashboard premi **Nuovo quiz** e compila il modulo. Il primo tipo, **Libero (senza preset)**, non ha regole prefissate: decide tutto la richiesta, e scegli tu se in Moodle si comporta come esercitazione o come verifica. Gli altri tipi li descrive il riquadro «Come scegliere il tipo di quiz», sotto i campi. Lezione o codice sono facoltativi: se li lasci vuoti, il quiz riceve un codice di tre caratteri che comincia con la classe (per esempio 4K7), che dà il nome alle domande e alla categoria in Moodle. La richiesta scrivila come la scriveresti in chat: che cosa vuoi, da che cosa partire, che cosa evitare. Se hai materiale da dare (pagine del manuale, esercitazioni già svolte), spunta la casella dei file. Nel pannello **Impostazioni avanzate** vedi e puoi cambiare scorrimento, feedback, Safe Exam Browser e password di accesso: li propone il tipo di quiz, e restano modificabili anche dopo, nei dati del quiz.
2. Premi **Inizia**. Claude scrive la scaletta in una sessione a parte, che trovi tra le tue sessioni; le righe compaiono nella dashboard da sole. Se hai spuntato i file, apri quella sessione e allegali lì.
   Se «Inizia» ti dà una frase da copiare, incollala in una chat: succede quando l'avvio automatico non è configurato o il connettore non è autorizzato.
3. Puoi anche partire dalla chat: «prepariamo un'esercitazione sulle JOIN per le quarte, due ore».

## Rivedere e approvare

- **Scaletta.** Controlla righe, tipologie, punti, pagine e sezioni. Puoi cambiare le celle, aggiungere, spostare o togliere righe: le righe che aggiungi le completa Claude. Quando va bene, approvala dalla pagina e scrivi in chat di passare al dettaglio.

  In cima alla scaletta c'è la testata del quiz: il titolo, il pulsante del prossimo passo (approva o esporta), «Modifica i dati» per lezione, tipo, classe e durata, e il menù «Altro» con le chat, le note e l'archiviazione; sotto, i numeri del quiz (punti, minuti, domande, pagine). Gli avvisi sono raggruppati, con le note chiuse; il riquadro dei punti e minuti per parte si apre quando serve. Nella tabella menù e icone si vedono passandoci sopra, e restano evidenti solo le cose da fare (da rivedere, non deciso, correzione a mano).
- **Dettaglio.** Per ogni domanda vedi il foglio dello studente e, a fianco, risposte, correzione e note interne. Correggi direttamente, oppure commenta. Per cambiare una risposta fai clic sul menù a tendina (o sulla matita accanto a un'opzione) e usa la matita: il testo cambia, poi dillo a Claude con «Copia il messaggio per Claude» e lui adegua i feedback. Approvi una domanda alla volta (riquadro «Approva questa domanda») o tutto il dettaglio insieme.
- **Commenti.** Un commento normale resta per te: Claude lo legge quando gli dici di guardarlo. Se vuoi che Claude intervenga, usa **Invia a Claude** o scrivi @claude nel commento.
- Le righe «da rivedere» hanno una nota che spiega che cosa Claude ha deciso o di che cosa è in dubbio: guardale per prime (il pulsante che mostra solo quelle aiuta).

## Generare e caricare in Moodle

1. A dettaglio approvato, in chat: «genera il quiz». Ricevi il file `.mbz` (e l'XML delle domande, se lo chiedi).
2. Nel corso Moodle: **Ripristina** → carica il file → ripristina **in questo corso**, unendo. Il quiz arriva con sezioni, pagine, punti, impostazioni e domande nella categoria della lezione.
3. Prova il quiz da studente prima di aprirlo alla classe.

**Esercitazioni.** Arrivano con il completamento automatico «Ricevere una valutazione sufficiente» (6 su 10): conta se nel corso è attivo il tracciamento del completamento.

**Verifiche.** Arrivano con il feedback differito: durante la prova lo studente vede solo il tentativo. Alla restituzione apri feedback, punteggi e risposte giuste dalle opzioni di revisione del quiz. Le domande CodeRunner mostrano comunque l'esito dei test durante la prova, come devono.

**Verifiche con varianti.** Se nel modulo scegli più varianti, ogni posizione ha più domande con lo stesso tag e il quiz ne pesca una a caso. All'inizio si scrive e si genera solo la variante a; le altre si scrivono quando le chiedi (per esempio per il recupero) e finiscono nelle stesse domande casuali.

**Studenti con PDP.** La copia ridotta o con tempo aggiuntivo si fa su richiesta, dopo aver provato il quiz: chiedila in chat.

La copia ridotta usa alcune domande già pronte («Riduzione contenuti PDP», le dichiarazioni sulle mappe e sul tempo), che devono stare in una **banca delle domande** di Moodle a cui puoi accedere. Si prepara una volta sola:

- **se la tua scuola ha una banca condivisa** con queste domande e puoi aprirla, fanne il backup e allegalo in chat: «usa questa banca per le copie PDP»;
- **altrimenti creane una tua**: scrivi in chat «preparami la banca per le copie PDP». Claude ti dà un file da importare in una «Banca delle domande» di un tuo corso; poi gli alleghi il backup di quella banca. Puoi cambiare i testi delle domande, non i nomi.

La stessa banca contiene la «Domanda per note e correzioni», lo spazio in cima alla verifica dove poi incolli il feedback.

## Ho corretto il quiz in Moodle

Capita di sistemare una domanda direttamente in Moodle. Prima di rigenerare il quiz o di scrivere altre varianti, riporta le modifiche nella dashboard, altrimenti la prossima generazione le perde:

1. In Moodle fai il backup del quiz con **Includi file** attivo (serve per i database e le immagini).
2. In chat allega il backup e scrivi «ho corretto il quiz X in Moodle, riporta le modifiche».
3. Claude confronta il backup con la dashboard e ti mostra, domanda per domanda, che cosa è cambiato. Aggiorna le righe solo dopo il tuo ok, e le mette «da rivedere» con una nota.

## Portare nella dashboard un quiz vecchio

Un quiz fatto prima del plugin si importa dal suo backup (sempre con **Includi file**): «importa questo quiz nella dashboard». Claude lo converte in un quiz di tipo «Importato da Moodle», con le righe già scritte, e ti dice quali vanno ricontrollate (di solito quelle con immagini o tipi di domanda particolari).

## Quiz con SQL o PHP

Gli esercizi SQL e PHP lavorano su un database. Si sceglie dal catalogo dei database didattici (quattro pronti, in tre taglie) o se ne crea uno nuovo: dai i requisiti (quante tabelle, il contesto, gli argomenti da esercitare) e Claude propone lo schema prima di generarlo. Il catalogo è una tua pagina, «Database didattici», che Claude crea la prima volta che serve; lo stesso database ha anche lo script per phpMyAdmin, per usarlo a lezione.

## Quiz con HTML e CSS

Per scrivere una pagina o un sito ci sono tre tipologie con controlli automatici: l'**esercizio con controllo** (una regola CSS o un pezzo di HTML nella casella), la **consegna con controllo automatico** (la cartella del sito, compressa in .zip, dal PC) e il **sito con l'editor**: lo studente crea file, cartelle e immagini dentro Moodle e vede l'anteprima, senza usare i file del PC. Nelle esercitazioni Claude propone il sito con l'editor per gli esercizi brevi, così gli studenti vedono subito l'effetto nell'anteprima, e la consegna dal PC per quelli conclusivi, così imparano a lavorare con i file; nelle verifiche (con Safe Exam Browser) usa il sito con l'editor. Nelle verifiche i controlli sono nascosti: il punteggio si calcola alla consegna. Il sito con l'editor ha bisogno dell'interfaccia `html_sito` installata in Moodle: «installa l'interfaccia del sito con l'editor» e Claude ti dà lo script e i passi per l'amministratore.

Per il PHP ci sono il **sito PHP con l'editor** (pagine HTML e PHP scritte in Moodle) e la **consegna PHP** (il sito fatto con XAMPP, caricato in .zip): in tutti e due le pagine PHP girano davvero e i controlli inviano il modulo dello studente. Nelle esercitazioni il controllo è tollerante: accetta nomi di pagine e campi diversi da quelli della traccia e guarda solo i dati che contano, così gli studenti non perdono tempo a ricopiare.

## Quiz con JavaScript sulla pagina

Quando lo script lavora sulla pagina (pulsanti, campi, elementi che compaiono), l'esercizio è un **sito con l'editor**: lo studente trova la pagina già pronta, scrive lo script e lo prova nell'anteprima. I controlli eseguono davvero lo script: scrivono nei campi, fanno clic e guardano il risultato. Lo studente legge che cosa è stato provato e che cosa doveva comparire: «Prova: scrivo «200» in prezzo, premo «Calcola». Risultato: l'elemento con id="risultato" mostra «Totale: 200 euro», invece deve mostrare «180»».

I controlli trovano gli elementi con il loro `id`, quindi gli id li dà la traccia o la pagina di partenza. Non vedono posizioni, animazioni e disegni. Nell'editor i messaggi si scrivono nella pagina, perché l'anteprima non apre le finestre `alert`. Serve il prototipo `html_con_file` aggiornato alla versione 0.16.34.

## Le tue preferenze

Le regole con cui Claude prepara i quiz (punti, tempi, struttura delle verifiche, stile delle domande, nomi) sono **predefinite**: valgono finché non le cambi. Puoi farlo in qualunque momento, in chat:

- **per un quiz solo**: scrivilo nella richiesta, o dillo mentre ci lavori: «in questa verifica niente parte avanzata»;
- **per sempre**: «d'ora in poi nelle mie verifiche la parte base vale 80 punti e quella avanzata 20», «non raddoppiare le domande nelle esercitazioni», «i miei quiz si chiamano …». Se non è chiaro se vale solo per quel quiz, Claude te lo chiede;
- **per vederle o tornare indietro**: «quali sono le mie preferenze?», «torna alla regola del plugin sui distrattori».

Le preferenze stanno nella tua dashboard, quindi valgono in ogni chat e restano quando il plugin si aggiorna; gli altri docenti non le vedono. Queste riguardano i quiz; per la **correzione delle verifiche** ci sono regole a parte, nella dashboard «Correzione verifiche» (sotto, «Le tue regole di correzione»).

Nella pagina, il pulsante **Personalizza** (l'ingranaggio in alto a destra, sempre visibile) mostra le regole che si cambiano più spesso e quelle che hai già cambiato: puoi modificarle o tornare a quelle del plugin anche da lì. La prima volta che usi un tipo di quiz, la pagina ti propone le sue regole principali: premi «Vanno bene così» o cambiale subito.

Poche regole non si cambiano: la privacy degli studenti, il fatto che una risposta corretta non è mai un errore, la prova delle soluzioni prima della consegna e ciò che serve a Moodle per funzionare.

## I tuoi tipi di quiz

Se i tipi del plugin non vanno bene per te, creane di tuoi: **Personalizza → Crea un tipo di quiz**. Scrivi nome, parti con punti e minuti, come si comporta in Moodle e le regole a parole tue («consegne in inglese; un testo di 200 parole con sei domande vero/falso; una sola domanda aperta»). Il tipo compare nel menù di «Nuovo quiz», Claude segue le tue regole e la pagina controlla punti e tempi con i tuoi valori. Puoi anche farlo in chat: «creami un tipo di quiz come questa verifica», allegandola.

- **Partire da uno del plugin**: «Copia e modifica». L'originale resta com'è.
- **Nascondere quelli che non usi**: spariscono dal menù, non dai quiz già fatti, e si possono mostrare di nuovo.
- **Passarlo a un collega**: «Passa a un collega» dà un testo da mandargli; lui lo incolla nella sua pagina e lo salva. Altrimenti i tuoi tipi li vedi solo tu.

## Le tue tipologie di domanda

Una tipologia tua è una tipologia del plugin con il tuo nome, le tue regole e una domanda d'esempio: «Riordina la frase» su «Metti in ordine», «Trasforma la frase» su «Risposta breve», «Writing» su «Teoria a risposta aperta». In Moodle diventa una domanda come quella di partenza; Claude la usa nelle scalette e scrive le tracce seguendo le tue regole e la forma dell'esempio. Per crearla chiedilo in chat: «crea la tipologia Riordina la frase: frasi di 6-8 parole, punteggiatura compresa, un solo ordine giusto». Il modo più rapido è partire da una domanda già riuscita: «fai una tipologia come la domanda B3 del quiz CSS7».

La trovi in cima al menù «Tipologia» della scaletta. In **Personalizza → Tipologie di domanda** puoi nasconderla, eliminarla o copiarne il testo per un collega, che lo incolla in chat a Claude. Lì togli anche la spunta alle tipologie del plugin che non usi, così spariscono dal menù.

## Se non insegni informatica

In **Personalizza → Che cosa insegni** scrivi la materia e scegli «No» alle domande di programmazione: la pagina nasconde linguaggi, esercizi di codice e tipi di quiz di programmazione. Restano le domande di teoria (risposta multipla, vero/falso, completamento, corrispondenze, risposta breve, domande aperte), che Claude scrive nella lingua che gli indichi. Poi crea i tuoi tipi di quiz. I file audio per l'ascolto per ora si aggiungono in Moodle, dopo aver ripristinato il quiz.

## Fuori dalla dashboard

Per una domanda sola o poche domande per la banca non serve la dashboard: «una Cloze sull'ordine delle clausole di una SELECT», «controlla queste domande», «una pagina di ripasso sul box model». Claude consegna il Moodle XML da importare nella banca delle domande.

## Tenere ordinata la dashboard

In «Tutti i quiz» trovi in cima i quiz da finire o da esportare e sotto tutti gli altri, per classe e argomento: dentro un argomento sono in ordine di lezione, con le verifiche in coda, e con «Riordina» cambi l'ordine a mano. I quiz conclusi archiviali (riquadro «Archivia o elimina il quiz», in fondo alla scaletta, o dal menù «Altro» in alto): restano consultabili nel loro argomento, nella riga «Archiviati». Eliminare un quiz lo cancella con tutte le righe; se lo chiedi a Claude, prima ne salva una copia.

## Correggere una verifica

Dopo la verifica Claude propone punteggi e commenti; tu rivedi e li riporti in Moodle.

1. In Moodle: quiz → Risultati → **Risposte**, scarica in Excel. Non serve togliere i nomi.
2. Apri la tua dashboard «Correzione verifiche» (la prima volta chiedi a Claude di crearla) → **Nuova correzione** e trascina il file. La pagina lo legge nel tuo browser: i nomi diventano sigle (prime due lettere di cognome e nome, es. «RO MA») e non vengono salvati, email e username si scartano.
3. Se la verifica ha un form o una pagina HTML (o `echo` con tag in PHP), incolla nel secondo riquadro anche la tabella Risposte copiata dal browser, dall'intestazione all'ultima riga: l'Excel toglie i tag, la tabella li ha.
4. Dai un titolo («V5R · 5Q SIA»), controlla le sigle e salva. La pagina mette gli studenti in ordine di cognome da sola, con gli studenti PDP sempre in fondo. Poi in chat: «correggi la verifica V5R · 5Q SIA». Se il quiz è nella dashboard dei quiz, Claude prende tracce e griglie da lì; altrimenti allega il backup del quiz.
5. Claude riesegue le risposte SQL, PHP e JavaScript con i test e propone per ogni studente punteggio e commento breve. Ti dice quali scelte controllare. Controlla anche, da solo, le somiglianze tra le risposte.
6. Nella dashboard apri la verifica e rivedi **per domanda** (lo stesso metro su tutta la classe) o **per studente** (tutte le sue domande e il voto). Cambia ciò che non ti convince.
   Nel pannello **Copiature** trovi le eventuali segnalazioni: solo casi solidi, da controllare, non prove. **Risposte simili** sono gli stessi errori rari o le stesse stranezze in due o più studenti: guarda anche se erano vicini in aula. **Risposte fuori linea** sono le risposte stranamente corrette di chi sbaglia la stessa cosa nel resto della verifica: apri il log delle risposte in Moodle. Per ognuna scegli «Da approfondire» o «Scartata». Non cambiano punteggi e commenti.
7. In Moodle: **Valutazione manuale**, tentativi ordinati per cognome (nella dashboard «A → Z» o «Z → A» come in Moodle). Copia punteggio e commento («Copia commento per Moodle» aggiunge la frase sull'IA in corsivo). Nelle domande automatiche cambi solo le righe «da modificare». Se preferisci studente per studente: vista per studente e, in Moodle, revisione del tentativo → «Commenta o modifica la valutazione». Se mentre inserisci cambi qualche punteggio, alla fine scarica da Moodle l'export **Valutazioni** (Risultati → Valutazioni) e trascinalo nel riquadro **Importa valutazioni** di «Importa da Moodle»: i tuoi punteggi tornano nella dashboard, la proposta di Claude resta visibile sulla scheda, e Claude vede in un colpo solo che cosa hai cambiato. I commenti non sono nell'export.
8. Alla fine chiedi «la tabella dei voti»: Claude rilegge la dashboard e calcola totali e media. Dal riepilogo archivi la verifica (resta consultabile in fondo all'elenco) o la elimini, con una conferma.

### Le tue regole di correzione

Ogni docente valuta a modo suo. In «Correzione verifiche», **Personalizza** (l'ingranaggio in alto a destra) mostra come Claude valuta e scrive i commenti, e ti fa cambiare le regole principali:

- **valutazione**: quanto vale una risposta con la logica giusta ma con errori di sintassi, se e quando conta la formattazione del codice, i recuperi, gli studenti PDP, il controllo delle somiglianze;
- **commenti**: quando scriverli, quanto lunghi, «tu» o forma impersonale, la frase sull'uso dell'IA (si può riscrivere, non togliere);
- **altre regole**: scrivile lì, o dille in chat («d'ora in poi lo stesso errore in più domande toglilo una volta sola»).

Se nelle tue verifiche non c'è programmazione, togli la spunta in alto: le regole sul codice spariscono. La prima volta che correggi, Claude ti propone le regole più importanti; se vanno bene non devi fare niente.

**Le tue griglie di valutazione.** Sempre in «Personalizza» puoi creare griglie tue: le competenze, i descrittori e i livelli, da due a otto, con la percentuale a cui arriva ognuno («Base fino al 69%»). Parti da zero o da quella del plugin, oppure allega in chat la griglia che usi già (Word, PDF o una foto) e scrivi «salva questa griglia per le verifiche di …». Puoi averne **una per ogni tipo di verifica**: in «Per quali verifiche» scrivi quando va usata («le verifiche di grammatica», «le verifiche teoriche delle terze») e Claude sceglie quella giusta; quella segnata come **predefinita** vale per tutte le altre. Per rileggerne una intera premi **«Vedi»**, che c'è anche per quella del plugin. Le domande alle competenze le assegna Claude; nella vista «Feedback», riquadro «Griglia della verifica», cambi le assegnazioni o scegli un'altra griglia.

**Il metro della verifica.** Prima di proporre i voti Claude riassume i criteri di quella verifica e ti chiede ciò che manca. I criteri che valgono solo lì («è un recupero», «gli errori nelle date non tolgono punti») restano scritti nel riquadro **Metro della verifica**, nella vista «Per domanda», e contano più delle tue regole generali. Se li cambi dopo le proposte, scrivi in chat «riapplica il metro della verifica».

**Il voto** è arrotondato al mezzo voto, con quello esatto accanto in piccolo.

Se preferisci non usare la dashboard per il caricamento, puoi allegare in chat l'Excel anonimizzato da te: elimina le colonne con email o username, metti in due colonne nuove `=STRINGA.ESTRAI(A2;1;2)` e `=STRINGA.ESTRAI(B2;1;2)` (A = Cognome, B = Nome), incollale su Cognome e Nome con **Incolla speciale → Valori** ed elimina le colonne nuove. Una riga dimenticata si aggiunge dopo, con **Importa da Moodle** dentro la verifica.

## Tracce di progettazione

1. La prima volta: «installa la dashboard delle tracce» (comando `installa-tracce`). Claude pubblica la tua pagina «Tracce di progettazione», privata.
2. **Nuova traccia**: scegli il preset (Base, Intermedio, Avanzato, Esame), ritocca le voci che vuoi, indica uso (verifica, compito, esercizio, esame), classe e data e scrivi la richiesta a parole («una piattaforma di streaming», «con una gerarchia»). **Inizia** apre una sessione di Claude che scrive la traccia.
3. Rivedi la traccia e le **note per il docente** (costrutti, ipotesi attese, punti delicati, durata). Le correzioni piccole le fai nei blocchi; per le altre scrivi in «Chiedi a Claude» oppure continua nella chat della traccia (link in testa alla scheda).
4. **Uscite**: per una verifica il Word con la griglia, e la copia PDP con le riduzioni; per un compito Moodle «Copia HTML» e incollalo nella descrizione, in modalità codice sorgente. I pesi della griglia si cambiano lì, per quella verifica.
5. **Genera la soluzione**: diagramma, documentazione, schema relazionale e query. Dalla scheda Soluzione la scarichi in Word o HTML, o copi l'HTML per Moodle.

## Mappe dei prerequisiti

Una mappa dei prerequisiti mostra le competenze di un argomento e quali servono prima di quali. In Moodle diventa un'attività in cui ogni studente spunta ciò che sa fare; tu vedi il riepilogo della classe.

1. La prima volta: «installa l'editor delle mappe» (comando `installa-mappe`). Claude pubblica la tua pagina «Mappe dei prerequisiti», privata.
2. In chat: «una mappa dei prerequisiti sulla progettazione E/R per le quinte», allegando il materiale (un capitolo del libro, il programma). Claude propone le voci e i collegamenti e carica la mappa nell'editor, dove la correggi e la provi con «Prova come studente». Tienila intorno alle 25 voci: per un argomento più grande, due mappe divise per modulo.
3. Per portarla in Moodle: «crea il .mbz della mappa», oppure **Scarica il backup per Moodle** nell'editor (uno .zip con dentro il .mbz). Nel corso: **Ripristina** → carica il .mbz → ripristina in questo corso. L'attività arriva già impostata: ogni studente vede solo la propria scheda.
4. Per cambiare la mappa di un'attività già usata dagli studenti non ripristinare un altro backup: scarica il **Preset** dall'editor e importalo nella stessa attività (scheda Preset). Le spunte restano.

Se gli studenti non vedono «Aggiungi scheda», di solito è la modalità gruppo: con i gruppi separati chi non è in un gruppo non può aggiungere schede.

## Se qualcosa non va

- **«Inizia» non avvia la sessione**: guarda il riquadro **Impostazioni** nella vista iniziale. Se l'avvio non è configurato, chiedi a Claude «configura l'avvio automatico della dashboard»; nel frattempo usa la frase da incollare.
- **Il ripristino in Moodle si lamenta della versione**: Moodle è stato aggiornato. Dai a Claude il backup di un quiz qualsiasi fatto con il Moodle nuovo: aggiorna il generatore.
- **Una domanda generata non è come te l'aspettavi**: correggila nella dashboard, non nell'XML o in Moodle, e rigenera.
