# Catalogo delle tipologie

È lo stesso catalogo della dashboard (`CAT_RAW` nel sorgente): se cambia qui, va cambiato anche lì, e in `da_dashboard.py` (dizionario `CATALOGO`, insiemi delle CodeRunner e `PREFISSI_CR`).

Oltre a queste, il docente può avere tipologie sue (`mia-…`), varianti con nome di una di queste: `tipologie-personali.md`.

Colonne: **id** è il valore del campo `tipologia` della riga; **Tipo Moodle** decide come la riga diventa domanda; **Tipi di quiz** dice in quali preset è prevista (sigle in `preset.md`), e fuori da quelli la dashboard dà un avviso; **Prefisso** entra nel nome Moodle (`L<lezione> - <pos> - <prefisso>: <titolo>`; nelle verifiche, che hanno un codice al posto del numero di lezione, `V5R - <pos> - <prefisso>: <titolo>`).

| id | Tipologia | Famiglia | Tipo Moodle / strumento | Tipi di quiz | Note | Prefisso del nome |
|---|---|---|---|---|---|---|
| `istruzioni` | Istruzioni | Pagine | Descrizione | V VT | pagina |  |
| `comelavoriamo` | Come lavoriamo oggi | Pagine | Descrizione | ED EDT EP ER | pagina |  |
| `paginablocco` | Pagina del blocco | Pagine | Descrizione | ED EDT ER SD | pagina | Spiegazione (Ripasso in RT ed ER, Teoria in SD) |
| `vf` | Vero/falso | Concetti | Vero/falso | VT RT ED EDT ER SD |  |  |
| `multipla` | Risposta multipla (una giusta) | Concetti | Risposta multipla | VT RT ED EDT ER SD |  |  |
| `crocette` | Risposta multipla (più giuste) | Concetti | Risposta multipla | VT RT ED EDT ER SD |  |  |
| `breve` | Risposta breve | Concetti | Risposta breve | VT RT ED EDT SD | solo con una risposta giusta senza varianti |  |
| `corrispondenza` | Corrispondenza | Concetti | Corrispondenza | VT RT ED EDT ER SD |  |  |
| `cloze_testo` | Completamento di testo | Concetti | Cloze | VT RT ED EDT ER |  |  |
| `ordine` | Metti in ordine | Concetti | Cloze | VT RT ED EDT |  |  |
| `teoria_aperta` | Teoria a risposta aperta | Concetti | Aperta | V VT RT SD | su una pagina da sola, correzione manuale |  |
| `esempio_svolto` | Esempio svolto da leggere | Lettura del codice | Cloze | ED ER |  | Esempio svolto |
| `tracciamento` | Tracciamento | Lettura del codice | Cloze | V RT ED EP ER |  | Tracciamento |
| `lettura_output` | Lettura dell'output | Lettura del codice | Cloze | V RT ED EP ER |  | Tracciamento |
| `trova_errore` | Trova l'errore | Lettura del codice | Risposta multipla | V RT ED EP ER |  | Trova l'errore |
| `compl_campi` | Completamento a campi | Completamento | Cloze | ED EP ER |  | Completamento |
| `guidato` | Esempio guidato | Completamento | Cloze | ED ER |  | Esempio guidato |
| `compl_eseguito` | Completamento eseguito | Completamento | CodeRunner JS (gapfiller) | ED EP ER | su una pagina da sola | Completamento |
| `scrittura_scheletro` | Codice parziale | Completamento | CodeRunner JS, PHP | ED EP ER | su una pagina da sola | Scrivere |
| `debug_msg` | Debug con messaggi | Debugging | CodeRunner JS, SQL, PHP | ED EP ER | su una pagina da sola | Debug |
| `debug_silenzioso` | Debug silenzioso | Debugging | CodeRunner JS, SQL, PHP | ED EP ER | su una pagina da sola | Debug |
| `debug_motivazione` | Debug con motivazione | Debugging | Aperta | V | su una pagina da sola, correzione manuale | Debug |
| `prog_completo` | Programma completo | Scrittura con correzione automatica | CodeRunner JS | V ED EP ER | su una pagina da sola | Scrivere |
| `funzione` | Funzione | Scrittura con correzione automatica | CodeRunner JS | V ED EP ER | su una pagina da sola | Scrivere |
| `prog_dati` | Programma su dati dati | Scrittura con correzione automatica | CodeRunner JS | ED EP ER | su una pagina da sola | Scrivere |
| `prog_random` | Programma con valori casuali | Scrittura con correzione automatica | CodeRunner JS | ED EP | su una pagina da sola | Scrivere |
| `query` | Query | Scrittura con correzione automatica | CodeRunner SQL | V ED EP ER | su una pagina da sola | Scrivere |
| `create_tabelle` | Creazione di tabelle | Scrittura con correzione automatica | CodeRunner SQL | V ED EP | su una pagina da sola | Scrivere |
| `query_due_passi` | Query in due passi | Scrittura con correzione automatica | CodeRunner SQL | ED EP | su una pagina da sola | Scrivere |
| `vincoli` | Vincoli di integrità | Scrittura con correzione automatica | CodeRunner SQL | ED | su una pagina da sola | Esercizio |
| `pagina_php` | Pagina PHP con database | Scrittura con correzione automatica | CodeRunner PHP | V ED EP ER | su una pagina da sola | Scrivere |
| `esercizio_libero` | Esercizio libero | Altro | Aperta | V ED EP ER | su una pagina da sola, correzione manuale | Esercizio libero |
| `consegna_file` | Consegna di un file | Altro | Aperta (solo file allegato) | V | su una pagina da sola, correzione manuale | Consegna |
| `consegna_auto` | Consegna con controllo automatico | Altro | CodeRunner html_con_file (file allegato) | ED EP ER | su una pagina da sola | Consegna |
| `sito_html` | Sito con l'editor | Altro | CodeRunner html_con_file con l'interfaccia html_sito (editor del sito con anteprima, controlli automatici) | V ED EP ER | su una pagina da sola | Sito |
| `sito_php` | Sito PHP con l'editor | Altro | CodeRunner php_sito con l'interfaccia html_sito (pagine HTML e PHP, PHP eseguito davvero) | V ED EP ER | su una pagina da sola | Sito PHP |
| `consegna_php` | Consegna PHP (.zip) | Altro | CodeRunner php_sito con lo .zip allegato (sito fatto con XAMPP, PHP eseguito davvero) | ED EP ER | su una pagina da sola | Consegna PHP |
| `esercizio_controllo` | Esercizio con controllo (CSS o HTML) | Altro | CodeRunner css_con_test (casella con controlli automatici) | V ED EP ER | su una pagina da sola | Scrivere |
| `campo_prova` | Campo di prova | Altro | CodeRunner SQL | V EP | su una pagina da sola | Campo di prova |

## Note sulle tipologie

- **Pagine** (`istruzioni`, `comelavoriamo`, `paginablocco`): domande `description` dentro il quiz, mai l'attività Pagina del corso. Senza punti. Si scrivono già nella forma finale, in seconda persona plurale, con i riquadri.
- **Risposta breve**: solo quando la risposta giusta è una e non ha sinonimi, sigle o forme estese da accettare; gli errori prevedibili si scrivono come opzioni sbagliate con il loro feedback. Se le risposte accettabili sono più d'una, meglio una risposta multipla.
- **Metti in ordine**: solo se l'ordine non si ricava dal buon senso senza aver letto la pagina.
- **Risposta multipla**: due varianti, una sola giusta (`multipla`, `( )`) o più giuste (`crocette`, `[x]` / `[ ]`). La seconda si usa quando le affermazioni vere sono più d'una, con un'opzione per affermazione: mai una risposta singola con opzioni che ne mettono insieme diverse. «Trova l'errore» è una risposta multipla: con un errore solo `( )`, con più errori `[x]` / `[ ]` (la tipologia resta `trova_errore`). Con più risposte giuste: 2 giuste e 2 sbagliate oppure 3 giuste e 3 sbagliate; le sbagliate senza percentuale prendono da sole una penalità che sommata fa −100%, così chi spunta tutto prende 0 (penalità diverse si scrivono a mano, `[ -50%]`, e le altre sbagliate si dividono quello che manca: la somma resta −100%); la traccia dice «Seleziona tutte le risposte corrette», perché l'istruzione standard di Moodle è nascosta; la `correzione` (feedback generale) riporta la soluzione completa. Un'alternativa ugualmente corretta in programmazione (per esempio la concatenazione dove noi interpoliamo) non è mai un'opzione sbagliata.
- **Completamento a campi** (`compl_campi`) e **esempio guidato** (`guidato`): Cloze con i campi dentro il codice. In HTML un campo non può contenere un tag: il campo contiene il nome del tag, parentesi angolari e barra sono già scritte nel codice. Nei completamenti ogni campo vale di norma 1 punto, quindi i punti della riga e il numero dei campi vanno insieme: cambiare i punti vuol dire cambiare i campi.
- **Dal risultato al codice** (HTML): non è una tipologia a sé. Lo studente vede il risultato in un blocco ```` ```html risultato ```` e risale al codice: `multipla` con quattro codici quasi uguali nelle opzioni (letture più complesse) oppure Cloze di lettura (`lettura_output`) con menù e risposte brevi sugli elementi che si vedono (riconoscimento semplice, per esempio i tipi di campo in una schermata di form). La scelta tra le due si fa volta per volta, secondo quanto conta la lettura del codice.
- **Pagina con il controllo** (un `cloze_testo`, non una tipologia a sé): i passi di una preparazione (cartella, file, strumento) e una sezione `### Il controllo` con un campo che si riempie solo dopo averli fatti, per esempio l'indirizzo del file copiato dalla barra del browser e controllato con l'asterisco (`*sito-scuola/pagine/orari.html`). Regola in `tracce-pagine.md`, «Pagine che chiedono di fare qualcosa».
- **Esempio svolto da leggere** (`esempio_svolto`), **tracciamento**, **lettura dell'output**: Cloze di lettura, con risposte brevi, numeri e menù a tendina.
- **Codice non eseguibile**: nelle domande di lettura (`teoria_aperta`, `debug_motivazione`, `tracciamento`, `lettura_output`, `trova_errore`) il codice della traccia esce non eseguibile, con caratteri sosia invisibili («Codice da leggere» in `formato-consegna.md`). L'esempio svolto no: è un riferimento che gli studenti usano.
- **Esercizio libero** (`esercizio_libero`): risposta aperta a correzione manuale, con criteri e punti per criterio nella «Correzione», per le risposte senza codice.
- **Consegna di un file** (`consegna_file`), solo nelle verifiche: domanda aperta senza campo di testo, con un file da caricare (uno, obbligatorio; di norma `.html`, `.htm` o `.css`, altri tipi riga per riga con `tipi: .zip` in `=== options` del campo «Soluzione e test», nella dashboard «Opzioni della consegna»: per esempio la cartella di un sito compressa). Serve a verificare che lo studente abbia davvero creato il file nel suo computer, per esempio la pagina dell'esempio svolto. Nella traccia: che cosa deve contenere il file, come si chiama, come caricarlo; nella `correzione` i criteri, che vanno a chi corregge.
- **Consegna con controllo automatico** (`consegna_auto`): nelle esercitazioni ogni consegna di file (una pagina `.html` o la cartella del sito in `.zip`). Lo studente carica il file, preme **Controlla** e vede che cosa c'è e che cosa manca; il voto arriva alla consegna e attesta che il file c'è ed è in ordine, non che il lavoro sia corretto. Regole, nome del file, controlli e formato di «Soluzione e test» in `tracce-consegna.md`.
- **Sito con l'editor** (`sito_html`): lo studente crea cartelle e file del sito dentro la domanda, con l'editor del sito (interfaccia `html_sito` di CodeRunner) e l'anteprima delle pagine, e mette nel sito le immagini fornite; il sito si controlla con gli stessi controlli della consegna con controllo automatico. È la tipologia degli **esercizi di scrittura delle verifiche di HTML e CSS** (controllo nascosto, niente file del computer dentro SEB); nelle esercitazioni è la tipologia degli esercizi brevi, da un sito di partenza e con il controllo visibile. Formato in `tracce-html.md`.
- **Sito PHP con l'editor** (`sito_php`): lo stesso editor, con pagine HTML e PHP: per esempio la pagina con il modulo e la pagina PHP che riceve i dati. Il prototipo `php_sito` esegue davvero le pagine PHP con i dati dei test (`$_GET`, `$_POST`), anche inviando il modulo dello studente, e confronta quello che stampano con la soluzione. Con l'opzione `database` le pagine usano mysqli su un database del quiz (query eseguite su SQLite, come in `pagina_php`), e i controlli possono guardare anche le tabelle dopo un invio. Nelle esercitazioni il controllo è **tollerante** (nomi di pagine e campi dello studente, uscita confrontata sulle parole o sui soli dati di `cerca=`). Formato in `tracce-php.md`.
- **Consegna PHP (.zip)** (`consegna_php`), solo nelle esercitazioni: lo stesso controllo del sito PHP, ma lo studente fa il sito con XAMPP e carica la cartella compressa in `.zip`. Formato in `tracce-php.md`.
- **Esercizio con controllo** (`esercizio_controllo`): lo studente scrive nella casella un foglio di stile (una o più regole CSS) oppure codice HTML (un tag con l'attributo `style`, una piccola pagina con il `<style>`), e i controlli del prototipo `css_con_test` (gli stessi della consegna con controllo automatico) dicono se è scritto bene e se c'è quello che la traccia chiede, con il numero di riga. Domanda per domanda il controllo è **visibile** (pulsante Verifica e tabella dei controlli: lo studente corregge da solo) o **nascosto** (punteggio alla consegna, come in una verifica). Il voto arriva subito, quindi vale punti anche nelle esercitazioni. Formato in `tracce-html.md`.
- **Codice parziale** (`scrittura_scheletro`): esercizio di scrittura con il prototipo «con prompt» in cui lo studente trova già una parte del codice nella casella (per esempio la definizione di una funzione da usare, uno scheletro da riempire, dati già preparati), nella sezione `=== preload` di «Soluzione e test». Si distingue dal completamento eseguito (gapfiller, spazi da riempire) perché la casella è libera e si può scrivere qualsiasi codice.
- **Corrispondenza**: righe `elemento <-> corrispondenza`, con le risposte in più come righe `<-> …` (convenzione in `formato-consegna.md`). La scrive direttamente `da_dashboard.py` (`crea_xml.py` non la gestisce) e va nell'XML e nell'.mbz. Come le altre domande di comprensione, non deve risolversi perché due parole stanno vicine nella pagina di spiegazione.
- **CodeRunner** (righe con «CodeRunner» nel tipo): la traccia si scrive come le altre, senza campi né opzioni; soluzione e test vanno nel campo `coderunner` («Soluzione e test», vedi `formato-consegna.md`). Le **JavaScript**, le **SQL** e le **PHP** (prototipo `php_mysqli_sqlite`) le converte `genera_quiz.py` con `domande-coderunner-js`, `domande-coderunner-sql` e `domande-php-mysqli-mock`; le **consegne con controllo automatico**, gli **esercizi con controllo** e i **siti con l'editor** (HTML e CSS) li scrive direttamente `da_dashboard.py`. Finiscono tutti nell'XML e nell'.mbz, con il database del quiz allegato alle SQL e alle PHP.
