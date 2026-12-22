# Regole predefinite e preferenze del docente

Da leggere **sempre** all'inizio di un quiz. Vale anche per `verifiche-programmazione`. Per salvare, cambiare, elencare o togliere una preferenza, e per sapere a quale regola corrisponde un codice, leggi `preferenze-regole.md`.

Il plugin è usato da più docenti. Le regole scritte nelle skill sono le **regole predefinite**: valgono per tutti finché un docente non salva la sua preferenza. Non sono decisioni del docente con cui stai parlando: non dirgli mai «avevi deciso che…» per una regola predefinita, ma «la regola predefinita è…».

## Quale regola vale

Nell'ordine, vince la prima che c'è:

1. **la richiesta per questo quiz**: il campo `richiesta`, ciò che il docente dice in chat, le modifiche che fa nella pagina;
2. **la preferenza del docente**: documento `impostazioni/preferenze` della sua dashboard «Bozze dei quiz»;
3. **la regola predefinita** scritta nelle skill.

Le **regole fisse** (in fondo) stanno sopra a tutto: non le cambia né una richiesta né una preferenza.

## All'inizio di un quiz

1. Leggi il documento (`get` di `impostazioni/preferenze`). Se non c'è, valgono le regole predefinite: è normale, non segnalarlo.
2. Tieni solo le voci che riguardano questo quiz (`vale`). Se due voci dicono cose diverse, vince la più specifica (con `vale` più stretto), poi la più recente.
3. Ogni voce ha un `testo` che si applica così com'è. Se ha un `codice`, sostituisce la regola predefinita con quel codice ovunque la trovi nelle skill, anche nei riepiloghi (se dal testo non si capisce quale, l'indice dei codici è in `preferenze-regole.md`).
4. Nelle `note` del quiz scrivi una riga con le preferenze applicate, per codice e in parole («V01: base 80, avanzata 20»).
5. Con una preferenza salvata la pagina adegua o toglie l'avviso corrispondente (colonna «Pagina e script» dell'indice), tranne per V06 e V19. Se resta un avviso su una regola cambiata dal docente, è atteso: non correggere il quiz per farlo sparire, e dillo la prima volta.
6. V22 va scritta anche nel quiz, nel campo `seb`, quando il valore è diverso da quello del tipo: lo fa la pagina con «Nuovo quiz», lo fai tu se crei il quiz in chat.

## La griglia del docente

Solo per le verifiche con voto, quando scrivi la scaletta. Le griglie di valutazione del docente stanno nell'altra pagina, «Correzione verifiche», in `impostazioni/griglie` (formato in `feedback.md` di `correzione-verifiche`). Se la pagina c'è, leggi il documento (`get`): scegli quella che il docente nomina, poi quella il cui `usaPer` corrisponde a questa verifica (tipo di quiz, argomento, classe), poi la `predefinita`; nel dubbio chiedi, e nell'attività programmata usa la predefinita e scrivilo nelle `note`. Copiala nel campo `griglia` del quiz con le domande assegnate (`{nome, livelli, righe: [{area, tipo, descrittori, pos}]}`; `livelli: null` se sono i cinque del plugin), seguendo il campo `quando` di ogni competenza. Se cambi la scaletta aggiorna le `pos`. Se la pagina o il documento non ci sono, non fare niente: la griglia automatica basta. In una verifica senza programmazione, senza una griglia del docente, scrivi nelle `note` che la griglia automatica è pensata per il codice e proponi di prepararne una sua.

## La prima volta

Alcune regole sono quelle che un docente cambia più spesso. La prima volta che fa un quiz a cui si applicano, gliele proponiamo **una volta sola**. Con «Nuovo quiz» ci pensa la pagina; se il quiz comincia in chat, tocca a te.

| Tipo di quiz (o `base` di un tipo del docente) | Regole da proporre |
|---|---|
| ED | E02, E03, E04, E09, D12 |
| EP, ER | E02, E03 (ER anche D12) |
| EDT | E02, D12 |
| SD | D12 |
| V | V01, V07, V22, L12 |
| VT | V15, V07, V22 |

- Salta quelle con una voce tra le preferenze o già in `chieste`; con una materia senza programmazione (`preset-personali.md`) salta E03, E04, E09, V01, L12; in un tipo del docente salta anche V15 e V22 (li decide il tipo).
- V15 si propone come una possibilità, non come un obbligo: il docente può tenere i livelli di Bloom, cambiarne i punti o non usarli (dì in una riga che cosa sono, perché non tutti li conoscono).
- Proponile insieme alle altre informazioni essenziali, in un solo messaggio breve: per ogni regola la decisione predefinita del plugin in una frase, poi «Vanno bene così o vuoi cambiarne qualcuna? Puoi farlo in qualunque altro momento».
- Salva le risposte (`preferenze-regole.md`): una voce per ogni regola cambiata, e tutte quelle proposte in `chieste`. Se il docente non risponde su queste, vai avanti con le regole predefinite, senza scriverle in `chieste` e senza insistere.
- Nell'attività programmata non chiedere: il docente non c'è.

## Le regole fisse

Non si cambiano, perché proteggono gli studenti o il lavoro, o perché Moodle funziona così:

- **privacy**: mai nomi completi degli studenti, mai Moodle aperto con il browser;
- **correttezza**: una soluzione corretta non è mai un errore, un distrattore o una risposta rifiutata;
- **verifica**: soluzioni, output attesi e comportamenti si eseguono prima di consegnare;
- **lavoro del docente**: le sue modifiche non si riscrivono senza chiedere;
- **percorso**: scaletta approvata, dettaglio approvato, generazione;
- **forma tecnica**: sintassi Cloze, nomi delle domande (`L5 - B1 - …`), formato del backup;
- **JavaScript** solo con `prompt` e `console.log`; **SQL** con un ordine del risultato unico;
- pagine del plugin e messaggi di Claude in italiano (i testi di un quiz possono essere in un'altra lingua, se la materia o la richiesta lo chiedono).
