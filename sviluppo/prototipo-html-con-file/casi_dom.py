"""Programmi di prova per i controlli che eseguono lo script: come li scriverebbero gli studenti, giusti in modi
diversi e sbagliati nei modi tipici. Li usano test_dom.py (esito di ogni test) e confronto_browser.py (stesse
azioni in Chromium). Ogni caso: titolo, html (il body, o la pagina intera), js, css, test = [(passi, passa?)]."""


def pagina(corpo, testa=""):
    if "<html" in corpo:
        return corpo
    return ('<!DOCTYPE html>\n<html>\n<head>\n<title>Prova</title>\n<link rel="stylesheet" href="css/stile.css">\n%s</head>\n<body>\n%s\n'
            '<script src="js/script.js"></script>\n</body>\n</html>\n' % (testa, corpo))


SCONTO = ('<label for="prezzo">Prezzo</label> <input type="number" id="prezzo">\n'
          '<button id="calcola">Calcola</button>\n<p id="risultato"></p>')
SCONTO_JS = '''function calcolaSconto() {
  let prezzo = Number(document.getElementById("prezzo").value);
  let totale = prezzo;
  if (prezzo > 100) {
    totale = prezzo * 0.9;
  }
  document.getElementById("risultato").textContent = "Totale: " + totale + " euro";
}
document.getElementById("calcola").addEventListener("click", calcolaSconto);
'''
P200 = 'scrivi("prezzo", 200)\nclic("calcola")\nmostra("risultato", 180)'
P50 = 'scrivi("prezzo", 50)\nclic("calcola")\nmostra("risultato", 50)'
P100 = 'scrivi("prezzo", 100)\nclic("calcola")\nmostra("risultato", 100)'

LISTA = '<input id="nome"> <button id="aggiungi">Aggiungi</button>\n<ul id="lista"></ul>\n<p id="conta">0</p>'
LISTA_2 = 'scrivi("nome", "Pane")\nclic("aggiungi")\nscrivi("nome", "Latte")\nclic("aggiungi")\nquanti("#lista li", 2)\nmostra("lista", "Pane", "Latte")'
MODULO = ('<form id="modulo" action="grazie.html">\n<label>Nome <input type="text" id="nome" name="nome" required></label>\n'
          '<label>Email <input type="email" id="email" name="email"></label>\n'
          '<label><input type="checkbox" id="privacy"> Accetto</label>\n<button id="invia">Invia</button>\n</form>\n<p id="messaggio"></p>')
MENU = '<button id="apri">Menu</button>\n<nav id="menu" class="chiuso">\n<a href="#a">Uno</a>\n</nav>'
MENU_CSS = ".chiuso { display: none; }\nnav { color: blue; }\n"

CASI = [
    # ---------------------------------------------------------- lo stesso esercizio scritto in modi diversi, tutti giusti
    {"titolo": "sconto: soluzione", "html": SCONTO, "js": SCONTO_JS, "test": [(P200, True), (P50, True), (P100, True), ("js_si_avvia()", True)]},
    {"titolo": "sconto: onclick assegnato e freccia", "html": SCONTO, "test": [(P200, True), (P50, True)], "js": '''
document.querySelector("#calcola").onclick = () => {
  const p = parseFloat(document.querySelector("#prezzo").value);
  document.querySelector("#risultato").innerText = `Totale: ${p > 100 ? (p * 0.9).toFixed(2) : p} euro`;
};'''},
    {"titolo": "sconto: onclick nel tag e innerHTML", "test": [(P200, True), (P50, True)],
     "html": SCONTO.replace('id="calcola"', 'id="calcola" onclick="calcola()"'), "js": '''
function calcola() {
  var p = prezzo.value * 1;
  if (p > 100) p -= p / 10;
  risultato.innerHTML = "<strong>" + p + "</strong> &euro;";
}'''},
    {"titolo": "sconto: script nel head con defer", "test": [(P200, True), ("js_si_avvia()", True)], "js": SCONTO_JS,
     "html": '<!DOCTYPE html><html><head><title>t</title><script src="js/script.js" defer></script></head><body>' + SCONTO + "</body></html>"},
    {"titolo": "sconto: DOMContentLoaded dal head", "test": [(P200, True)],
     "html": '<!DOCTYPE html><html><head><title>t</title><script src="js/script.js"></script></head><body>' + SCONTO + "</body></html>",
     "js": 'document.addEventListener("DOMContentLoaded", function () {\n' + SCONTO_JS + "});"},
    {"titolo": "sconto: window.onload", "test": [(P200, True)],
     "html": '<html><head><script src="js/script.js"></script></head><body>' + SCONTO + "</body></html>",
     "js": "window.onload = function () {\n" + SCONTO_JS + "};"},
    {"titolo": "sconto: body onload e script nella pagina", "test": [(P200, True)], "js": "",
     "html": '<html><head><script>\nfunction avvia() {\n' + SCONTO_JS + '}\n</script></head><body onload="avvia()">' + SCONTO + "</body></html>"},
    {"titolo": "sconto: toLocaleString e classe", "test": [('scrivi("prezzo", 2000)\nclic("calcola")\nmostra("risultato", 1800)', True)], "html": SCONTO, "js": '''
class Carrello { constructor(p) { this.p = p; } totale() { return this.p > 100 ? this.p * 0.9 : this.p; } }
calcola.addEventListener("click", function () {
  const c = new Carrello(+document.getElementById("prezzo").value);
  document.getElementById("risultato").textContent = c.totale().toLocaleString("it-IT", { style: "currency", currency: "EUR" });
});'''},
    {"titolo": "sconto: variabile con il nome dell'id", "html": SCONTO, "test": [(P200, True)], "js": '''
let risultato = document.getElementById("risultato");
var calcola = document.getElementById("calcola");
calcola.addEventListener("click", () => { risultato.textContent = prezzo.value > 100 ? prezzo.value * 0.9 : prezzo.value; });'''},

    # ---------------------------------------------------------- errori tipici
    {"titolo": "condizione rovesciata", "html": SCONTO, "js": SCONTO_JS.replace("> 100", "< 100"), "test": [(P200, False), (P50, False), (P100, True)]},
    {"titolo": "maggiore o uguale (caso limite)", "html": SCONTO, "js": SCONTO_JS.replace("> 100", ">= 100"), "test": [(P200, True), (P100, False)]},
    {"titolo": "scrive nell'elemento sbagliato", "html": SCONTO, "js": SCONTO_JS.replace('("risultato").textContent', '("calcola").textContent'), "test": [(P200, False)]},
    {"titolo": "funzione con le parentesi nel collegamento", "html": SCONTO, "js": SCONTO_JS.replace("calcolaSconto);", "calcolaSconto());"),
     "test": [(P200, False)], "dice": "senza parentesi"},
    {"titolo": "campo letto fuori dalla funzione", "html": SCONTO, "test": [(P200, False)], "dice": "va letto dentro la funzione",
     "js": 'let prezzo = Number(document.getElementById("prezzo").value);\n' + SCONTO_JS.replace('  let prezzo = Number(document.getElementById("prezzo").value);\n', "")},
    {"titolo": "id sbagliato", "html": SCONTO, "js": SCONTO_JS.replace('("prezzo")', '("Prezzo")'), "test": [(P200, False), ("js_si_avvia()", True)], "dice": "riga 2"},
    {"titolo": "script nel head senza defer", "test": [(P200, False), ("js_si_avvia()", False)], "js": SCONTO_JS, "dice": "null",
     "html": '<html><head><script src="js/script.js"></script></head><body>' + SCONTO + "</body></html>"},
    {"titolo": "value invece di textContent", "html": SCONTO, "js": SCONTO_JS.replace('("risultato").textContent', '("risultato").value'),
     "test": [(P200, False)], "dice": "non ha .value"},
    {"titolo": "innerHtml con le maiuscole sbagliate", "html": SCONTO, "js": SCONTO_JS.replace("textContent", "innerHtml"), "test": [(P200, False)], "dice": "si scrive .innerHTML"},
    {"titolo": "getElementByID", "html": SCONTO, "js": SCONTO_JS.replace("getElementById", "getElementByID"), "test": [(P200, False), ("js_si_avvia()", False)], "dice": "si scrive getElementById"},
    {"titolo": "evento onclick in addEventListener", "html": SCONTO, "js": SCONTO_JS.replace('"click"', '"onclick"'), "test": [(P200, False)], "dice": "«click»"},
    {"titolo": "errore di sintassi", "html": SCONTO, "js": SCONTO_JS.replace("calcolaSconto);", "calcolaSconto;"), "test": [(P200, False), ("js_si_avvia()", False)], "dice": "riga 9"},
    {"titolo": "somma di testi invece che di numeri", "html": '<input id="a"><input id="b"><button id="somma">+</button><p id="r"></p>',
     "js": 'document.getElementById("somma").onclick = function () { document.getElementById("r").textContent = document.getElementById("a").value + document.getElementById("b").value; };',
     "test": [('scrivi("a", 4)\nscrivi("b", 3)\nclic("somma")\nmostra("r", 7)', False)]},
    {"titolo": "ciclo infinito", "html": SCONTO, "js": SCONTO_JS.replace("let totale = prezzo;", "let totale = prezzo;\n  while (totale > 0) { prezzo++; }"),
     "test": [(P200, False)], "dice": "non si ferma", "solo_finto": True},
    {"titolo": "ciclo infinito all'apertura", "html": SCONTO, "js": "while (true) {}", "test": [(P200, False), (P50, False), (P100, False)], "dice": "non si ferma", "solo_finto": True},
    {"titolo": "assegna a una const", "html": SCONTO, "js": SCONTO_JS.replace("let totale", "const totale"), "test": [(P200, False), (P50, True)], "dice": "const"},
    {"titolo": "script che manca", "html": SCONTO.replace("</p>", "</p><script src=\"js/altro.js\"></script>"), "js": SCONTO_JS, "test": [(P200, True)]},

    # ---------------------------------------------------------- elenchi ed elementi creati
    {"titolo": "lista: createElement", "html": LISTA, "test": [(LISTA_2 + '\nmostra("conta", 2)\nvuoto("nome")', True)], "js": '''
const lista = document.getElementById("lista");
document.getElementById("aggiungi").addEventListener("click", function () {
  const campo = document.getElementById("nome");
  if (campo.value.trim() === "") { return; }
  const li = document.createElement("li");
  li.textContent = campo.value;
  li.classList.add("voce");
  lista.appendChild(li);
  document.getElementById("conta").textContent = lista.children.length;
  campo.value = "";
  campo.focus();
});'''},
    {"titolo": "lista: innerHTML +=", "html": LISTA, "test": [(LISTA_2, True)],
     "js": 'aggiungi.onclick = () => { document.getElementById("lista").innerHTML += "<li>" + document.getElementById("nome").value + "</li>"; };'},
    {"titolo": "lista: array e map", "html": LISTA, "test": [(LISTA_2 + '\nmostra("conta", 2)', True)], "js": '''
let voci = [];
function mostraLista() {
  document.querySelector("#lista").innerHTML = voci.map(v => `<li>${v}</li>`).join("");
  document.querySelector("#conta").textContent = voci.length;
}
document.querySelector("#aggiungi").addEventListener("click", () => {
  voci.push(document.querySelector("#nome").value);
  mostraLista();
});'''},
    {"titolo": "lista: sostituisce invece di aggiungere", "html": LISTA, "test": [(LISTA_2, False)],
     "js": 'aggiungi.onclick = () => { lista.innerHTML = "<li>" + nome.value + "</li>"; };'},
    {"titolo": "lista: clic per eliminare (delega e bubbling)", "html": '<ul id="lista"><li id="a">Uno</li><li id="b">Due <b id="x">x</b></li></ul>',
     "js": 'document.getElementById("lista").addEventListener("click", function (e) { const li = e.target.closest("li"); li.remove(); });',
     "test": [('clic("x")\nquanti("li", 1)\nmostra("lista", "Uno")\nnon_mostra("lista", "Due")\nnascosto("b")', True)]},
    {"titolo": "querySelectorAll e forEach", "html": '<p class="v">a</p><p class="v">b</p><p>c</p><button id="b">Colora</button>',
     "js": 'b.onclick = function () { document.querySelectorAll(".v").forEach(p => { p.style.backgroundColor = "yellow"; p.textContent = p.textContent.toUpperCase(); }); };',
     "test": [('clic("b")\nha_stile("p.v", "background-color", "#ffff00")\nmostra("body", "A", "B", "c")\nquanti("p.v", 2)', True)]},
    {"titolo": "getElementsByClassName non ha forEach", "html": '<p class="v" id="p">a</p><button id="b">Colora</button>',
     "js": 'b.onclick = function () { document.getElementsByClassName("v").forEach(p => { p.textContent = "ok"; }); };', "test": [('clic("b")\nmostra("p", "ok")', False)]},
    {"titolo": "querySelectorAll non è un array", "html": '<p class="v" id="p">a</p><button id="b">Colora</button><i id="r"></i>',
     "js": 'b.onclick = function () { r.textContent = document.querySelectorAll(".v").map(p => p.textContent).join(); };', "test": [('clic("b")\nmostra("r", "a")', False)], "dice": "map"},
    {"titolo": "tabella: insertRow e ciclo", "html": '<table id="t"><tr><th>n</th><th>q</th></tr></table><button id="b">Tabella</button>',
     "js": 'b.onclick = function () { for (let i = 1; i <= 3; i++) { let r = t.insertRow(); r.insertCell(0).textContent = i; r.insertCell(1).textContent = i * i; } };',
     "test": [('clic("b")\nquanti("#t tr", 4)\nquanti("#t td", 6)\nmostra("t", 9)', True)]},
    {"titolo": "figli e fratelli", "html": '<div id="d"><p id="p1">uno</p><p id="p2">due</p></div><button id="b">Vai</button><i id="r"></i>',
     "js": 'b.onclick = () => { r.textContent = [d.children.length, d.firstElementChild.textContent, p1.nextElementSibling.id, p2.parentElement.id, d.childNodes.length].join(" "); d.insertBefore(p2, p1); };',
     "test": [('clic("b")\nmostra("r", "2 uno p2 d 2")\nmostra("#d p:first-child", "due")', True)]},

    # ---------------------------------------------------------- mostrare, nascondere, stile
    {"titolo": "menu: classList.toggle", "html": MENU, "css": MENU_CSS, "js": 'document.getElementById("apri").onclick = () => document.getElementById("menu").classList.toggle("chiuso");',
     "test": [('nascosto("menu")', True), ('clic("apri")\nvisibile("menu")\nha_classe("menu", "chiuso", False)', True), ('clic("apri", 2)\nnascosto("menu")', True), ('clic("apri", 2)\nvisibile("menu")', False)]},
    {"titolo": "menu: style.display senza valore di partenza", "html": MENU, "css": MENU_CSS,
     "js": 'apri.onclick = function () { const m = document.getElementById("menu"); if (m.style.display === "none") { m.style.display = "block"; } else { m.style.display = "none"; } };',
     "test": [('clic("apri")\nvisibile("menu")', False), ('clic("apri", 2)\nvisibile("menu")', True)]},
    {"titolo": "menu: getComputedStyle", "html": MENU, "css": MENU_CSS,
     "js": 'apri.onclick = function () { const m = document.getElementById("menu"); m.style.display = getComputedStyle(m).display === "none" ? "block" : "none"; };',
     "test": [('clic("apri")\nvisibile("menu")', True)]},
    {"titolo": "hidden", "html": '<p id="p" hidden>Ciao</p><button id="b">Mostra</button>', "js": "b.onclick = () => { p.hidden = !p.hidden; };",
     "test": [('nascosto("p")', True), ('clic("b")\nvisibile("p")\nmostra("p", "ciao")', True), ('mostra("p", "Ciao")', False)]},
    {"titolo": "colori: valore che non esiste e misura senza unità", "html": '<p id="p" style="color: blue">Ciao</p><button id="b">Rosso</button><button id="c">Bene</button>',
     "js": 'b.onclick = () => { p.style.color = "rosso"; p.style.fontSize = 30; };\nc.onclick = () => { p.style.color = "rgb(255,0,0)"; p.style.fontSize = "30px"; };',
     "test": [('clic("b")\nha_stile("p", "color", "red")', False), ('clic("c")\nha_stile("p", "color", "red")\nha_stile("p", "font-size", "30px")', True)]},
    {"titolo": "className e colore dal foglio", "html": '<p id="p">Ciao</p><button id="b">Evidenzia</button>', "css": ".evidenza, h1 { background-color: #ff0; }\n#p { color: green; }",
     "js": 'b.onclick = () => { p.className = "evidenza"; };', "test": [('clic("b")\nha_classe("p", "evidenza")\nha_stile("p", "background-color", "yellow")\nha_stile("p", "color", "green", "lime")', True)]},
    {"titolo": "galleria: cambia src", "html": '<img id="foto" src="img/1.jpg" alt="1"><button id="avanti">Avanti</button>',
     "js": 'let n = 1; avanti.onclick = () => { n = n % 3 + 1; foto.src = "img/" + n + ".jpg"; foto.alt = "Foto " + n; };',
     "test": [('clic("avanti", 2)\nha_attributo("foto", "src", "img/3.jpg")', True), ('clic("avanti", 3)\nha_attributo("foto", "src", "img/1.jpg")\nha_attributo("foto", "alt", "Foto 1")', True)]},
    {"titolo": "passaggio del mouse", "html": '<p id="p">Fuori</p>', "js": 'p.addEventListener("mouseover", () => { p.textContent = "Sopra"; });\np.addEventListener("mouseout", () => { p.textContent = "Via"; });',
     "test": [('evento("p", "mouseover")\nmostra("p", "sopra")', True), ('evento("p", "mouseover")\nevento("p", "mouseout")\nmostra("p", "via")', True)], "solo_finto": True},

    # ---------------------------------------------------------- moduli
    {"titolo": "modulo: preventDefault", "html": MODULO, "test": [('scrivi("nome", "Anna")\nclic("invia")\nmostra("messaggio", "Grazie Anna")', True), ('clic("invia")\nvuoto("messaggio")', True)],
     "js": 'document.getElementById("modulo").addEventListener("submit", function (e) { e.preventDefault(); messaggio.textContent = "Grazie " + document.getElementById("nome").value; });'},
    {"titolo": "modulo: la pagina si ricarica", "html": MODULO.replace(" required", ""), "test": [('scrivi("nome", "Anna")\nclic("invia")\nmostra("messaggio", "Grazie Anna")', False)], "dice": "ricaricata", "solo_finto": True,
     "js": 'invia.addEventListener("click", function () { document.getElementById("messaggio").textContent = "Grazie " + document.getElementById("nome").value; });'},
    {"titolo": "modulo: casella, alert e return false", "html": MODULO, "test": [
        ('scrivi("nome", "Anna")\nclic("invia")\navviso("privacy")\nvuoto("messaggio")', True), ('scrivi("nome", "Anna")\nspunta("privacy")\nclic("invia")\nnessun_avviso()\nmostra("messaggio", "ok")', True)],
     "js": 'document.querySelector("form").onsubmit = function () { if (!document.getElementById("privacy").checked) { alert("Accetta la privacy"); return false; } messaggio.textContent = "OK"; return false; };'},
    {"titolo": "modulo: email sbagliata ferma l'invio", "html": MODULO, "test": [('scrivi("nome", "Anna")\nscrivi("email", "anna")\nclic("invia")\nvuoto("messaggio")', True)],
     "js": 'modulo.onsubmit = (e) => { e.preventDefault(); messaggio.textContent = "inviato"; };'},
    {"titolo": "menù a tendina e pallini", "html": '<select id="s"><option value="1">Uno</option><option value="2">Due</option></select>'
     '<label><input type="radio" name="t" id="t1" value="piccola" checked> P</label><label><input type="radio" name="t" id="t2" value="grande"> G</label><p id="r"></p><p id="q"></p>',
     "js": 's.addEventListener("change", function () { r.textContent = s.value + " " + s.options[s.selectedIndex].text; });\n'
           'for (const x of document.getElementsByName("t")) { x.addEventListener("change", () => { q.textContent = document.querySelector("input[name=t]:checked").value; }); }',
     "test": [('scrivi("s", "Due")\nmostra("r", "2")', True), ('spunta("t2")\nmostra("q", "grande")', True)]},
    {"titolo": "contatore di caratteri con input", "html": '<textarea id="t"></textarea><p id="n">0</p>', "js": 't.addEventListener("input", () => { n.textContent = t.value.length + " / 140"; });',
     "test": [('scrivi("t", "ciao mondo")\nmostra("n", "10 / 140")', True)]},
    {"titolo": "invio con il tasto Enter", "html": '<input id="i"><p id="r"></p>', "js": 'i.addEventListener("keydown", (e) => { if (e.key === "Enter") { r.textContent = "cerco " + i.value; } });',
     "test": [('scrivi("i", "gatti")\ntasto("i", "Enter")\nmostra("r", "cerco gatti")', True), ('scrivi("i", "gatti")\nvuoto("r")', True)]},
    {"titolo": "campo number con testo", "html": SCONTO, "js": 'calcola.onclick = () => { risultato.textContent = prezzo.value === "" ? "Scrivi un numero" : prezzo.value; };',
     "test": [('clic("calcola")\nmostra("risultato", "Scrivi un numero")', True)]},
    {"titolo": "disabled", "html": '<button id="a">A</button><button id="b" disabled>B</button><p id="r"></p>', "js": 'a.onclick = () => { b.disabled = false; a.disabled = true; };\nb.onclick = () => { r.textContent = "B premuto"; };',
     "test": [('clic("a")\nclic("b")\nmostra("r", "premuto")', True), ('ha_attributo("b", "disabled")', True)]},

    # ---------------------------------------------------------- tempo, caso, finestre, funzioni
    {"titolo": "contatore con chiusura", "html": '<button id="piu">+</button><button id="meno">-</button><span id="n">0</span>',
     "js": 'let c = 0;\nfunction agg(d) { c += d; if (c < 0) c = 0; n.textContent = c; }\npiu.onclick = () => agg(1);\nmeno.addEventListener("click", function () { agg(-1); });',
     "test": [('clic("piu", 3)\nclic("meno")\nmostra("n", 2)', True), ('clic("meno")\nmostra("n", 0)', True)]},
    {"titolo": "conto alla rovescia", "html": '<button id="b">Via</button><p id="p">3</p>', "solo_finto": True,
     "js": 'b.onclick = () => { let s = 3; const id = setInterval(() => { s--; p.textContent = s; if (s === 0) { clearInterval(id); p.textContent = "Fine"; } }, 1000); };',
     "test": [('clic("b")\naspetta(1)\nmostra("p", 2)', True), ('clic("b")\naspetta(5)\nmostra("p", "fine")', True), ('clic("b")\nmostra("p", "fine")', False)]},
    {"titolo": "setTimeout e promise", "html": '<button id="b">Via</button><p id="p"></p>', "solo_finto": True,
     "js": 'const attesa = ms => new Promise(r => setTimeout(r, ms));\nb.onclick = async () => { p.textContent = "attendi"; await attesa(500); p.textContent = "fatto"; };',
     "test": [('clic("b")\nmostra("p", "attendi")', True), ('clic("b")\naspetta(0.6)\nmostra("p", "fatto")', True)]},
    {"titolo": "dado", "html": '<button id="b">Lancia</button><p id="p"></p>', "js": "b.onclick = () => { p.textContent = Math.floor(Math.random() * 6) + 1; };", "solo_finto": True,
     "test": [('casuali(0, 0.99)\nclic("b")\nmostra("p", 1)\nclic("b")\nmostra("p", 6)', True)]},
    {"titolo": "prompt e confirm", "html": '<p id="p"></p>', "js": 'let n = prompt("Nome?");\nif (confirm("Sicuro?")) { document.getElementById("p").textContent = "Ciao " + n; }', "solo_finto": True,
     "test": [('rispondi("Anna")\nmostra("p", "Ciao Anna")', True), ('rispondi("Anna", False)\nvuoto("p")', True)]},
    {"titolo": "funzione che restituisce", "html": SCONTO, "js": "function sconto(p) { if (p > 100) { return p * 0.9; } return p; }\nfunction muta(p) { p * 2; }\nconst nomi = () => ['a', 'b'];",
     "test": [('restituisce("sconto(200)", 180)', True), ('restituisce("sconto(200)", 190)', False), ('restituisce("muta(2)", 4)', False), ('restituisce("nomi()", ["a", "b"])', True), ('restituisce("assente(1)", 1)', False)]},
    {"titolo": "localStorage, dataset, attributi", "html": '<button id="b" data-prezzo-base="12">Salva</button><p id="p"></p>',
     "js": 'b.onclick = (e) => { p.setAttribute("title", e.currentTarget.dataset.prezzoBase); p.textContent = b.getAttribute("data-prezzo-base") + " " + p.title + " " + this.document.title; };',
     "test": [('clic("b")\nmostra("p", "12 12 prova")\nha_attributo("p", "title", 12)', True)]},
    {"titolo": "document.write durante la lettura", "html": '<p id="p">a</p><script>document.write("<p id=\'w\'>scritto</p>");</script><p id="z">b</p>', "js": "",
     "test": [('mostra("w", "scritto")\nquanti("p", 3)', True)]},
    {"titolo": "document.write dopo cancella la pagina", "html": SCONTO, "js": 'calcola.onclick = () => { document.write("180"); };', "test": [(P200, False)], "solo_finto": True},
    {"titolo": "HTML disordinato", "html": '<ul id="u"><li>uno<li>due</ul><p id="p">a<p>b<table id="t"><tr><td>1<td>2<tr><td>3</table><INPUT ID=x VALUE=5><br/>&copy; &egrave;<div id="d">fine</div>',
     "js": 'd.textContent = u.children.length + " " + t.rows.length + " " + t.rows[0].cells.length + " " + p.textContent + " " + x.value + " " + (t.children[0].tagName);',
     "test": [('mostra("d", "2 2 2 a 5 TBODY")', True)]},
    {"titolo": "event senza parametro, form.length, cloneNode, dialog", "html": MODULO + '<dialog id="d">Fatto</dialog>',
     "js": 'function invio() { event.preventDefault(); const c = messaggio.cloneNode(true); c.id = "copia"; c.textContent = modulo.length + " campi"; messaggio.after(c); d.showModal(); }\nmodulo.addEventListener("submit", invio);',
     "test": [('nascosto("d")', True), ('scrivi("nome", "Anna")\nclic("invia")\nmostra("copia", 4)\nvisibile("d")', True)]},
    {"titolo": "righe e celle: elimina la riga", "html": '<table id="t"><tr><td>a</td><td><button id="x1">x</button></td></tr><tr><td id="c">b</td><td><button id="x2">x</button></td></tr></table><p id="r"></p>',
     "js": 'for (const b of document.querySelectorAll("#t button")) { b.addEventListener("click", function () { const riga = this.parentNode.parentNode; r.textContent = riga.rowIndex + " " + this.parentNode.cellIndex; t.deleteRow(riga.rowIndex); }); }',
     "test": [('clic("x2")\nmostra("r", "1 1")\nquanti("#t tr", 1)', True), ('clic("x1")\nquanti("#t tr", 1)\nmostra("t", "b")', True)]},
    {"titolo": "due script e una variabile in comune", "html": '<p id="p"></p><script>const base = 10; let nome = "x"; function doppio(n) { return n * 2; }</script>', "js": 'p.textContent = doppio(base) + nome + typeof window.base + typeof window.doppio;',
     "test": [('mostra("p", "20xundefinedfunction")', True)]},
    {"titolo": "carrello con oggetti, find, filter, reduce", "html": '<div id="prodotti"></div><ul id="carrello"></ul><p id="totale">0</p>', "test": [
        ('clic("#prodotti button:nth-of-type(2)")\nclic("#prodotti button:nth-of-type(2)")\nmostra("totale", 5)\nquanti("#carrello li", 1)', True)], "solo_finto": True,
     "js": '''
const prodotti = [{ id: 1, nome: "Penna", prezzo: 1.2 }, { id: 2, nome: "Quaderno", prezzo: 2.5 }];
let carrello = [];
prodotti.forEach((p) => {
  const b = document.createElement("button");
  b.textContent = `${p.nome} (${p.prezzo.toFixed(2)} €)`;
  b.dataset.id = p.id;
  b.addEventListener("click", aggiungi);
  document.getElementById("prodotti").append(b);
});
function aggiungi(e) {
  const id = Number(e.target.dataset.id);
  const gia = carrello.find((r) => r.id === id);
  if (gia) { gia.quantita++; } else { carrello.push({ ...prodotti.find((p) => p.id === id), quantita: 1 }); }
  disegna();
}
function disegna() {
  document.getElementById("carrello").innerHTML = "";
  for (const r of carrello) { document.getElementById("carrello").insertAdjacentHTML("beforeend", `<li>${r.nome} x ${r.quantita}</li>`); }
  document.getElementById("totale").textContent = "Totale: " + carrello.reduce((s, r) => s + r.prezzo * r.quantita, 0).toFixed(2);
}'''},

    # ---------------------------------------------------------- HTML con errori di scrittura
    {"titolo": "virgoletta dimenticata", "html": '<input id="prezzo type="number" value="3"><p id="r">x</p><b id="dopo">fine</b>', "js": 'r.textContent = document.querySelector("input").getAttributeNames().length;',
     "test": [('mostra("r", 3)', True)]},
    {"titolo": "virgoletta mai chiusa", "html": '<p id="r">x</p><b id="dopo">fine</b><input class="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa id=x>', "js": "r.textContent = 1;",
     "test": [('mostra("dopo", "fine")', False)]},
    {"titolo": "attributi senza virgolette e senza spazi", "html": """<div id=d class=a title='x'lang=it><p id=p data-n=5 >a < b & c</p></div><p id="r"></p>""",
     "js": 'r.textContent = [d.className, d.title, d.lang, p.dataset.n, p.textContent].join("|");', "test": [('mostra("r", "a|x|it|5|a < b & c")', True)]},
    {"titolo": "tag non chiusi e incrociati", "html": '<div id="a"><b id="b">uno<i id="i">due</b></i></div><section id="s"><p id="p">tre</section><p id="r"></p>',
     "js": 'r.textContent = [s.contains(p), a.contains(i), document.body.contains(s)].join(" ");', "test": [('mostra("r", "true true true")', True)]},
    {"titolo": "commenti e script commentato", "html": '<!-- <p id="no">no</p> --><p id="r">x</p><!-- <script>r.textContent = "sbagliato";</script> -->', "js": 'r.textContent = document.getElementById("no") === null ? "bene" : "male";',
     "test": [('mostra("r", "bene")', True)]},
]
