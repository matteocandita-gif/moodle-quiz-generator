# Importare un quiz da un backup, o riportare le modifiche fatte in Moodle

Da leggere quando l'utente dà il backup `.mbz` di un quiz da portare nella dashboard, o ha corretto delle domande direttamente in Moodle. Gli script stanno in `scripts/` di `materiali-moodle`.

Serve il backup del quiz (allegato in chat o in una cartella collegata) fatto con **«Includi file»** attivo, altrimenti mancano i database delle CodeRunner e le immagini.

## Importare un quiz da un backup

Per un quiz che **non è nella dashboard**, per esempio uno fatto prima di questo percorso.

1. `python3 importa_mbz.py BACKUP.mbz USCITA --id=ID` scrive quiz e righe nella forma dell'esportazione (`USCITA/quiz/ID.json`, `USCITA/quiz/ID/domande/rNN.json`), le immagini e i file da scaricare in `USCITA/immagini` e `USCITA/rapporto.md`.
2. Aggiungi al quiz `classe` e `area`, chiesti all'utente se non sono chiari, poi carica i file con i gruppi stampati da `dati_dashboard.py --carica=USCITA` (`strumenti-dashboard.md`).
3. Se ci sono immagini, mettile nella cartella delle immagini del quiz (`formato-consegna.md`, «Immagini») e caricale nella dashboard per l'anteprima (`dashboard-pagina.md`).
4. Riferisci il rapporto: righe da rivedere e database ricostruiti dagli allegati.

Il quiz ha tipo `IMP` (nessun preset, finché l'utente non ne sceglie un altro) e fase «dettaglio in revisione». Le righe convertite senza perdite sono «approvata», le altre «da rivedere» con la `nota` (immagini nelle opzioni o nei feedback, a capo nelle opzioni, feedback delle aperte). Minuti, parte e strumento restano vuoti. L'ordine non unico delle query importate non si segnala: il controllo c'è solo con `--ordine`.

## Modifiche fatte in Moodle

Per un quiz che **è già nella dashboard** e che l'utente ha corretto in Moodle dopo l'import. Si riportano nella dashboard prima di rigenerare il quiz o di scrivere altre varianti.

1. Esporta su file il quiz della dashboard e `impostazioni` (EXPORT) e lancia `python3 importa_mbz.py BACKUP.mbz USCITA --confronta=EXPORT --id=ID`: non scrive niente nella dashboard, produce `USCITA/confronto.md` con le differenze per posizione e `USCITA/aggiornamenti/<riga>.json` con i campi cambiati. Lo script rigenera il quiz dalla dashboard e confronta i due backup, quindi segnala solo differenze vere. Le domande con più versioni nel backup sono quelle modificate in Moodle: l'aggiornamento cambia nella traccia solo le righe di testo modificate, e lascia il resto com'è nella dashboard. Se una modifica non si può collocare, il rapporto lo dice e l'aggiornamento contiene tutto il campo: controllalo riga per riga.
2. Mostra all'utente le differenze, domanda per domanda.
3. Aggiorna le righe solo dopo il suo ok: rileggile prima, scrivi con `if_version` e mettile «da rivedere» con una `nota` che dice che cosa viene da Moodle.

## Che cosa non torna uguale

`importa_mbz.py` fa il percorso inverso di `da_dashboard.py`: traccia, correzione e «Soluzione e test» nelle convenzioni di `formato-consegna.md` (HTML → Markdown, opzioni, campi Cloze, corrispondenze, CodeRunner JavaScript, SQL, PHP, HTML e CSS, database SQLite allegati → script del quiz, domande casuali → varianti con il tag). Non tornano uguali: le immagini nelle opzioni, nei feedback e nella correzione (resta `[immagine: nome]`), i colori del testo, gli a capo dentro le opzioni (diventano « / »), il feedback generale delle domande aperte (diventa la correzione), le tipologie che in Moodle danno la stessa domanda (per esempio `ordine` e `cloze_testo`).

Per guardare un backup senza importarlo: `leggi_mbz.py` (`backup-mbz.md` di `materiali-moodle`).
