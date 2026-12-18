# Preset delle verifiche e del ripasso teorico: V, VT, RT

Da leggere quando il tipo di quiz è V o VT o RT, dopo `preset.md` (che ha la tabella dei tipi, le impostazioni dell'`.mbz` e le voci comuni a tutti i preset).

## V · Verifica di programmazione

- **Scopo**: valutare. Due sottotipi, **ripasso** (tutti gli argomenti ripassati, un esercizio non troppo complesso per argomento, teoria facile sui fondamentali) e **dettaglio** (uno o due argomenti vicini, più esercizi di difficoltà crescente).
- **Regole didattiche**: carica `verifiche-programmazione` (JavaScript, SQL, PHP), che decide struttura, taratura del voto, teoria, debug e tracce. Gli argomenti della parte avanzata (quelli per il 9 e il 10) li decide il docente verifica per verifica: chiedili tra le informazioni essenziali. Per HTML e CSS: lettura del codice, «Trova l'errore», l'«Esercizio con controllo» per i pezzi brevi e il **«Sito con l'editor»** (`sito_html`, `tracce-html.md`) per gli esercizi di scrittura di pagine e siti, con il controllo nascosto: gli studenti scrivono il sito dentro la domanda, senza file del computer, e il punteggio dei controlli arriva alla consegna. Teoria nella verifica di dettaglio: una o due domande aperte brevi sull'argomento.
- **Regole sulle tracce**: consegne chiare sull'obiettivo, **senza** indicare gli strumenti da usare, salvo ciò che è oggetto della valutazione. Niente codice completo e copiabile che dia la soluzione di esercizi simili. Niente gapfiller nelle verifiche sommative: devono saper scrivere codice completo. Esercizio libero a correzione manuale ammesso, con indicazioni per il correttore e punti per criterio.
- **Punteggi e tempi**: 100 punti, parte base 85 e parte avanzata 15. La somma dei tempi consigliati sta intorno ai tre quarti del tempo disponibile; il resto serve per provare il codice e rileggere.
- **Pagine e sezioni**: istruzioni in apertura; niente sezioni che rivelino la parte avanzata.
- **Sostegno e feedback**: feedback scritto in tutte le domande, nascosto durante la prova e svelato alla restituzione (impostazioni «verifica»). Le domande CodeRunner seguono le loro opzioni anche con il feedback differito: lo studente prova il codice e vede il risultato dei test (in tutti i linguaggi); non si nasconde il pulsante di controllo, salvo nel «Sito con l'editor» e nell'«Esercizio con controllo» di HTML e CSS (`controllo: nascosto`, predefinito nelle verifiche per il sito con l'editor), dove i controlli direbbero allo studente che cosa manca.
- **Varianti**: verifiche ripetibili con varianti per tag: righe con lo stesso `tag` nella scaletta, stessi punti e stessa struttura, cambiano contesto e codice (`formato-consegna.md`). Il `.mbz` le gestisce: ogni posizione è una domanda casuale per tag.

## VT · Verifica teorica

- **Scopo**: valutare la teoria, con richieste su livelli di Bloom. Esiste una sola verifica teorica: non c'è una teorica di ripasso con voto.
- **Punteggi**: ricordare 20, comprendere 30, applicare 20, analizzare 15, valutare/creare 15. Base 85, margine 5 per l'8.
- **Livelli**: la corrispondenza tipologia → livello è tipica, il livello si assegna domanda per domanda; valutare e creare solo se pertinenti. I livelli prendono il posto della divisione in base e avanzata delle verifiche di programmazione. Nella dashboard il livello è il campo `parte` (1-5).
- **Senza i livelli**: i livelli di Bloom sono la proposta del plugin, non un obbligo. Se il docente ha la preferenza V15 con `valore: {"bloom": false}` («non uso i livelli di Bloom»), non dividere le domande per livello: vanno tutte nella parte 1 (le pagine nella 0), con numero, ordine e punti che seguono la richiesta; in mancanza, una progressione dalle domande più semplici alle più impegnative, scritta nelle `note`. La pagina non controlla i punti per livello. Chi vuole parti sue (per argomento, per tipo di domanda) crea un suo tipo di quiz (`preset-personali.md`).
- Il resto come la verifica di programmazione: feedback nascosto fino alla restituzione, tempi intorno ai tre quarti.

## I distrattori delle verifiche (V, VT)

Valgono **solo per le verifiche sommative**, in tutte le domande a scelta (risposta multipla, menù dei Cloze, «Trova l'errore»), in più dei criteri di `SKILL.md`. Non valgono per le esercitazioni e i ripassi, RT compreso: lì le domande devono essere più facili.

1. **Vero a metà**: il distrattore migliore contiene la parte giusta più un errore («va bene, il minimo è 14 pixel», dove il minimo è 16; «un div con un ID, lo stesso per tutti», dove serve una classe).
2. **Tutte le risposte sulla stessa questione**: rispondono alla stessa domanda e cambiano un elemento; niente opzione che parla d'altro.
3. **Un equivoco reale**: l'errore che farebbe uno studente che ha capito a metà, non una stranezza né un nome inventato. Con i numeri, valori vicini a quello giusto.
4. **Niente parole assolute che fanno scartare la risposta da sola** («solo», «sempre», «mai»), salvo quando l'assoluto è proprio l'equivoco da verificare.
5. **La risposta giusta non riprende le parole della traccia**: se le riprende, si riconosce senza sapere.
6. **Le parole della lezione anche nei distrattori**, non solo nella risposta giusta.

**Controllo, distrattore per distrattore**: si deve poter dire in una frase, quella del feedback, perché è sbagliato. Se uno studente preparato potrebbe difenderlo, si cambia la traccia (di solito manca un dato che lo esclude) o il distrattore. Vicino al vero non vuol dire ambiguo: resta la regola «Alternative ammesse» di `regole-comuni.md`.

**Controllo della domanda**: chi non ha studiato non deve poter rispondere con il buon senso, e la risposta giusta dev'essere giusta nei fatti, non perché lo dice la domanda (per esempio «che cosa fa di solito l'IA?», quando a volte fa altro: meglio un caso concreto da spiegare).

## RT · Ripasso teorico (verifica formativa)

- **Scopo**: verificare e spiegare insieme. Nessun voto. Gli studenti hanno già studiato: serve a consolidare la teoria.
- **Feedback**: risposte e spiegazioni visibili subito, anche sulla risposta giusta e non solo sulle sbagliate. Tentativi e modalità del quiz: le impostazioni «esercitazione»; ricordale nel messaggio di consegna.
- Livelli di Bloom come la verifica teorica, senza pesi fissi. Le domande seguono i criteri delle domande di comprensione di `SKILL.md` e salgono di livello argomento per argomento; niente pagine di spiegazione, perché la teoria è già stata studiata.
