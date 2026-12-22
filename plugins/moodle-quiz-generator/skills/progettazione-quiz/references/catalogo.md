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
| `multipla` | Risposta multipla (una giusta) | Concetti | Risposta multipla | V VT RT ED EDT ER SD |  |  |
| `crocette` | Risposta multipla (più giuste) | Concetti | Risposta multipla | V VT RT ED EDT ER SD |  |  |
| `breve` | Risposta breve | Concetti | Risposta breve | VT RT ED EDT ER SD | solo con una risposta giusta senza varianti |  |
| `corrispondenza` | Corrispondenza | Concetti | Corrispondenza | VT RT ED EDT ER SD |  |  |
| `cloze_testo` | Completamento di testo | Concetti | Cloze | V VT RT ED EDT EP ER |  |  |
| `ordine` | Metti in ordine | Concetti | Cloze | VT RT ED EDT ER |  |  |
| `teoria_aperta` | Teoria a risposta aperta | Concetti | Aperta | V VT RT ED EDT ER SD | su una pagina da sola, o con l'esercizio a cui si riferisce; correzione manuale (0 punti nelle esercitazioni) |  |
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

Servono a scegliere. Come si scrive ogni domanda è in `regole-comuni.md`, `formato-consegna.md` e nei file `tracce-….md`.

- **Pagine** (`istruzioni`, `comelavoriamo`, `paginablocco`): domande `description` dentro il quiz, mai l'attività Pagina del corso. Senza punti.
- **Risposta breve**: solo quando la risposta giusta è una e non ha sinonimi, sigle o forme estese da accettare. Se le risposte accettabili sono più d'una, meglio una risposta multipla.
- **Metti in ordine**: solo se l'ordine non si ricava dal buon senso senza aver letto la pagina.
- **Risposta multipla**: `multipla` con una sola giusta, `crocette` quando le affermazioni vere sono più d'una. «Trova l'errore» è una risposta multipla: con un errore solo `( )`, con più errori `[x]` / `[ ]` (la tipologia resta `trova_errore`).
- **Domande chiuse e Cloze nelle verifiche di programmazione** (V): ammesse, soprattutto per leggere il codice in HTML e CSS; la teoria in JavaScript, SQL e PHP resta di norma a risposta aperta (`verifiche-programmazione`).
- **Completamento a campi** (`compl_campi`) e **esempio guidato** (`guidato`): Cloze con i campi dentro il codice. Ogni campo vale di norma 1 punto, quindi i punti della riga e il numero dei campi vanno insieme: cambiare i punti vuol dire cambiare i campi.
- **Esempio svolto da leggere** (`esempio_svolto`), **tracciamento**, **lettura dell'output**: Cloze di lettura, con risposte brevi, numeri e menù a tendina.
- **Dal risultato al codice** (HTML): non è una tipologia a sé, ma una `multipla` o una `lettura_output` (`tracce-html.md`, «Dal risultato al codice»).
- **Pagina con il controllo**: non è una tipologia a sé, ma un `cloze_testo` con i passi di una preparazione e un campo che si riempie solo dopo averli fatti (`tracce-pagine.md`, «Pagine che chiedono di fare qualcosa»).
- **Codice non eseguibile**: in `teoria_aperta`, `debug_motivazione`, `tracciamento`, `lettura_output`, `trova_errore` il codice della traccia esce non eseguibile da solo (`formato-consegna.md`, «Codice da leggere»). L'esempio svolto no: è un riferimento che gli studenti usano.
- **Codice parziale** (`scrittura_scheletro`): lo studente trova già una parte del codice nella casella (una funzione da usare, uno scheletro da riempire, dati preparati), nella sezione `=== preload`. Si distingue dal completamento eseguito (gapfiller, spazi da riempire) perché la casella è libera.
- **Esercizio libero** (`esercizio_libero`): risposta aperta a correzione manuale, con criteri e punti per criterio nella «Correzione», per le risposte senza codice.
- **Consegne di file e siti**, secondo il tipo di quiz:

| Che cosa fa lo studente | Verifica | Esercitazione |
|---|---|---|
| scrive pagine e siti HTML e CSS dentro la domanda, con l'anteprima | `sito_html`, controlli nascosti | `sito_html`, esercizi brevi da un sito di partenza, controlli visibili |
| scrive una regola CSS o un pezzo di HTML nella casella, senza anteprima | `esercizio_controllo`, controllo nascosto | `esercizio_controllo`, controllo visibile |
| consegna file HTML e CSS fatti sul suo computer | `consegna_file` (correzione a mano) | `consegna_auto` (controlli, il voto arriva alla consegna) |
| scrive pagine HTML e PHP dentro la domanda, anche con un database | `sito_php`, controllo esatto | `sito_php`, controllo tollerante |
| consegna un sito PHP fatto con XAMPP | — | `consegna_php` |

- **JavaScript sulla pagina** (DOM): non è una tipologia a sé, ma un `sito_html` o una `consegna_auto` con i test che eseguono lo script (`tracce-dom.md`). Le tipologie CodeRunner JS non hanno la pagina.
- **CodeRunner** (righe con «CodeRunner» nel tipo): la traccia si scrive senza campi Cloze né opzioni; soluzione e test vanno nel campo `coderunner`. SQL e PHP hanno il database del quiz.
