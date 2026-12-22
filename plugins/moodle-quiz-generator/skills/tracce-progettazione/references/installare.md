# Installare e aggiornare la dashboard «Tracce di progettazione»

## Installare

Quando l'utente lo chiede («installa la dashboard delle tracce», comando `installa-tracce`) o quando serve la dashboard e non c'è.

1. **Controlla che non ci sia già**: tra le pagine dell'utente (`strumenti-dashboard.md`), un artifact il cui titolo comincia con «Tracce di progettazione». Se c'è, passa ad «Aggiornare».
2. **Pubblica** `assets/dashboard-tracce.html` con `icon: "diagram"`, la `description` «Tracce di progettazione di database: preset, revisione, soluzione, Word e HTML per Moodle.» e le capacità:
   ```json
   {"db": {}, "downloads": true, "assets": {},
    "mcp": {"servers": [{"server": "Claude Code Remote", "tools": ["fire_trigger"]}]}}
   ```
3. **Crea l'attività programmata** (`create_trigger` del connettore Claude Code Remote; cercalo con `ToolSearch` se è differito): nome «Tracce di progettazione dalla dashboard», nessun orario, `initiation: "human_request"`, come prompt il testo di «Prompt dell'attività» con l'URL della pagina al posto di `{URL}`. Se lo strumento non c'è, salta il passo: la pagina darà una frase da incollare in chat.
4. **Salva le impostazioni**: `set` di `impostazioni` / `avvio` con `{"trigger": "<id>", "versione": "<VERSIONE_PAGINA>"}`.
5. **Collega le pagine del plugin** seguendo `references/navigazione.md` di `progettazione-quiz` (le altre pagine ricevono il link alla nuova).
6. **Di' all'utente** in poche righe: la pagina è pronta e privata; al primo «Inizia» la pagina chiede di autorizzare il connettore; con che impostazione di approvazione è stata creata l'attività.

## Aggiornare

Quando una versione nuova del plugin porta una pagina diversa (`VERSIONE_PAGINA` di `assets/dashboard-tracce.html` diversa da quella pubblicata) o quando l'utente lo chiede: leggi la pagina pubblicata, ripubblica l'asset sullo stesso `url` senza `capabilities`, aggiorna `versione` in `impostazioni` / `avvio`, collega le pagine (`navigazione.md`). Le tracce restano.

## Prompt dell'attività

```
Lavoro su una traccia di progettazione dalla dashboard «Tracce di progettazione» dell'utente ({URL}). Un messaggio successivo dice che cosa fare: «Traccia da creare: <id>», «Traccia da modificare: <id>» oppure «Soluzione da generare: <id>».
Carica la skill tracce-progettazione e segui la sezione «Le sessioni avviate dalla pagina» di references/dashboard.md per quel messaggio; per la soluzione usa anche la skill diagrammi-er. La dashboard è quella dell'indirizzo qui sopra: leggi e scrivi la collezione `tracce` del suo database.
Il messaggio con l'id arriva subito dopo questo: se questo messaggio non ha l'id, rispondi solo «Aspetto il messaggio con la traccia.» e aspetta il successivo, senza cercare tracce da solo.
L'utente non è presente: non fare domande. Dove manca un dato prendi la scelta più ragionevole e scrivila nella nota della traccia.
Se poi l'utente scrive in questa chat, la conversazione continua qui: ogni decisione presa con lui la salvi subito nella traccia, e se ti chiede la soluzione la generi qui.
Alla fine scrivi un messaggio breve con quello che hai fatto e i dubbi da guardare nella dashboard.
```
