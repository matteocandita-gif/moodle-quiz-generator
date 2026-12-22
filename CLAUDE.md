# Moodle: quiz generator — istruzioni per chi lavora nel repository

Rispondi sempre in italiano. Il repository lo modifica solo Claude, su richiesta dell'autore (Matteo Candita): lui non lavora mai da solo su GitHub.

## Che cosa c'è

- `plugins/moodle-quiz-generator/`: il plugin che ricevono l'autore e i colleghi (skill, comandi, pagine in `assets/`).
- `sviluppo/`: strumenti che restano nel repository e non vanno ai colleghi.
- `CHANGELOG.md`, `README.md`, `GUIDA.md`, `PANORAMICA.md`: documenti per chi usa il plugin.

## Regole per le modifiche

1. **Prima di una modifica grossa, proponila** all'autore e aspetta il suo ok.
2. **File condivisi**: alcuni file stanno in più skill. Si modifica solo l'originale, poi `python3 sviluppo/strumenti/allinea_copie.py`. Le copie cominciano con una riga «COPIA di …»: non toccarle. Il blocco «Il percorso dei quiz», uguale in sei skill, sta tra due commenti `percorso-dei-quiz` e si modifica solo in `sviluppo/strumenti/percorso-dei-quiz.md`. Le regole comuni a tutte le domande si modificano solo in `materiali-moodle/references/regole-comuni.md`.
3. **Una regola in un posto solo**: prima di scriverla cerca se esiste già (`grep`), e aggiorna quella. In `SKILL.md` sta ciò che vale sempre; ciò che serve solo a volte sta in un file di `references/`, citato nella tabella dei file di riferimento con la condizione per leggerlo. In `progettazione-quiz` la tabella è divisa per fase (sempre, scaletta, dettaglio, quando capita): un file che serve solo al dettaglio non si fa leggere per la scaletta. Il catalogo delle tipologie sta in `catalogo.md` e nella pagina (`CAT_RAW`): si cambiano insieme.
4. **Strumenti di claude.ai**: i nomi degli strumenti per pagine e database (`db_list`, `ArtifactData`…) stanno solo in `progettazione-quiz/references/strumenti-dashboard.md`; nelle altre istruzioni si scrive l'operazione (`get`, `list`, `set`, «su file»). Se uno strumento cambia nome si aggiorna quel file.
5. **Spostare testo da un file all'altro**: dopo lo spostamento controlla che non si sia perso niente con `python3 sviluppo/strumenti/equivalenza.py CARTELLA_DI_PRIMA CARTELLA_DI_DOPO` (salva prima una copia della skill).
6. **Pagine** (`assets/*.html`): se cambi una pagina alza la sua `VERSIONE_PAGINA`; in «Bozze dei quiz» metti anche `VERSIONE_PLUGIN` uguale alla versione del plugin con cui esce. Se cambi una regola predefinita che ha una scheda in «Personalizza» (costante `REGOLE_PAGINA`), cambia anche quel testo. In «Correzione verifiche» i valori predefiniti (`PREDEFINITE`) sono uguali a quelli di `scripts/regole.py`: si cambiano insieme, con `criteri.md` e la tabella di `preferenze-correzione.md`; anche lì c'è `VERSIONE_PLUGIN`. **Salvataggi nelle pagine**: `update` unisce gli oggetti e non toglie mai una chiave (per toglierla si scrive `null`; `{"__delete__": true}` vale solo negli strumenti di Claude, non nelle pagine); `set` sostituisce tutto il documento, quindi non si usa come ripiego di un `update` fallito; prima di chiudere una casella o dire «salvato» si aspetta l'esito; si scrivono solo i campi cambiati dal docente, perché Claude può scrivere nello stesso momento. L'editor delle mappe si rigenera con `node sviluppo/mappe-prerequisiti/costruisci_editor.js`.

## Prima di ogni rilascio

1. `python3 sviluppo/prove/prova_tutto.py` deve dire «TUTTO A POSTO». Se segnala un problema, segui il suo «CHE COSA FARE». Prova anche correzione, copia PDP, importazione, tracce, E/R, mappe e le pagine in un browser. Se correggi un errore che le prove non avevano trovato, aggiungi il caso ai dati di prova (`sviluppo/prove/dati/`, solo dati inventati). **Non modificare lo script delle prove e non aggiornare il risultato atteso per farlo passare**: le istruzioni sono in `sviluppo/prove/README.md`.
2. Versione in `plugins/moodle-quiz-generator/.claude-plugin/plugin.json`: i rilasci intermedi sono correzioni (0.13.7 → 0.13.8); la versione minore (0.14.0) si alza solo a fine di un blocco di lavoro, quando lo dice l'autore. Se cambia solo `sviluppo/`, la versione non si alza.
3. `CHANGELOG.md`: una voce in cima, con la data e le novità in parole semplici (lo leggono i colleghi).
4. Commit con il messaggio `0.13.8: che cosa cambia in una riga`, poi `git push origin main`. Si pubblica solo quando l'autore lo chiede.
5. Nella risposta all'autore: che cosa è cambiato, l'esito delle prove, che cosa deve fare lui (di solito niente; se è cambiata una pagina, aggiornarla).
