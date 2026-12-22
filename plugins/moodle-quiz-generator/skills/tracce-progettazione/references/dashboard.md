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
- **Importare** una traccia già scritta: non dalla pagina ma chiedendo in chat (`importare.md`); la pagina lo ricorda sotto l'elenco.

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
2. Scrivi il `.er` di `docente.er` in un file e genera con `diagrammi-er` il PNG (`disegna_er.py`: niente avvisi «nel diagramma…», e guardalo prima di caricarlo). Documentazione, schema e query li ricava il passo 4, Word e HTML li compone la pagina: non generarli qui. Prova le query su MySQL («Il dialetto: MySQL» in SKILL.md); se `testo.presentare.sql_tabelle` è vero, scrivi anche i `CREATE TABLE` in un file `TABELLE.sql` e provali su MySQL con le stesse regole.
3. Carica il PNG come asset della pagina (strumento in `strumenti-dashboard.md`) e prendi l'id dal risultato.
4. Componi `soluzione` con `python3 scripts/soluzione_dashboard.py MODELLO.er --png <id> [--tabelle TABELLE.sql] --uscita soluzione.json` (ipotesi, documentazione, schema e query dal `.er`; leggi note e avvisi). Se la soluzione che sostituisci ha in fondo a `schema` la «**Risposta alla domanda aperta**», riportala: nel `.er` non c'è. Poi `update` del documento con `soluzione` e togli `inLavorazione`.
5. Consegna nella sessione con `SendUserFile` il `.drawio` (da ritoccare); Word e HTML della soluzione l'utente li scarica dalla scheda, ma se te li chiede in chat generali con `uscite_traccia.js --soluzione-word/--soluzione-html --png`.
