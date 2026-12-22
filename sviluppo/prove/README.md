# Prove del plugin

Un controllo da lanciare **prima di ogni rilascio**, dalla radice del repository:

```
python3 sviluppo/prove/prova_tutto.py
```

Dura un minuto e mezzo. Servono Node, PHP, un browser (Chrome o Chromium) e Playwright per Python. Stampa «TUTTO A POSTO» oppure i problemi, ognuno con **che cosa fare**.

## Che cosa controlla

1. Node e PHP ci sono (servono per calcolare gli output delle domande CodeRunner).
2. Le copie dei file condivisi tra le skill sono uguali all'originale (`sviluppo/strumenti/allinea_copie.py`).
3. I file citati nelle skill (`references/…`, `scripts/…`, `assets/…`) esistono.
4. Ogni tipologia di domanda ha una riga nel quiz di prova.
5. I due quiz di prova si generano fino al `.mbz`.
6. Le domande generate (testi, risposte, punti, pagine, sezioni) sono quelle di `atteso/*.struttura.txt`.
7. Gli output dei test CodeRunner sono quelli di `atteso/*.output.txt`. Questi dipendono anche dal computer (versioni di Node, PHP, SQLite): per questo stanno in un controllo a parte.

8. Le cartelle e le sezioni citate nelle skill (`file.md`, «Sezione») esistono, e il catalogo delle tipologie è lo stesso in `catalogo.md` e nella pagina.
9. Il database salvato su file diventa la cartella di esportazione, e si ricarica con le versioni giuste (`dati_dashboard.py`).
10. Un backup generato, importato di nuovo, dà le stesse righe; la copia PDP ha dichiarazione, note, riduzioni e punti giusti.
11. Una correzione intera, dalle risposte ai voti, su una classe inventata (`dati/correzione.json`): SQL, PHP, JavaScript, sito con l'editor, controllo CSS, domande chiuse con i menù mescolati, domanda delle note, righe già decise dal docente, regole dei punti, preferenze del docente e metro della verifica, voto arrotondato, somiglianze.
12. Gli esempi di `diagrammi-er` danno documentazione e schemi di `atteso/diagrammi-er.txt`.
13. Una traccia dà Word, Word PDP e HTML; la mappa di esempio dà il backup; i database del catalogo si rigenerano identici.
14. Le quattro pagine si aprono in un browser vero, con un database finto (`db_finto.js`), senza errori e con i dati in tutte le viste. In «Correzione verifiche» si incolla anche la tabella della copia PDP e si cambiano regole, metro e griglie; in «Bozze dei quiz» si controllano gli avvisi di una verifica con la sola variante a. In tutte si prova che non si perda niente quando Claude scrive mentre il docente modifica, quando un salvataggio non riesce e quando si toglie qualcosa.

16. I casi difficili della produzione (`dati/casi-produzione.json`): elenchi interrotti, codice nei titoli e nelle tabelle, menù con `&` e tag, correzione delle domande CodeRunner, codici di partenza già giusti o che non terminano, ordine non unico, posizioni ripetute, tipologie tolte.
17. Il giro completo: un backup importato e rigenerato dà le stesse domande, e il confronto dopo una modifica in Moodle propone di cambiare solo le righe modificate.

18. I casi difficili di database, E/R, tracce e mappe (`dati/casi-progettazione.json`): plurali, nomi doppi e campi facoltativi nello schema, tabelle in SQL, scritte sovrapposte nel diagramma, varianti sbagliate delle query, celle con «|», campi di gestione delle mappe.

19. I test che eseguono lo script della pagina (`sviluppo/prototipo-html-con-file/test_dom.py`), e l'esempio di `tracce-dom.md`: si genera fino al backup, passa con la soluzione e non con gli errori tipici.

20. La banca delle domande di servizio (`banca-verifiche.xml`) che un docente importa nel suo Moodle: nomi e punti giusti, e dal suo backup si fanno la domanda delle note e le copie PDP e PEI.

15. La griglia di valutazione con un numero di livelli diverso da cinque: fasce, livello raggiunto, descrittori, tabella (e le colonne del Word, nel controllo 13).

I controlli 1-7 stanno in `prova_tutto.py`, 8-13 e 15-20 in `controlli_skill.py`, 14 in `controlli_pagine.py`.

## Che cosa NON controlla

La qualità didattica dei quiz, l'aspetto delle pagine, i pulsanti che usano strumenti di claude.ai (avvio delle sessioni, scaricamenti, immagini), l'esecuzione su Jobe e il ripristino in Moodle.

## I dati di prova

In `dati/` è tutto inventato. **Mai** risposte, sigle o nomi di studenti veri, nemmeno per riprodurre un errore: il repository è pubblico. Quando si corregge un errore, si aggiunge a questi dati il caso che lo faceva uscire.

## I quiz di prova

Stanno in `export/`, nella stessa forma dell'esportazione della dashboard «Bozze dei quiz»: `export/quiz/<id>.json` è il quiz, `export/quiz/<id>/domande/rNN.json` le righe.

- `prova`: un'esercitazione con una riga per ogni tipologia di domanda.
- `verprova`: una verifica con due varianti per posizione (domande casuali per tag).

**Una tipologia nuova**: aggiungi una riga in `export/quiz/prova/domande/` (copia il file di una tipologia simile, cambia `pos`, `pag`, `titolo`, `tipologia`, `traccia`, `coderunner`; l'`ordine` più alto di tutti), poi aggiorna il risultato atteso.

## Aggiornare il risultato atteso

Solo quando una modifica cambia **apposta** le domande generate (una regola nuova di stile, una tipologia nuova):

1. `cd sviluppo/prove && python3 aggiorna_atteso.py` mostra le differenze, senza scrivere niente.
2. Mostra le differenze all'utente e aspetta il suo ok.
3. `python3 aggiorna_atteso.py --ok-dell-utente` scrive i file nuovi.
4. Nel CHANGELOG scrivi che cosa è cambiato nelle domande generate.

Mai per far passare una prova che fallisce senza un motivo noto all'utente, e mai modificando `prova_tutto.py`.
