# Righe CodeRunner e corrispondenze nella generazione dalla dashboard

Da leggere quando il quiz da generare ha domande CodeRunner (JavaScript, SQL, PHP, consegne, esercizi con controllo e siti con l'editor di HTML e CSS) o corrispondenze. Fa parte di `materiali-moodle`: il percorso, i passi della generazione e le regole generali stanno in `SKILL.md`.

**Righe CodeRunner**: la traccia è il testo della domanda, la `correzione` il feedback generale; soluzione e test stanno nel campo `coderunner` («Soluzione e test», sezioni `=== answer`, `=== test`, `=== stdin`, `=== code`, `=== preload`…), nel formato dei file `tracce-….md` di `progettazione-quiz`. `genera_quiz.py` le converte tutte da solo:

| Righe | Prototipo | Chi le scrive | Formato della riga |
|---|---|---|---|
| JavaScript | «Javascript (con prompt)», «Javascript (con gapfiller)» | `crea_xml.py` di `domande-coderunner-js`; output calcolati da Node | `tracce-javascript.md` |
| SQL | `sql_salvemini` | `crea_xml.py` di `domande-coderunner-sql`; output calcolati sul database del quiz | `tracce-sql.md` |
| PHP (`pagina_php`, debug) | `php_mysqli_sqlite` | `php_attesi.py` e `crea_xml.py --verifica` di `domande-php-mysqli-mock` | `tracce-php.md` |
| Esercizio con controllo (`esercizio_controllo`) | `css_con_test` | `da_dashboard.py` | `tracce-html.md` |
| Consegna con controllo automatico (`consegna_auto`) | `html_con_file` | `da_dashboard.py` | `tracce-consegna.md` |
| Sito con l'editor (`sito_html`) | `html_con_file` con l'interfaccia `html_sito` | `da_dashboard.py` | `tracce-html.md` |
| Sito PHP con l'editor (`sito_php`), consegna PHP (`consegna_php`) | `php_sito` | `da_dashboard.py` | `tracce-php.md` |

**Prototipi**: `css_con_test`, `html_con_file` e `php_sito` stanno in `assets/` (`prototipo-….xml`) e l'utente li importa una volta sola nella categoria dei prototipi del Moodle della scuola; hanno lo stesso template e si rigenerano con `sviluppo/prototipo-html-con-file/` del repository. I siti con l'editor vogliono anche l'interfaccia installata sul server: `interfaccia-html-sito.md`.

**Prima di scrivere la domanda** gli script eseguono la soluzione con il template del prototipo e si fermano se un controllo non passa (per il PHP serve `php` sul computer che genera); fa eccezione `consegna_auto`, in cui la soluzione è facoltativa e si controllano solo i nomi delle funzioni dei test. Leggi i loro messaggi:

- `PRELOAD`: il primo test che il codice di partenza non supera e che cosa vede lo studente; nei debug deve essere il primo errore voluto;
- `ATTENZIONE … supera già tutti i test`: il debug non ha errori visibili; un sito di partenza già completo invece ferma lo script;
- `NOTA`: la soluzione SQL produce un errore, giusto solo nelle domande sui vincoli;
- `ordine non unico`: una query giusta potrebbe non passare; si aggiunge un criterio o si cambiano i dati, le eccezioni le decide l'utente.

**Database** (SQL e PHP): sta nel campo `database` del quiz (riquadro «Database del quiz» della scaletta, script di CREATE TABLE e INSERT). Lo script costruisce il file SQLite, per le SQL pieno, solo struttura o vuoto secondo la domanda, e lo allega; nell'`.mbz` va in `files.xml` e `files/`. Alle domande PHP con il database `da_dashboard.py` aggiunge in fondo al testo il riquadro «N.B. questa è una simulazione», e a quelle `pagina_php` anche la normalizzazione dell'output e `FakeDB::configure`. Dove manca il client `sqlite3` lo sostituisce `sqlite3_cli.py`, con gli stessi messaggi verificati su Jobe.

**Controlli con peso** (`esercizio_controllo`, consegne, siti): un test per controllo, con il peso scritto nella riga. Mai 0: Moodle dà «Division by zero» quando lo studente preme Controlla.

**Controlli nascosti** (`controllo: nascosto`, predefinito nelle verifiche): toglie il pulsante Verifica (`hidecheck` 1). Il «Mostra feedback» di CodeRunner (`displayfeedback`) resta sempre 1, «Mostra sempre», con i controlli visibili o nascosti e in tutti i quiz: senza pulsante lo studente non vede i controlli durante la prova (provato in Moodle), li vede quando può aprire la revisione, e il docente li vede sempre. **Mai 2** («Forza nascondi»), che li toglie anche al docente, e **mai 0** («Impostato dal quiz»), che obbligherebbe ad accendere il feedback specifico per tutte le domande.

**Siti con l'editor**: la soluzione è il sito costruito dalle sezioni `=== file`, `=== cartella`, `=== immagine`; il sito di partenza (`=== partenza …`) va nel codice di partenza, nelle verifiche solo per scelta del docente. Le **immagini fornite** stanno nella traccia (quelle che mancano lo script le aggiunge in fondo) e tra i file di supporto: il file lo prende `allega_immagini.py` dalla cartella `--immagini`.

**Siti PHP**: con `tollerante: sì` (predefinito fuori dalle verifiche) il template abbina pagine e campi dello studente; con `database: nome` il database è allegato alla domanda; con `anteprima_php: sì` l'anteprima dell'editor esegue le pagine su Jobe e riceve anche lo script SQL. La facciata di mysqli nel template è una copia di quella di `prototipo-sqlite-template.php`: si modifica solo lì, e `crea_prototipo.py` la ricopia.

**Consegne**: allegato obbligatorio con il nome esatto e, per lo `.zip`, fino a 10 MB. Nelle consegne PHP delle esercitazioni il feedback generale ha in fondo «Una soluzione possibile», file per file.

**Corrispondenze**: `crea_xml.py` non le gestisce; dalla dashboard le scrive direttamente `da_dashboard.py` (righe `elemento <-> corrispondenza` della traccia, convenzione in `formato-consegna.md` di `progettazione-quiz`) e finiscono nell'XML e nell'`.mbz`. Fuori dalla dashboard, per una corrispondenza isolata, scrivi la riga nella forma della dashboard e passa da `da_dashboard.py`, oppure scrivi l'XML copiando la struttura di `domanda_match`.

Se una riga CodeRunner ha «Soluzione e test» vuoto o incompleto, o un quiz con domande SQL o PHP non ha il database, scrivilo tu in parte 1 (`progettazione-quiz`, database con `database-didattici`) prima di generare.

## I passi di `genera_quiz.py`

`genera_quiz.py` esegue in fila, fermandosi al primo errore:
1. `da_dashboard.py` → `specifica.txt`, `specifica-js.txt` (righe CodeRunner JavaScript), `specifica-sql.txt` (righe CodeRunner SQL, con i database del quiz), `specifica-php.txt` (righe CodeRunner PHP, con i database del quiz), `impaginazione.json`;
2. `crea_xml.py` → le domande non CodeRunner;
3. `crea_xml.py` di `domande-coderunner-js` → le domande CodeRunner JavaScript (gli output attesi li calcola Node);
   `crea_xml.py` di `domande-coderunner-sql` → le domande CodeRunner SQL (costruisce i file SQLite, calcola gli output e allega il database a ogni domanda);
   `php_attesi.py` e `crea_xml.py --verifica` di `domande-php-mysqli-mock` → le domande CodeRunner PHP (gli output attesi si calcolano eseguendo la soluzione con PHP e il template del prototipo; se manca il client `sqlite3` lo sostituisce `sqlite3_cli.py`);
   (esercizi HTML e CSS e corrispondenze li scrive direttamente `da_dashboard.py` in `domande-dirette.xml`);
4. `unisci_xml.py` → `<nome>.xml`;
5. `controlla_xml.py`;
6. `crea_mbz.py` → `<nome>.mbz`.

Tutti gli script stanno in `scripts/` di `materiali-moodle`; le cartelle `scripts/` di `domande-coderunner-js`, `domande-coderunner-sql` e `domande-php-mysqli-mock` le cerca da solo accanto a quella skill (o `--js=`, `--sql=`, `--php=CARTELLA`). Tutti i tipi di domanda del catalogo arrivano all'XML e all'`.mbz`.
