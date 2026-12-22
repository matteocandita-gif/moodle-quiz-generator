# La dashboard «Tracce di progettazione»

Una pagina privata per tutte le tracce dell'utente. Il codice sta in `assets/dashboard-tracce.html` (con dentro una copia di `scripts/uscite_traccia.js` e la barra di navigazione, allineate da `sviluppo/strumenti/allinea_copie.py`); le tracce stanno nel database della pagina, quindi la pagina si aggiorna senza perderle.

## Che cosa fa l'utente

- **Elenco**: dalla traccia più recente; ricerca per contesto, classe o richiesta; filtro per stato; le archiviate in fondo, chiuse.
- **Nuova traccia**: preset (Base, Intermedio, Avanzato, Esame), le voci di `opzioni.md` ritoccabili, la destinazione (uso, classe, data, contesto facoltativo, copia PDP) e la richiesta a parole. «Inizia» salva la traccia in stato `richiesta` e avvia una sessione di Claude con l'attività programmata («Traccia da creare: <id>»). Con il contesto vuoto la sessione non scrive la traccia: propone tre contesti e la porta a «Scegli il contesto».
- **Scegli il contesto** (traccia in stato `contesto`): la scheda mostra le tre proposte, ognuna con «Scegli questo», e il campo «Proponi un altro contesto». La scelta salva `contesto`, riporta la traccia a `richiesta` e avvia di nuovo «Traccia da creare: <id>», che ora scrive la traccia.
- **Scheda**, quattro viste:
  - *Traccia*: i blocchi modificabili (titolo, realtà, che cosa presentare con le frasi delle voci e la definizione SQL di alcune o di tutte le tabelle, query con gradino e requisito, pagina PHP), «Salva le modifiche»; il riquadro «Chiedi a Claude» scrive `richiestaModifica` e avvia «Traccia da modificare: <id>».
  - *Note per il docente*: costrutti, ipotesi attese, punti delicati, query con il loro requisito, durata, opzioni, il `.er`.
  - *Soluzione*: diagramma, ipotesi, documentazione, schema, query; «Scarica Word», «Scarica HTML» e «Copia HTML per Moodle» della soluzione completa (la pagina li compone da sola con `docxSoluzione`, `htmlSoluzione` e `htmlSoluzioneMoodle`, prendendo il diagramma dagli asset); «Genera la soluzione» avvia «Soluzione da generare: <id>». Sotto il pulsante una riga avvisa che si apre una chat nuova e che, se della traccia si è parlato in una chat, conviene chiedere la soluzione lì.
  - In testa alla scheda, se c'è `sessione`, il link «apri la chat» alla conversazione in cui Claude ha scritto la traccia.
  - *Uscite*: Word, Word PDP, HTML (copia o file), le riduzioni PDP punto per punto (solo per le voci chieste, con le proposte per documentazione e definizione SQL), la griglia: pesi delle aree chieste dalla traccia (compresa la domanda aperta, totale 100) oppure, con «Personalizza le righe», righe con nomi, punti e descrittori propri, salvate nella traccia (`griglia.md`).
- **Sbloccare**: con `inLavorazione` la scheda dice da quando Claude ci lavora e offre «Sblocca la traccia», che lo mette a `null` (dopo un'ora la sessione vale come interrotta). Una `richiestaModifica` rimasta si riavvia con «Avvia di nuovo».
- **Stato** della traccia a mano (Richiesta, Scegli il contesto, Da rivedere, Approvata, Usata); **archivia** o **elimina** (con conferma nella pagina).
- **Importare** una traccia già scritta: non dalla pagina ma chiedendo in chat (sezione «Importare una traccia già scritta»); la pagina lo ricorda sotto l'elenco.

## Il database

| Collezione | Documento | Contenuto |
|---|---|---|
| `tracce` | `<id>` (es. `t-20261112-5r-k3fz`) | il JSON della traccia (`formato.md`) più: `stato` (`richiesta`, `contesto`, `da-rivedere`, `approvata`, `usata`), `creato` (ISO), `aggiornato`, `archiviata`, `richiesta` (la richiesta a parole), `contesto` (vuoto finché l'utente non lo sceglie), `proposteContesto` (le tre proposte: `[{"titolo", "descrizione", "costrutti"}]`), `pdpRichiesta`, `inLavorazione` (ISO, mentre Claude ci lavora; `null` se il docente ha sbloccato la traccia), `richiestaModifica`, `nota` (una riga di Claude per l'utente, in testa alla scheda), `sessione` (indirizzo della chat in cui Claude ha scritto la traccia), `soluzione`. Una chiave `null` in `pdp.riduzioni`, `testo.presentare.testi` o `griglia.righe` vuol dire «tolta dal docente»: vale come se non ci fosse |
| `impostazioni` | `avvio` | `trigger` (id dell'attività programmata), `versione` |
| `impostazioni` | `navigazione` | gli indirizzi delle altre pagine del plugin (`navigazione.md` di `progettazione-quiz`) |

`soluzione` = `{"png": "<id dell'asset>", "ipotesi": […], "documentazione": "<Markdown>", "schema": "<Markdown>", "tabelle": "<CREATE TABLE …>", "query": [{"richiesta": "…", "sql": "…"}], "generata": "AAAA-MM-GG"}`. `tabelle` c'è solo quando la traccia chiede la definizione SQL delle tabelle (`testo.presentare.sql_tabelle`): il codice MySQL di tutti i `CREATE TABLE`, che pagina, Word e HTML mostrano tra lo schema relazionale e le query. Il diagramma è un asset della pagina, non un `data:` nel documento.

## Le sessioni avviate dalla pagina

**Ogni avvio è una chat nuova.** L'attività programmata apre una sessione nuova a ogni pulsante: non continua la conversazione precedente e la pagina non può indirizzarla a una chat esistente. Quello che una sessione non salva nella traccia, la successiva non lo vede.

**Il messaggio arriva in due parti.** Il primo messaggio è il prompt fisso dell'attività, senza id; subito dopo arriva il messaggio con «Traccia da creare / da modificare / Soluzione da generare: <id>». Se il primo messaggio non ha l'id, **non fare niente e non scrivere niente**: chiudi il turno con una riga («Aspetto il messaggio con la traccia.») e lavora quando arriva il secondo. La ricerca delle tracce in stato `richiesta` vale solo se il messaggio con l'id non arriva affatto e nella stessa sessione si torna a chiedere di lavorare.

L'utente non è presente: niente domande, le scelte e i dubbi in `nota` (una riga) e nelle note per il docente. L'unica attesa voluta è la scelta del contesto, che passa dalla scheda (stato `contesto`).

**La chat continua dopo.** Spesso l'utente torna nella chat della sessione per discutere la traccia. Da lì valgono due regole:
- ogni decisione presa in chat (una query tolta, un'ipotesi cambiata, un costrutto in più) si scrive **subito** nella traccia: testo, `docente` (anche `.er`), `nota` se serve, `aggiornato`; nei `punti_delicati` o in `nota` una riga sulle decisioni che il testo da solo non spiega. La sessione che genera la soluzione vede solo la traccia;
- se in chat l'utente chiede la soluzione («genera la soluzione»), falla lì con i passi di «Soluzione da generare», senza passare dal pulsante.

**«Traccia da creare: <id>»**
1. Leggi `tracce/<id>`. Se non è in stato `richiesta`, o ha `inLavorazione` recente (meno di un'ora), non toccarla.
2. `update` con `inLavorazione` = ora e `sessione` = l'indirizzo di questa chat (quello della riga `Claude-Session:` nelle istruzioni di attribuzione, `https://claude.ai/code/session_…`; se non c'è, non scriverlo), con `if_version`.
3. **Contesto.** Se `contesto` è vuoto e la richiesta non ne nomina uno, leggi la collezione `tracce` (per non ripetere i contesti usati) e prepara le tre proposte del passo 2 del processo di SKILL.md; se la traccia ha già `proposteContesto` (l'utente ha chiesto altre proposte), proponine tre diverse da quelle. Scrivi con un `update`: `proposteContesto` (per ognuna `titolo`, `descrizione` in due righe, `costrutti`: entità principali e dove stanno i costrutti e la difficoltà richiesti), `stato: "contesto"`, `nota` («Scegli il contesto nella scheda, o rispondi nella chat della sessione»), `aggiornato`, e togli `inLavorazione`. Chiudi con un messaggio breve con le tre proposte e **fermati**: la traccia la scrive la sessione che parte dalla scelta nella scheda, oppure questa stessa chat se l'utente risponde qui (allora salva subito `contesto` e prosegui dal passo 4).
4. Con il contesto scelto segui il processo di SKILL.md dal passo 3, con le `opzioni`, `uso`, `classe`, `data`, `contesto` e `richiesta` del documento.
5. Scrivi con un `update`: `titolo`, `breve`, `testo`, `docente` (con il `.er`), `pdp` (se `pdpRichiesta`, almeno la riduzione della documentazione o, se la traccia non la chiede, della definizione SQL), `griglia: {pesi: null}`, `verifica`, `stato: "da-rivedere"`, `nota`, `aggiornato`, e togli `inLavorazione` (`{"__delete__": true}`).
6. Chiudi con un messaggio breve: contesto, costrutti, ipotesi aperte, durata.

**«Traccia da modificare: <id>»**: come sopra, ma parti dal documento: leggi `richiestaModifica`, cambia prima il modello (`docente.er`), poi il testo, rifai le prove delle query e la rilettura da studente; scrivi i campi cambiati, `stato: "da-rivedere"`, togli `richiestaModifica` e `inLavorazione`. Se c'era una `soluzione`, toglila (non corrisponde più) e dillo nella `nota`.

**«Soluzione da generare: <id>»**
1. Leggi il documento; segna `inLavorazione`. Il modello è quello di `docente.er` così come è salvato: se `nota` o i punti delicati dicono di una decisione presa in chat che il `.er` non riflette (per esempio una query da togliere), seguila e scrivilo nella `nota`.
2. Scrivi il `.er` di `docente.er` in un file e genera con `diagrammi-er`: il PNG (`disegna_er.py`, guardalo prima di caricarlo), lo schema (`schema_relazionale.py --formato=libro`), la documentazione (`documentazione.py`) e la soluzione completa in HTML e Word (`soluzione.py`, `--file=docx`). Prova le query su MySQL («Il dialetto: MySQL» in SKILL.md); se `testo.presentare.sql_tabelle` è vero, scrivi anche i `CREATE TABLE` in un file `TABELLE.sql` e provali su MySQL con le stesse regole.
3. Carica il PNG come asset della pagina (strumento in `strumenti-dashboard.md`) e prendi l'id dal risultato.
4. Componi `soluzione` con `python3 scripts/soluzione_dashboard.py MODELLO.er --png <id> [--tabelle TABELLE.sql] --uscita soluzione.json` (ipotesi, documentazione, schema e query dal `.er`; leggi note e avvisi), poi `update` del documento con `soluzione` e togli `inLavorazione`.
5. Consegna nella sessione con `SendUserFile` il `.drawio` (da ritoccare); Word e HTML della soluzione l'utente li scarica dalla scheda, ma se te li chiede in chat generali con `uscite_traccia.js --soluzione-word/--soluzione-html --png`.

## Importare una traccia già scritta

Quando l'utente chiede **in chat** di mettere nella dashboard una traccia che esiste già («importa questa traccia nella dashboard», «aggiungi alle tracce quella del macello»): una traccia data in passato (Word, PDF, testo incollato) o una traccia risolta in chat con `diagrammi-er`. Non c'è pulsante né attività programmata: si fa tutto nella chat, con l'utente presente, e il risultato è una traccia come le altre (scheda, note, soluzione, uscite). La dashboard è l'artifact il cui titolo comincia con «Tracce di progettazione»; se non c'è, proponi di installarla (sezione «Installare»).

1. **Dati della destinazione.** Chiedi in una sola domanda quelli che mancano: classe, data (basta il mese), uso (`verifica`, `compito`, `esercizio`, `esame`), stato (per una traccia già data agli studenti di solito «Usata») e se serve la copia PDP. Con più tracce, una riga per traccia.
2. **Doppioni.** Leggi la collezione `tracce`: se c'è già una traccia con lo stesso titolo e la stessa classe, chiedi se va sostituita o se è un'altra.
3. **Testo così com'è.** Dividi il testo nei blocchi di `formato.md` **senza riscriverlo**: correggi solo i refusi evidenti, e dillo. La realtà va in `testo.realta` (un paragrafo per riga vuota); le istruzioni di consegna («Presentare…», «Caricare in un unico documento…») non vanno nella realtà ma in `testo.presentare`; le query in `testo.query`, con il testo che leggevano gli studenti; la pagina PHP in `testo.php`. I sottopunti di una query (3b, 3c) diventano query separate, perché pagina e uscite numerano da sole (1, 2, 3…): dillo all'utente. Ciò che il formato non prevede (una domanda aperta) va in fondo alla realtà, come nelle tracce già salvate, con una riga nei `punti_delicati`.
4. **Modello e query.** Se la traccia è stata risolta in questa chat, parti da quel `.er`; altrimenti costruiscilo con `diagrammi-er` («Dalla traccia al modello») e prova le query su MySQL come al passo 4 del processo di SKILL.md. Nel `.er` il blocco `traccia:` ha la sola realtà e le richieste delle query non hanno il numero.
5. **Il resto del documento.** `titolo`, `breve`; `preset` solo se uno dei preset di `opzioni.md` corrisponde con evidenza, altrimenti `null`; `opzioni` ricavate dal modello (contale come al passo 3 del processo); per ogni query `gradino` e `requisito`; `docente` con costrutti, ipotesi attese, punti delicati (le scelte fatte nel modello e le alternative accettabili), durata stimata e `er`; `pdp` (se richiesta, almeno la riduzione della documentazione o, se la traccia non la chiede, della definizione SQL); `griglia: {pesi: null}`; `verifica`.
6. **Prova delle uscite.** Scrivi il documento in un file e lancia `node scripts/uscite_traccia.js TRACCIA.json --word --html`: nessun errore, avvisi letti; con `uso: verifica` guarda il Word come al solito.
7. **Soluzione.** PNG del diagramma con `disegna_er.py` (guardalo), caricalo come asset della pagina come al passo 3 di «Soluzione da generare», poi `python3 scripts/soluzione_dashboard.py MODELLO.er --png <id> --uscita soluzione.json`, con `--tabelle TABELLE.sql` se la traccia chiede la definizione SQL delle tabelle (i `CREATE TABLE` come al passo 2 di «Soluzione da generare»).
8. **Scrittura.** Un documento nuovo in `tracce`, con id `t-<data senza trattini>-<classe in minuscolo, solo lettere e cifre>-<4 caratteri a caso tra a-z e 0-9>` (come la pagina; senza data, quella di oggi). Campi: il JSON della traccia, `id`, `stato`, `creato` e `aggiornato` (ora ISO), `archiviata: false`, `richiesta` («Importata in chat: <da dove viene>»), `contesto: ""`, `pdpRichiesta`, `sessione` (l'indirizzo di questa chat, se c'è), `nota` (una riga: origine, che cosa è stato ricostruito, differenze dall'originale), `soluzione`.
9. **Consegna.** In poche righe: la traccia è nella dashboard, con quale stato; che cosa hai ricostruito (modello, requisiti delle query); le differenze dall'originale (numerazione, refusi).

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
