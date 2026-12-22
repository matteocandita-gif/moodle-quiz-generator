# Tipologie di domanda del docente

Da leggere quando una riga ha una `tipologia` che comincia con `mia-`, quando il docente vuole creare, cambiare, eliminare o nascondere una tipologia, e quando incolla in chat il testo di una tipologia ricevuto da un collega.

Oltre alle tipologie del plugin (`catalogo.md`), ogni docente può avere **tipologie sue**. Una tipologia del docente è una **variante con nome di una tipologia del plugin**, la sua **base**: «Riordina la frase» su «Metti in ordine», «Trasforma la frase» su «Risposta breve», «Writing» su «Teoria a risposta aperta». Non è un tipo di domanda nuovo per Moodle: in Moodle diventa una domanda come la sua base, con lo stesso tipo, le stesse regole di scrittura (`regole-comuni.md` e i file delle tracce) e gli stessi controlli della pagina. In più ha **le regole del docente** e, se c'è, **un esempio**, che segui quando scrivi le tracce.

Stanno nella dashboard «Bozze dei quiz» del docente: nessun altro le vede e un aggiornamento del plugin non le tocca. **Si creano e si cambiano in chat**, con te: la pagina non ha un modulo per farlo. In «Personalizza» il docente le vede, le nasconde, le elimina, copia il testo da passare a un collega e nasconde le tipologie del plugin che non usa.

## Il documento

`impostazioni/tipologie`:

```json
{"proprie": [
   {"id": "mia-riordina-la-frase", "nome": "Riordina la frase", "base": "ordine",
    "regole": "Frasi di 6-8 parole, punteggiatura compresa nei pezzi. Un solo ordine corretto: niente avverbi spostabili.",
    "esempio": "Riordina le parole per formare una frase corretta.\n\n{1:MULTICHOICE_S:…}",
    "tipi": [], "prefisso": "",
    "creata": "2026-12-18T17:00:00+01:00", "aggiornata": "2026-12-18T17:00:00+01:00", "versione": "0.16.23"}],
 "nascoste": ["tracciamento", "mia-vecchia"],
 "aggiornato": "2026-12-18T17:00:00+01:00"}
```

| Campo | Contenuto |
|---|---|
| `id` | `mia-` più il nome in minuscolo con trattini (solo lettere senza accenti, cifre e trattini, al più 60 caratteri dopo `mia-`). Non cambia mai, nemmeno se la tipologia cambia nome: sta nelle righe dei quiz |
| `nome` | come compare nel menù «Tipologia» della scaletta, nel gruppo «Le tue tipologie». Non può essere quello di un'altra tipologia, del docente o del plugin |
| `base` | l'`id` di una tipologia del plugin (`catalogo.md`), mai di un'altra tipologia del docente. Decide il tipo Moodle, se è una pagina, se si corregge a mano, i controlli della pagina e la competenza nella griglia delle verifiche |
| `regole` | le regole del docente, con le sue parole, in testo semplice: si aggiungono a quelle della base e, dove dicono una cosa diversa, valgono loro (non sopra alle regole fisse di `preferenze.md`) |
| `esempio` | facoltativo: una traccia modello completa, nello stesso formato del campo `traccia` delle righe (Markdown, campi Cloze, opzioni). È la guida più utile: imita la sua forma, non copiarne il contenuto |
| `tipi` | i tipi di quiz (sigle del plugin o `mio-…`) in cui è prevista; vuoto: dove è prevista la base. Un tipo del docente con l'elenco `tipologie` la ammette se nell'elenco c'è lei o la sua base |
| `prefisso` | facoltativo: il prefisso del nome della domanda in Moodle («Prompt: …»); vuoto: quello della base |
| `creata`, `aggiornata`, `versione` | date ISO e versione del plugin |
| `nascoste` | `id` di tipologie del plugin o del docente che non compaiono nel menù della scaletta. Le righe che le usano già restano come sono |

Il documento si riscrive intero (`set`): leggilo prima (`get`), cambia solo la voce che serve e conserva le altre voci, `nascoste` e i campi che non conosci.

## Creare una tipologia in chat

Quando il docente chiede una tipologia nuova («crea la tipologia Riordina la frase», «d'ora in poi voglio domande di questo tipo»):

1. **Base.** Proponi la tipologia del plugin più vicina e dì in una riga che cosa ne viene (tipo Moodle, correzione automatica o a mano). Se nessuna base va bene, perché serve un tipo di domanda che il plugin non sa fare (trascinamento, registrazione audio dello studente…), dillo: non si può fare con una tipologia del docente.
2. **Regole.** Scrivile con le parole del docente, aggiungendo solo ciò che serve a renderle applicabili. Non ripetere le regole della base.
3. **Esempio.** Chiedilo, o proponi di prenderlo da una domanda già scritta in un suo quiz (la sua `traccia`, letta dal database): è il modo più rapido. Se lo scrivi tu, mostralo e fallo approvare.
4. **Tipi di quiz** e **prefisso**: chiedili solo se il docente ne parla o se la base da sola darebbe un risultato strano (per esempio una base prevista solo nelle esercitazioni, per una tipologia da verifica).
5. Mostra la tipologia in breve (nome, base, regole, esempio) e, quando il docente è d'accordo, salvala. Poi dì che la trova nel menù «Tipologia» della scaletta e in «Personalizza».

**Cambiare** una tipologia: cambia i campi chiesti e `aggiornata`, mai l'`id`. Se cambia la base, avvisa che le domande già scritte con quella tipologia potrebbero non andare più bene per la nuova base, e proponi di controllarle. **Eliminare**: meglio da «Personalizza»; se lo fai tu, togli la voce e il suo `id` da `nascoste`, e avvisa che le righe che la usano chiederanno di scegliere un'altra tipologia.

**Testo ricevuto da un collega.** In «Personalizza», «Testo per un collega» copia `{"formato": "tipologia-bozze-dei-quiz", "versione": 1, "tipologia": {…}}`. Se il docente lo incolla in chat, controlla che la base esista nel plugin, cambia `id` o `nome` se ne ha già uno uguale (dillo), metti le date di oggi e salvala come una tipologia nuova.

## Usarle

- **Scaletta.** Proponi una tipologia del docente quando la riga chiede proprio quello: se il docente ha «Riordina la frase», una domanda di riordino è quella e non «Metti in ordine». Nel campo `tipologia` va il suo `id`. Le tipologie nascoste non proporle.
- **Tracce.** Scrivi come per la base (stesso tipo Moodle, stesse regole di formato e dei file delle tracce), poi applica le regole del docente e segui la forma dell'esempio.
- **Generare.** `da_dashboard.py` di `materiali-moodle` tratta ogni riga `mia-…` come la sua base: serve il documento esportato in `EXPORT/impostazioni/tipologie.json` (`get` di `impostazioni` / `tipologie` su file, `strumenti-dashboard.md`); senza, lo script si ferma e lo dice. Il file di «Scarica il quiz» lo contiene già.
- **Altre skill** (CodeRunner, correzione delle verifiche): una riga `mia-…` vale come la sua base. Leggi la base dal documento e segui le regole di quella.
