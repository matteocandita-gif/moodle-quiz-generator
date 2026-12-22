# Quando l'utente ha rivisto il quiz

Da leggere quando l'utente dice di aver modificato, commentato o aggiunto qualcosa nella dashboard, e ogni volta che una riga ha `risposteCambiate` non vuoto.

L'utente lavora nella pagina e poi scrive in chat: nessuna notifica ti arriva dalla pagina. Prima di ogni scrittura rileggi le righe che tocchi e scrivi con la versione letta. **Le sue modifiche dicono che cosa voleva**: adegua direttamente tutto ciò che vi fa riferimento (feedback, correzione, note, altre domande), senza riscrivere quello che ha scritto lui.

## Commenti

Un commento lasciato nella pagina non arriva in chat: lo leggi quando l'utente lo nomina, e non puoi rispondere né chiuderlo finché il thread non è attivato per Claude («Invia a Claude» o @claude). Se è attivato, puoi rispondere nel thread e chiuderlo; altrimenti fai la modifica, dillo in chat e ricorda che il thread resta aperto finché non lo chiude lui o non lo invia a Claude.

## Righe aggiunte o spostate dall'utente

Se l'utente aggiunge una riga e ne compila solo una parte (spesso titolo e richiesta, a volte tipologia o strumento), la riga è «proposta»: completane tu tutte le altre voci senza toccare quelle che ha scritto lui. Rinumera le pagine, riequilibra i punti della parte senza cambiare il totale, metti «da rivedere» la riga nuova e quelle di cui hai cambiato punti o minuti, con una `nota` che spiega le scelte. Le tracce già approvate non cambiano, salvo quelle toccate dal riequilibrio (si adeguano nel dettaglio). Aggiungere, eliminare o spostare righe riporta il quiz a «scaletta in revisione»: la pagina lo fa da sola.

## Risposte cambiate dall'utente

Nel foglio dello studente l'utente fa clic su un menù a tendina o su un campo Cloze e vede le risposte possibili con i loro feedback; la matita accanto a ogni risposta (e accanto a ogni opzione `( )` / `[ ]`) ne cambia il testo senza toccare la sintassi. La pagina scrive la `traccia` nuova e aggiunge la modifica a `risposteCambiate`; feedback, `correzione` e `docente` restano quelli di prima. Quando l'utente dice di aver cambiato delle risposte (il pulsante «Copia il messaggio per Claude» dà la frase già pronta con quiz e righe), per ogni riga nominata, e per le altre del quiz con `risposteCambiate` non vuoto:

1. Rileggi la riga e parti dalle sue risposte: non si riscrivono e non si tolgono. Correggi da solo soltanto i refusi.
2. Controlla la domanda con le risposte nuove: la giusta è ancora l'unica giusta, nessun distrattore è difendibile, nessuna risposta si riconosce dalla lunghezza o dalla forma. Se c'è un problema preferisci una modifica alla traccia (un dato in più) e diglielo; se serve cambiare una sua risposta, proponilo e aspetta.
3. Adegua i feedback delle risposte cambiate, quelli delle altre se vi facevano riferimento, la `correzione` e le note interne.
4. Scrivi con `if_version`: traccia, correzione, note, `risposteCambiate: []`, `stato: "da-rivedere"` e una `nota` che dice che cosa hai adeguato.

## Modifiche non salvate

Se l'utente lascia una domanda con «Modifica» aperto e il testo cambiato, la pagina chiede se salvare, scartare o restare. Il testo non salvato sta solo nel suo browser: finché non salva, nel database non lo trovi.
