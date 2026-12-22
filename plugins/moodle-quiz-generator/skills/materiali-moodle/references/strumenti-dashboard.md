<!-- COPIA di progettazione-quiz/references/strumenti-dashboard.md: non modificarla qui. Si rigenera con sviluppo/strumenti/allinea_copie.py dalla radice del repository. -->
# Gli strumenti delle pagine e del database

Le skill del plugin leggono e scrivono le pagine dell'utente («Bozze dei quiz», «Correzione verifiche», «Tracce di progettazione», «Mappe dei prerequisiti», «Database didattici»). Gli strumenti per farlo cambiano nome secondo l'app: qui c'è una riga per operazione. Se uno strumento non è caricato, cercalo con `ToolSearch` prima di dire che manca.

Nelle skill le operazioni sul database hanno nomi generici: `list`, `get`, `query` per leggere; `set`, `update`, `delete` e `batch` (più scritture insieme) per scrivere; «**su file**» quando i dati servono agli script.

| Operazione | Strumenti `db_…` e simili (server `claude-artifacts`) | Strumenti `Artifact…` |
|---|---|---|
| Trovare una pagina per titolo | `list_artifacts` con `query` (dà lo `slug`) | `Artifact` `list` (dà l'`url`) |
| Leggere la pagina pubblicata | `read_artifact`; per la sola versione basta la parte con `VERSIONE_PAGINA` (`offset`, `limit`) | `Artifact` `read` |
| Pubblicare o aggiornare una pagina | `publish_files` con il file come `index.html` (`base_version` da `get_artifact`; `capabilities` solo la prima volta o se cambiano) | `Artifact` con `file_path` |
| Leggere dal database | `db_list`, `db_get`, `db_query` | `ArtifactData` `list`, `get`, `query` |
| Salvare **su file** | `db_list` e `db_get` con `as_file: true`, poi `dati_dashboard.py` | `ArtifactData` con `out_dir` |
| Scrivere nel database | `db_write`; da file `db_write_files` | `ArtifactData` `set`, `update`, `batch` (con `file_path`) |
| Versione per scrivere | `ifVersion` | `if_version` |
| Commenti | `read_comments`, `reply_comment`, `resolve_comment` | `ArtifactComments` |
| Immagini della pagina | `upload_asset`, `read_asset`, `delete_asset` | `Artifact` con `asset: true` |

Un documento ha un percorso: `quiz/<id>/domande/r05`. Con `db_…` si dà intero (`path`); con `ArtifactData` si divide in `collection` (`quiz/<id>/domande`) e `doc_id` (`r05`).

## Salvare su file

Non ricopiare mai a mano le righe del database: si perdono pezzi e si consuma la conversazione. Per dare i dati agli script:

1. Chiama `db_list` (una collezione) o `db_get` (un documento) con `as_file: true`. I dati non passano dalla conversazione: la risposta dice dove è stato salvato il file.
2. Metti insieme i file in una cartella di esportazione:
   ```
   python3 scripts/dati_dashboard.py EXPORT quiz/<id>=FILE1 quiz/<id>/domande=FILE2 impostazioni=FILE3
   ```
   `dati_dashboard.py` sta in `scripts/` di `materiali-moodle`, `correzione-verifiche` e `tracce-progettazione`. A sinistra dell'uguale c'è il percorso chiesto allo strumento. Controlla che i numeri stampati siano i `count` delle risposte. Non lanciare più di quattro letture insieme: oltre, alcune sono rifiutate («rate limit»), e vanno ripetute dopo qualche secondo. Se `nextCursor` non è vuoto, leggi anche le pagine dopo e dai tutti i file nello stesso comando.
3. Passa EXPORT agli script.

`impostazioni` si legge tutta in una volta: contiene depositi, Safe Exam Browser, note, PDP, aiuti dell'editor e preferenze, e gli script prendono ciò che serve.

Con `ArtifactData` basta `out_dir: EXPORT` a ogni lettura: scrive già la stessa cartella, senza `dati_dashboard.py`.

## Scrivere da file

`prepara_revisione.py` e `dati_dashboard.py --carica=CARTELLA` stampano gruppi già pronti per l'argomento `files` di `db_write_files`: passali uno alla volta. Con `--versioni=EXPORT` ogni documento già letto ha il suo `ifVersion`. Se la scrittura è rifiutata perché un documento è cambiato, l'ha modificato l'utente: rileggilo e rifai la modifica sulla sua versione, non sovrascriverlo. I file da caricare devono stare nella cartella di lavoro, non in `/tmp`.

Con `ArtifactData` le stesse voci vanno in una `batch`: `path` diviso in `collection` e `doc_id`, `ifVersion` che diventa `if_version`.

## Se il database non si legge su file

È un caso raro: nessuno dei due modi c'è in questa sessione, neanche dopo `ToolSearch`. Solo allora, per un quiz, chiedi all'utente il file del pulsante «Scarica il quiz» (`dashboard-pagina.md` di `progettazione-quiz`, «Scaricare il quiz su file»).
