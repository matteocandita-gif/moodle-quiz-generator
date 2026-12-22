# Feedback per lo studente e griglia compilata

A correzione finita, su richiesta («prepara i feedback della verifica …»), un feedback complessivo per ogni studente. Va nel commento della **«Domanda per note e correzioni»** (la domanda da 0 punti che `materiali-moodle` mette all'inizio di ogni verifica), insieme alla griglia di valutazione compilata con i suoi punteggi: resta agli atti e lo studente lo vede nella revisione del tentativo. L'utente lo copia dalla vista «Feedback» della dashboard («Copia per Moodle»), in Valutazione manuale di quella domanda, per tutti gli studenti in una volta.

È diverso dal resoconto (`resoconti.md`), che è **per il docente**: diretto, con ipotesi sul perché. Il feedback è **per lo studente**: lo legge lui, e in caso di contestazione lo leggono la famiglia o il dirigente.

## Da dove si parte

Come per i resoconti: rileggi il database della verifica (`domande` e `valutazioni`, su file), perché punteggi e commenti sono quelli decisi dall'utente. Se ci sono già i resoconti, partono da lì le osservazioni, riscritte per lo studente. Il voto non si ripete nel testo: lo dice la griglia, sotto.

## Il testo

- Seconda persona, tono sereno e concreto: «Nella lettura del codice prevedi bene il risultato dei cicli; nel programma E1 manca il controllo del caso vuoto».
- Tre-cinque frasi, una per riga (ogni riga diventa un paragrafo in Moodle). Nell'ordine: che cosa è andato bene, con gli esercizi (T1, E2…); che cosa ha fatto perdere punti, per competenza (le stesse della griglia: conoscenze teoriche, lettura del codice, individuazione degli errori, scrittura del codice); una o due cose da riprendere, concrete.
- Gli errori ricorrenti valgono più dei singoli: «in due esercizi stampi il risultato invece di restituirlo con `return`».
- Il codice tra apici inversi, come nei commenti delle domande; niente blocchi lunghi.
- Come nei commenti delle domande, ogni frase fa capire se parla di ciò che lo studente ha fatto o di ciò che serviva («hai stampato il risultato», «il risultato va restituito con `return`»): `criteri.md`, «Che cosa hai scritto e che cosa serve».
- Niente ipotesi sulle cause («forse non hai studiato», «probabilmente il tempo»), niente confronti con la classe o con altri studenti, niente riferimenti alle somiglianze tra le risposte (sono decisioni del docente, non del feedback). Niente aggettivi o participi che attribuiscano un genere: si parla della prova o delle azioni («la prova si ferma a metà dell'E2», «hai lasciato vuoto il D1»).
- Per gli studenti PDP non si nomina il PDP: la riduzione la mostra la griglia («Riduzione dei contenuti per PDP: tolti …»). Il feedback parla solo degli esercizi che ha svolto.
- Domande lasciate vuote: si dicono, senza giudizio, e diventano una delle cose da riprendere.

La frase sull'IA («Il seguente feedback è stato scritto con l'aiuto di una IA generativa…») la aggiunge la pagina in testa, come nei commenti: non scriverla nel testo.

## La griglia

Non si scrive: la calcola la pagina, per ogni studente, con il modulo `griglia.js` (righe per competenza, livello evidenziato in base ai punti, totale e voto al mezzo voto o con l'arrotondamento scelto dal docente, regola K03). Le righe vengono da:

1. la griglia salvata nella verifica (campo `griglia` del documento `verifiche/<id>`): una **griglia del docente** (sotto), oppure quella della dashboard «Bozze dei quiz», copiata al caricamento con `prepara_revisione.py --griglia=CARTELLA/quiz/ID.json` (con `--unisci` si applica `revisione/griglia.json` con un `update` del documento della verifica);
2. altrimenti la proposta della pagina, dalle tipologie e dalle posizioni delle domande (la parte avanzata non è una competenza).

Le verifiche precedenti alla griglia nella dashboard dei quiz non hanno né `griglia` né `tipologia`: la pagina lascia senza competenza le domande con la sola posizione generica («D6») e lo segnala nel riquadro «Griglia della verifica», dove l'utente assegna ogni domanda a una competenza (vale solo per quella verifica). Se l'utente ti chiede la griglia di una verifica vecchia, proponi tu l'assegnazione leggendo le tracce e scrivila nel campo `griglia` (`{righe: [{area, tipo, descrittori: null, pos: ["T1", …]}], origine: "pagina"}`), con le quattro competenze di `griglia.js` (`COMPETENZE`) o con quelle della griglia del docente.

### Le griglie del docente

Ogni docente può avere griglie sue, con le sue competenze, i descrittori e i livelli (da 2 a 8), create in «Personalizza» o in chat. Stanno in `impostazioni/griglie`:

```json
{"griglie": [
   {"id": "g1", "nome": "Verifica di lingua", "usaPer": "le verifiche di grammatica e lessico",
    "livelli": [{"nome": "Iniziale", "fino": 54}, {"nome": "Base", "fino": 69}, {"nome": "Intermedio", "fino": 84}, {"nome": "Avanzato", "fino": 100}],
    "righe": [{"area": "Comprensione", "tipo": "personale", "quando": "le domande sul testo da leggere", "descrittori": ["…", "…", "…", "…"]}]}],
 "predefinita": "g1", "ultimo": 1, "aggiornato": "…"}
```

- `livelli`: dal più basso al più alto; `fino` è la percentuale dei punti della competenza a cui arriva il livello (l'ultimo è 100). Senza `fino` i livelli sono larghi uguali. `livelli: null` sono i cinque del plugin.
- `descrittori`: uno per livello, nello stesso ordine. `quando`: quali domande vanno nella competenza. `tipo`: `personale`, oppure la competenza del plugin da cui è nata (`teoria`, `lettura`, `debug`, `scrittura`).
- `usaPer`: per quali verifiche è la griglia, con le parole del docente (un tipo di verifica, un argomento, una classe). Un docente può averne una per ogni tipo di verifica. `predefinita` è quella per tutte le altre; può mancare.
- **Consultarle in chat** («quali griglie ho salvato?», «fammi vedere la griglia per…»): elenca nome, per quali verifiche, competenze e livelli, con la predefinita; una griglia sola si mostra intera, in tabella. Nella pagina c'è «Vedi».
- **Crearne una in chat**: ricavala da quella che il docente manda (un Word, un PDF, una foto, il testo del dipartimento), trascrivendo competenze, livelli e descrittori come sono, senza riscriverli, e chiedendo per quali verifiche è se non l'ha detto; oppure proponi competenze e descrittori della sua materia; falla confermare, poi salva con `set` o con la versione letta, conservando le altre. `id` è `g` e il numero di `ultimo` più uno.

**Quale griglia usare**, quando prepari i feedback o carichi le proposte e la verifica non ha ancora `griglia`:

1. quella che il docente indica;
2. quella del quiz in «Bozze dei quiz», se è personalizzata;
3. quella delle sue griglie il cui `usaPer` corrisponde alla verifica (tipo di quiz, titolo, argomento, classe, domande): se ne corrispondono due, o la corrispondenza è dubbia, chiedi;
4. la `predefinita`; se ci sono griglie sue ma nessuna corrisponde e nessuna è predefinita, chiedi quale;
5. la proposta della pagina, **solo per le verifiche di programmazione**. Se nella verifica non c'è codice e il docente non ha una griglia, proponigliene una: le competenze del plugin non vanno bene.

Per usarne una del docente **assegna tu le domande**, leggendo le tracce e il campo `quando`, e scrivi la copia nel campo `griglia` della verifica: `{nome, livelli, righe: [{area, tipo, descrittori, pos: ["T1", …]}], origine: "docente"}`, con `livelli: null` se sono i cinque del plugin (scrivilo sempre: un `update` unisce e lascerebbe quelli di prima). Le `pos` sono i campi `breve` delle domande, o `D1`, `D2`… se la domanda non ha una posizione. Ogni domanda con punti sta in una competenza sola; una competenza senza domande non compare. Nella consegna di' quale griglia hai usato e perché, e quali assegnazioni sono dubbie: il docente le cambia dal menù. Cambiare una griglia in «Personalizza» non cambia le verifiche che ne hanno già una copia.

Per gli studenti PDP la griglia è quella della copia: esercizi tolti barrati, massimo della riga e totale ridotti, «Non valutata» per una competenza con tutti gli esercizi tolti. Il voto è punti / massimo ridotto × 10.

## Dove si salva

Nella collezione `verifiche/<id>/resoconti`, documento `feedback`: `righe`, una mappa chiave dello studente → `testo`, `aggiornato` (AAAA-MM-GG), `modificato: false`, `inserito: false`. La prima volta `set`; poi `update` con `ifVersion` e solo le righe che cambiano. Se una riga ha `modificato: true` l'utente l'ha corretta dalla pagina: non riscriverla senza chiedere. `inserito` lo segna l'utente: non toccarlo. Se i punteggi cambiano dopo, la griglia si aggiorna da sola; il testo va rivisto solo se cita qualcosa che non è più vero.
