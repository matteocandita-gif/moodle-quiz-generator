# Domande con codice fuori dalla dashboard: quale skill usare

Da leggere quando un gruppo di domande per la banca, fuori dalla dashboard, ha domande CodeRunner. Un'esercitazione completa si progetta sempre con `progettazione-quiz`: l'ordine delle parti, il debugging e il sostegno sono in `preset-esercitazioni.md` di quella skill, e valgono anche per un gruppo di domande in sequenza.

## Chi fa che cosa

| Linguaggio | Debugging e scrittura con correzione automatica | Skill |
|---|---|---|
| JavaScript | CodeRunner con il prototipo JavaScript dell'utente (`prompt()` legge l'input del test, `Math.random()` restituisce valori prefissati) | `domande-coderunner-js` |
| SQL | CodeRunner SQL su SQLite, con il database allegato | `domande-coderunner-sql` |
| PHP con database | CodeRunner `php_mysqli_sqlite` (le query girano davvero su SQLite, con il database allegato) | `domande-php-mysqli-mock` |
| HTML, CSS | il browser non dà errori: debugging con Cloze o «Trova l'errore» a risposta multipla; scrittura con «Esercizio con controllo», «Consegna con controllo automatico» o «Sito con l'editor» (tipologie `esercizio_controllo`, `consegna_auto`, `sito_html` della dashboard, controlli automatici) | questa |

Quando la sequenza richiede domande CodeRunner, leggi lo `SKILL.md` della skill indicata e seguilo per quelle domande; poi unisci gli XML con `scripts/unisci_xml.py`, così l'utente importa un file solo. Se la skill indicata non è installata, dillo all'utente e proponi l'alternativa senza CodeRunner (Trova l'errore, Cloze di correzione).
