# Esercizi di JavaScript sulla pagina (DOM)

Da leggere quando lo script lavora sulla pagina: `document`, eventi, campi, elementi creati o nascosti. Per la scaletta basta la prima parte. Le regole degli esercizi di solo calcolo (`prompt`, `console.log`) restano in `tracce-javascript.md`, il formato del «Sito con l'editor» in `tracce-html.md`, l'elenco dei controlli in `tracce-consegna.md` («I controlli», ultima tabella).

## Per la scaletta

- **Mai le domande CodeRunner JavaScript** (`prog_completo`, `funzione`, debug…): girano fuori dal browser, dove `document` non esiste. Restano giuste per una funzione di solo calcolo da usare poi nella pagina.
- **Esercizi brevi**: «Sito con l'editor» (`sito_html`) con un sito di partenza: la pagina è già pronta, con i suoi id, e lo studente scrive `js/script.js`. Vede il risultato nell'anteprima e i controlli eseguono davvero lo script.
- **Esercizi conclusivi** delle esercitazioni: «Consegna con controllo automatico» (`consegna_auto`), con la cartella del sito, come per HTML e CSS («Editor o file» in `tracce-html.md`). Valgono gli stessi controlli.
- **Debug**: un `sito_html` con il sito di partenza che contiene l'errore. Gli errori più istruttivi sono quelli in cui «non succede niente»: id scritto male, funzione collegata con le parentesi, campo letto fuori dalla funzione, script che parte prima della pagina.
- **Lettura**: `lettura_output`, `tracciamento`, `trova_errore`, `compl_campi`, con il codice della pagina e quello dello script nella traccia. La domanda tipica: che cosa si vede dopo il clic?
- **Verifiche**: `sito_html` con `controllo: visibile` in `=== options`: come nelle altre verifiche di JavaScript il pulsante di controllo non si nasconde (`verifiche-programmazione`). Senza sito di partenza, salvo scelta del docente. Se la verifica valuta solo il JavaScript conviene proporgli la pagina già pronta (`partenza_in_verifica: sì`).

## Per il dettaglio: la traccia

- **Gli id stanno nella traccia o nel sito di partenza.** I controlli trovano gli elementi con l'id: se lo sceglie lo studente non funzionano. La traccia dice id, pagina e nome del file dello script; nomi di funzioni e variabili solo se servono.
- **Il comportamento si descrive con esempi**: «Con prezzo 200, premendo Calcola, compare 180», compreso il caso limite. Come arrivarci (`addEventListener` o `onclick`, `textContent` o `innerHTML`) si dice solo se è l'obiettivo dell'esercizio.
- **Nel «Sito con l'editor» i messaggi si scrivono nella pagina**, per esempio in un paragrafo con il suo id, non con `alert`: l'anteprima è isolata e non apre `alert`, `prompt` e `confirm`, e `localStorage` dà errore. I test li accettano, ma lo studente non vedrebbe niente. Vanno bene nelle consegne di file, che si provano nel browser.
- **La pagina si mostra con una schermata**, non con campi e pulsanti veri: la pagina del quiz è già un modulo, e un pulsante vero lo invierebbe (`tracce-html.md`, «Il risultato nel browser»).

## Per il dettaglio: i test

Un test è un elenco di passi, uno per riga: prima le azioni, poi che cosa si deve vedere. Ogni test riapre la pagina da capo.

```text
=== options
pagina: index.html
=== test 1
js_si_avvia()
=== extra
Lo script parte senza errori
=== test 3
scrivi("prezzo", 200)
clic("calcola")
mostra("risultato", 180)
=== extra
Con prezzo 200, dopo il clic su Calcola, compare 180
=== test 2
scrivi("prezzo", 100)
clic("calcola")
mostra("risultato", 100)
=== extra
Con prezzo 100 non c'è sconto (caso limite)
=== file index.html
<!DOCTYPE html>
<html>
<head>
    <title>Sconto</title>
</head>
<body>
    <h1>Calcolo dello sconto</h1>
    <label for="prezzo">Prezzo</label>
    <input type="number" id="prezzo">
    <button id="calcola">Calcola</button>
    <p id="risultato"></p>
    <script src="js/script.js"></script>
</body>
</html>
=== file js/script.js
function calcolaSconto() {
    let prezzo = Number(document.getElementById("prezzo").value);
    let totale = prezzo;
    if (prezzo > 100) {
        totale = prezzo * 0.9;
    }
    document.getElementById("risultato").textContent = "Totale: " + totale + " euro";
}

document.getElementById("calcola").addEventListener("click", calcolaSconto);
=== partenza file index.html
<!DOCTYPE html>
<html>
<head>
    <title>Sconto</title>
</head>
<body>
    <h1>Calcolo dello sconto</h1>
    <label for="prezzo">Prezzo</label>
    <input type="number" id="prezzo">
    <button id="calcola">Calcola</button>
    <p id="risultato"></p>
    <script src="js/script.js"></script>
</body>
</html>
=== partenza file js/script.js
```

- **`js_si_avvia()` per primo**, con poco peso: dice file, riga e motivo di un errore. Con lo script di partenza vuoto passa già: per questo pesa poco.
- **Un comportamento per test**, almeno due con dati diversi e un caso limite, così chi scrive il risultato a mano non passa.
- **Niente test che passano senza fare niente**: `nascosto("menu")` e `vuoto("messaggio")` da soli sono veri appena si apre la pagina. Si mettono dopo un'azione, o insieme a una cosa che cambia: `clic("apri")`, `visibile("menu")`, `clic("apri")`, `nascosto("menu")`.
- **Risultati che non si confondono**: con `mostra("risultato", 50)` passa anche «200 - 150 = 50». Si scelgono dati il cui risultato non compare già nel testo o nei dati scritti.
- **Il codice non si controlla se la traccia non lo chiede**: `js_contiene` e `js_funzione` bocciano soluzioni giuste scritte in un altro modo. Se la traccia chiede una funzione che restituisce un valore, la si chiama: `restituisce("sconto(200)", 180)`.
- **Dati casuali e finestre**: `casuali(0.1, 0.9)` fissa `Math.random()`; `rispondi("Anna")` dà le risposte a `prompt` e va scritto per primo.
- **La parte 2 esegue la soluzione** e si ferma se un test non passa. Nelle consegne di file (`consegna_auto`) invece no: prova prima gli stessi test con la soluzione in una riga `sito_html`.

## Che cosa vede lo studente

I passi fatti, il risultato e quello atteso: «Prova: scrivo «200» in prezzo, premo «Calcola». Risultato: l'elemento con id="risultato" mostra «Totale: 200 euro», invece deve mostrare «180».» Quando riconosce la causa la dice: riga dell'errore, evento non collegato, funzione collegata con le parentesi, campo letto troppo presto, modulo che ricarica la pagina, `innerHtml` al posto di `innerHTML`.

## I limiti

I controlli usano un browser simulato, che gira su Jobe. Non conosce posizioni e misure degli elementi, animazioni, disegni su `canvas`, audio, `fetch`, librerie esterne come jQuery e gli effetti `:hover` del CSS: su questi non si scrivono test. Se una pagina funziona nel browser e un controllo la boccia, è un difetto del controllo: va segnalato all'autore del plugin, e in correzione vale la pagina.
