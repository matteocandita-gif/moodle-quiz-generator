# Moodle: quiz generator

Plugin per Claude che prepara i quiz Moodle di informatica del triennio SIA: esercitazioni con spiegazione, verifiche di programmazione e di teoria, ripassi. Chi insegna un'altra materia può nascondere la programmazione e creare i suoi tipi di quiz. Si parte da una richiesta a parole; Claude propone la scaletta e scrive le domande in una dashboard dove le rivedi e le approvi; alla fine ricevi il backup `.mbz` del quiz, da ripristinare nel corso Moodle con pagine, sezioni, punti e impostazioni già a posto.

Crea anche le **tracce di progettazione** di database per le quinte, con difficoltà regolabile, soluzione, Word della verifica con griglia e HTML per Moodle, nella pagina «Tracce di progettazione».

Contiene anche le **mappe dei prerequisiti**: un argomento scomposto in competenze collegate da prerequisiti, che in Moodle diventa un'attività in cui ogni studente spunta ciò che sa fare e tu vedi il riepilogo della classe.

Le domande coprono Cloze, risposta multipla, vero/falso, risposta breve, aperta, corrispondenza e CodeRunner JavaScript, SQL, PHP, HTML e CSS, compreso un piccolo sito scritto dentro Moodle con un editor (file, cartelle, immagini, anteprima), adatto alle verifiche con Safe Exam Browser. Le domande CodeRunner arrivano con gli output attesi già calcolati eseguendo la soluzione, e quelle SQL e PHP con il database allegato.

## Che cosa serve

- Un account Claude a pagamento (Pro o superiore): i plugin non ci sono nel piano gratuito.
- L'esecuzione del codice attiva nelle impostazioni di Claude: le skill usano script per costruire XML e backup.
- Il Moodle della scuola, con i prototipi CodeRunner già installati (`sql_salvemini`, `php_mysqli_sqlite`, `html_con_file`, `css_con_test`, `php_sito`, «Javascript (con prompt)», «Javascript (con gapfiller)») e, per i siti scritti con l'editor, l'interfaccia `html_sito` di CodeRunner (la installa l'amministratore con lo script nella skill `materiali-moodle`). Su un altro Moodle le domande CodeRunner vanno adattate.
- Per le copie PDP delle verifiche: una banca delle domande in Moodle con le riduzioni e le dichiarazioni. Se la tua scuola non ne ha una condivisa, il plugin contiene il file per crearla (nella [guida](GUIDA.md), «Studenti con PDP»).
- Per l'avvio automatico dei quiz dalla dashboard: il connettore Claude Code Remote e le attività programmate. Senza, tutto funziona lo stesso: il pulsante «Inizia» ti dà una frase da incollare in chat.

## Installazione

1. In Claude apri **Customize** → **Plugins** (in alcune versioni dell'app **Plugins** è direttamente nella barra laterale), poi **Add** → **Add marketplace**, e scrivi l'indirizzo del repository: `matteocandita-gif/moodle-quiz-generator`.
2. Nella scheda **Discover** scegli «Moodle: quiz generator» e premi **Add**.
3. In una chat nuova scrivi «installa la dashboard dei quiz» (oppure usa il comando `installa-dashboard`). Claude pubblica la tua dashboard «Bozze dei quiz», privata, crea l'attività che avvia i quiz e ti chiede che cosa insegni.
4. Apri la dashboard dal link che ti dà Claude. La prima volta che premi «Inizia», la pagina ti chiede di autorizzare il connettore Claude Code Remote: accetta.

Gli aggiornamenti arrivano dal repository: nella scheda del marketplace usa **Check for updates**, oppure attiva **Sync automatically**. Se una versione nuova cambia la pagina della dashboard, Claude ti propone di aggiornarla: i tuoi quiz restano.

## Il percorso di un quiz

```mermaid
flowchart LR
  A["Nuovo quiz<br/>(dashboard)"] --> B["Scaletta<br/>scritta da Claude"]
  B --> C{"La approvi?"}
  C -- correggi o commenta --> B
  C -- sì --> D["Dettaglio:<br/>tracce, correzioni,<br/>soluzioni e test"]
  D --> E{"Lo approvi?"}
  E -- correggi o commenta --> D
  E -- sì --> F["Generazione:<br/>Moodle XML e .mbz"]
  F --> G["Ripristino<br/>nel corso Moodle"]
```

1. **Nuovo quiz.** Nella dashboard: tipo di quiz, titolo, classe, argomento, categoria Moodle, tempo e la richiesta a parole; lezione o codice sono facoltativi. «Inizia» avvia una sessione di Claude che scrive la scaletta.
2. **Scaletta.** Una riga per pagina o domanda, con tipologia, punti, minuti e pagina del quiz. La rivedi nella vista Scaletta, correggi, commenti, approvi.
3. **Dettaglio.** In chat chiedi a Claude di scrivere il dettaglio: il testo di ogni domanda come lo vedrà lo studente, la correzione, le soluzioni e i test delle CodeRunner. Lo rivedi nella vista Dettaglio e lo approvi.
4. **Generazione.** In chat: «genera il quiz». Ricevi il backup `.mbz` (e, se serve, il Moodle XML delle domande).
5. **Ripristino.** Nel corso Moodle: Ripristina → carica il file → ripristina in questo corso, unendo.

La guida per l'uso di tutti i giorni è in [GUIDA.md](GUIDA.md).

## Tipi di quiz

| Sigla | Tipo | In breve |
|---|---|---|
| LIB | Libero (senza preset) | Nessuna regola prefissata: tipi, numero di domande, punti e tempi li decide la richiesta |
| ED | Esercitazione con spiegazione | Spiegazione dentro il quiz, poi esercizi guidati e finali |
| EDT | Esercitazione con spiegazione, solo teoria | Pagine di spiegazione seguite da domande di comprensione, senza codice |
| SD | Esercitazione con studio e domande sequenziale | Teoria a parti brevi da studiare, una per nucleo; dopo ogni parte domande chiuse su definizioni e dettagli e un'aperta sull'esposizione del concetto generale; senza tornare indietro, risposte dopo la consegna |
| V | Verifica di programmazione | Con voto: parte base e parte avanzata, varianti per tag |
| VT | Verifica teorica | Con voto, per livelli di Bloom |
| RT | Ripasso teorico | Senza voto: risposte e spiegazioni visibili subito |
| EP | Esercitazione pratica | Solo esercizi, senza spiegazione, tipica per casa |
| ER | Esercitazione complessiva di ripasso | Rispiega gli argomenti dell'anno prima |

Le regole didattiche (punti, tempi, struttura delle verifiche, stile delle domande, versioni per studenti con PDP) sono predefinite. Puoi cambiarle per un quiz solo, scrivendolo nella richiesta, o per tutti i tuoi quiz, dicendolo in chat («d'ora in poi…») o dalla pagina, in «Personalizza». Lì crei anche i tuoi tipi di quiz e, se non insegni informatica, nascondi la programmazione. Vedi «Le tue preferenze» e «I tuoi tipi di quiz» nella [guida](GUIDA.md).

## Che cosa contiene

| Skill | Che cosa fa |
|---|---|
| `progettazione-quiz` | Punto di partenza di ogni quiz: tipo, scaletta e tracce nella dashboard |
| `materiali-moodle` | Dal database della dashboard al Moodle XML e al backup `.mbz`; domande singole, pagine di teoria, lettura e importazione di backup |
| `verifiche-programmazione` | Regole delle verifiche di programmazione JavaScript, SQL, PHP, HTML e CSS |
| `domande-coderunner-js` | Domande CodeRunner JavaScript |
| `domande-coderunner-sql` | Domande CodeRunner SQL, con il database SQLite allegato |
| `domande-php-mysqli-mock` | Domande CodeRunner PHP con database simulato |
| `database-didattici` | Database di prova coerenti in tre taglie, per CodeRunner e phpMyAdmin, con un catalogo |
| `diagrammi-er` | Progettazione nella notazione del libro, da una descrizione testuale: diagramma E/R (file draw.io e PNG), schema relazionale, documentazione, soluzione completa in HTML o Word |
| `tracce-progettazione` | Tracce di progettazione di database da dare agli studenti: preset di difficoltà, query mirate, note per il docente, Word della verifica con griglia e copia PDP, HTML per Moodle; la dashboard «Tracce di progettazione» con la soluzione |
| `mappe-prerequisiti` | Mappe dei prerequisiti per l'autovalutazione: l'editor «Mappe dei prerequisiti» e il backup `.mbz` dell'attività Database |
| `correzione-verifiche` | Correzione di una verifica svolta: dall'export delle risposte, punteggi e commenti proposti domanda per domanda, codice rieseguito con i test, dashboard «Correzione verifiche» con vista per domanda e per studente, controllo automatico delle possibili copiature, tabella dei voti |

Il comando `installa-dashboard` installa o aggiorna la dashboard, `installa-mappe` l'editor delle mappe, `installa-tracce` la pagina delle tracce. Le pagine installate sono collegate da una barra in cima, per passare dall'una all'altra.

Le skill si usano anche da sole, fuori dalla dashboard: «una Cloze sulle JOIN», «un esercizio sui cicli while da correggere in automatico», «un database con tre tabelle per una lezione in phpMyAdmin», «disegna lo schema E/R della biblioteca», «risolvi questa traccia di progettazione», «una traccia di progettazione di livello intermedio per la verifica della 5R», «una mappa dei prerequisiti su HTML per le quarte», «correggi la verifica V5R · 5Q» (dopo averla caricata con «Nuova correzione»).

## Autore e licenza

Matteo Candita. Le novità di ogni versione sono in [CHANGELOG.md](CHANGELOG.md).

Licenza [CC BY-NC-ND 4.0](LICENSE): puoi usare il plugin e condividerlo così com'è, citando l'autore, per scopi non commerciali; non puoi distribuirne versioni modificate. Segnalazioni e proposte sono benvenute, ma le modifiche al repository le fa solo l'autore.
