/* Il browser simulato dei controlli che eseguono lo script (scrivi, clic, mostra…: «eseguire la pagina»).
   Gira in Node, su Jobe, dove il browser non c'è: legge __pagina__.json, costruisce la pagina, esegue gli script
   nell'ordine del browser, ripete i passi del test e scrive su __esito__.json che cosa ha trovato.
   Si modifica qui: crea_prototipo.py lo copia in template.py (facciata.py). Dopo ogni modifica: python3 prove.py
   e python3 confronto_browser.py, che ripete le stesse prove in Chromium.
   Regola: quello che nel browser funziona deve funzionare anche qui; quello che nel browser non fa niente
   (un clic non collegato, style.color = "rosso") non deve fare niente anche qui.
   Mai due graffe aperte di fila, né graffa e percento, né graffa e cancelletto: nel template le leggerebbe Twig. */
"use strict";
const fs = require("fs"), vm = require("vm");
const D = JSON.parse(fs.readFileSync("__pagina__.json", "utf8"));
const TEMPO = D.tempo || 1500;
const errori = [], esiti = [];
const stato = { fase: "lettura", avvisi: [], domande: 0, ricarica: "", riscritta: false, sordi: [], timer: [], ora: 0, contaTimer: 0 };

/* ------------------------------------------------------------------ testo, entità, colori */
const pulito = s => String(s == null ? "" : s).replace(/[\s\u00a0]+/g, " ").trim();
const entita = s => s.replace(/&(#x[0-9a-f]+|#\d+|\w+);?/gi, (tutto, n) => {
  if (n[0] === "#") {
    const c = /^#x/i.test(n) ? parseInt(n.slice(2), 16) : parseInt(n.slice(1), 10);
    return c > 0 && c < 0x110000 ? String.fromCodePoint(c) : tutto;
  }
  return Object.prototype.hasOwnProperty.call(D.entita, n) ? D.entita[n] : tutto;
});
const scappa = s => s.replace(/&/g, "&amp;").replace(/\u00a0/g, "&nbsp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const COLORI = {"aliceblue":"#f0f8ff","antiquewhite":"#faebd7","aqua":"#00ffff","aquamarine":"#7fffd4","azure":"#f0ffff","beige":"#f5f5dc","bisque":"#ffe4c4","black":"#000000","blanchedalmond":"#ffebcd","blue":"#0000ff","blueviolet":"#8a2be2","brown":"#a52a2a","burlywood":"#deb887","cadetblue":"#5f9ea0","chartreuse":"#7fff00","chocolate":"#d2691e","coral":"#ff7f50","cornflowerblue":"#6495ed","cornsilk":"#fff8dc","crimson":"#dc143c","cyan":"#00ffff","darkblue":"#00008b","darkcyan":"#008b8b","darkgoldenrod":"#b8860b","darkgray":"#a9a9a9","darkgrey":"#a9a9a9","darkgreen":"#006400","darkkhaki":"#bdb76b","darkmagenta":"#8b008b","darkolivegreen":"#556b2f","darkorange":"#ff8c00","darkorchid":"#9932cc","darkred":"#8b0000","darksalmon":"#e9967a","darkseagreen":"#8fbc8f","darkslateblue":"#483d8b","darkslategray":"#2f4f4f","darkslategrey":"#2f4f4f","darkturquoise":"#00ced1","darkviolet":"#9400d3","deeppink":"#ff1493","deepskyblue":"#00bfff","dimgray":"#696969","dimgrey":"#696969","dodgerblue":"#1e90ff","firebrick":"#b22222","floralwhite":"#fffaf0","forestgreen":"#228b22","fuchsia":"#ff00ff","gainsboro":"#dcdcdc","ghostwhite":"#f8f8ff","gold":"#ffd700","goldenrod":"#daa520","gray":"#808080","grey":"#808080","green":"#008000","greenyellow":"#adff2f","honeydew":"#f0fff0","hotpink":"#ff69b4","indianred":"#cd5c5c","indigo":"#4b0082","ivory":"#fffff0","khaki":"#f0e68c","lavender":"#e6e6fa","lavenderblush":"#fff0f5","lawngreen":"#7cfc00","lemonchiffon":"#fffacd","lightblue":"#add8e6","lightcoral":"#f08080","lightcyan":"#e0ffff","lightgoldenrodyellow":"#fafad2","lightgreen":"#90ee90","lightgray":"#d3d3d3","lightgrey":"#d3d3d3","lightpink":"#ffb6c1","lightsalmon":"#ffa07a","lightseagreen":"#20b2aa","lightskyblue":"#87cefa","lightslategray":"#778899","lightslategrey":"#778899","lightsteelblue":"#b0c4de","lightyellow":"#ffffe0","lime":"#00ff00","limegreen":"#32cd32","linen":"#faf0e6","magenta":"#ff00ff","maroon":"#800000","mediumaquamarine":"#66cdaa","mediumblue":"#0000cd","mediumorchid":"#ba55d3","mediumpurple":"#9370db","mediumseagreen":"#3cb371","mediumslateblue":"#7b68ee","mediumspringgreen":"#00fa9a","mediumturquoise":"#48d1cc","mediumvioletred":"#c71585","midnightblue":"#191970","mintcream":"#f5fffa","mistyrose":"#ffe4e1","moccasin":"#ffe4b5","navajowhite":"#ffdead","navy":"#000080","oldlace":"#fdf5e6","olive":"#808000","olivedrab":"#6b8e23","orange":"#ffa500","orangered":"#ff4500","orchid":"#da70d6","palegoldenrod":"#eee8aa","palegreen":"#98fb98","paleturquoise":"#afeeee","palevioletred":"#db7093","papayawhip":"#ffefd5","peachpuff":"#ffdab9","peru":"#cd853f","pink":"#ffc0cb","plum":"#dda0dd","powderblue":"#b0e0e6","purple":"#800080","rebeccapurple":"#663399","red":"#ff0000","rosybrown":"#bc8f8f","royalblue":"#4169e1","saddlebrown":"#8b4513","salmon":"#fa8072","sandybrown":"#f4a460","seagreen":"#2e8b57","seashell":"#fff5ee","sienna":"#a0522d","silver":"#c0c0c0","skyblue":"#87ceeb","slateblue":"#6a5acd","slategray":"#708090","slategrey":"#708090","snow":"#fffafa","springgreen":"#00ff7f","steelblue":"#4682b4","tan":"#d2b48c","teal":"#008080","thistle":"#d8bfd8","tomato":"#ff6347","turquoise":"#40e0d0","violet":"#ee82ee","wheat":"#f5deb3","white":"#ffffff","whitesmoke":"#f5f5f5","yellow":"#ffff00","yellowgreen":"#9acd32"};
function rgb(v) {
  v = String(v).trim().toLowerCase();
  if (v === "transparent") return "0,0,0,0";
  if (Object.prototype.hasOwnProperty.call(COLORI, v)) v = COLORI[v];
  let m = /^#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/.exec(v);
  if (m) {
    let h = m[1];
    if (h.length < 6) h = h.replace(/./g, "$&$&");
    const n = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
    return n.join(",") + (h.length === 8 && h.slice(6) !== "ff" ? "," + parseInt(h.slice(6), 16) / 255 : "");
  }
  m = /^rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)(?:[\s,/]+([\d.]+))?\s*\)$/.exec(v);
  return m ? [m[1], m[2], m[3]].map(x => Math.min(255, +x)).join(",") + (m[4] && +m[4] !== 1 ? "," + +m[4] : "") : null;
}

/* ------------------------------------------------------------------ stile */
const cammello = p => p.replace(/-([a-z])/g, (_, c) => c.toUpperCase());
const trattini = p => p === "cssFloat" ? "float" : p.replace(/[A-Z]/g, c => "-" + c.toLowerCase());
const CON_UNITA = /^(width|height|(min|max)-(width|height)|font-size|(margin|padding)(-(top|right|bottom|left))?|top|right|bottom|left|border(-(top|right|bottom|left))?-width|border-radius|gap|letter-spacing|text-indent)$/;
/* il browser ignora i valori sbagliati: un colore che non esiste, una misura senza unità */
function valido(p, v) {
  if (/^(inherit|initial|unset|revert)$/.test(v) || /^(var|calc|min|max|clamp)\(/.test(v)) return true;
  if (/^(color|background-color|border(-\w+)?-color)$/.test(p)) return rgb(v) !== null || v === "currentcolor" || /^(hsla?|hwb|lab|lch|oklch|oklab|color|color-mix)\(/.test(v);
  if (CON_UNITA.test(p)) return !/^[+-]?[\d.]+$/.test(v) || +v === 0;
  if (p === "display") return /^(none|block|inline|inline-block|flex|inline-flex|grid|inline-grid|table|table-row|table-cell|list-item|contents|flow-root)$/.test(v);
  if (p === "visibility") return /^(visible|hidden|collapse)$/.test(v);
  return true;
}
function leggiStile(testo) {
  const m = new Map();
  for (const d of String(testo || "").split(/;(?![^(]*\))/)) {
    const i = d.indexOf(":");
    if (i > 0) mettiStile(m, d.slice(0, i).trim().toLowerCase(), d.slice(i + 1).replace(/!\s*important/i, "").trim());
  }
  return m;
}
function mettiStile(m, p, v) {
  v = String(v == null ? "" : v).trim();
  if (v === "") { m.delete(p); return; }
  const basso = /url\(|["']/.test(v) ? v : v.toLowerCase();
  if (valido(p, basso)) { m.delete(p); m.set(p, basso); }
}
function stileDi(el) {
  const m = el._stile;
  const metodi = {
    setProperty(p, v) { mettiStile(m, String(p).toLowerCase(), v); }, getPropertyValue(p) { return m.get(p) || ""; },
    removeProperty(p) { const v = m.get(p) || ""; m.delete(p); return v; }
  };
  return new Proxy(metodi, {
    get(t, p) {
      if (typeof p !== "string" || p in t) return t[p];
      if (p === "cssText") return [...m].map(x => x[0] + ": " + x[1] + ";").join(" ");
      if (p === "length") return m.size;
      return leggiDaMappa(m, trattini(p));
    },
    set(t, p, v) {
      if (p === "cssText") { m.clear(); for (const [k, x] of leggiStile(v)) m.set(k, x); }
      else mettiStile(m, trattini(String(p)), v);
      return true;
    }
  });
}
/* background: yellow vale anche come background-color, e viceversa in lettura */
function leggiDaMappa(m, p) {
  if (p === "background-color" && m.has("background")) {
    const chiavi = [...m.keys()];
    if (chiavi.indexOf("background") > chiavi.indexOf("background-color")) return m.get("background").split(/\s+/).find(x => rgb(x) !== null) || "";
  }
  if (p === "background" && !m.has("background") && m.has("background-color")) return m.get("background-color");
  return m.get(p) || "";
}
const IN_LINEA = /^(a|abbr|b|button|code|em|i|img|input|label|mark|q|s|select|small|span|strong|sub|sup|textarea|u)$/;
const EREDITA = /^(color|font.*|text-align|visibility|line-height|cursor|list-style.*)$/;
function calcolato(el, p) {
  const proprio = leggiDaMappa(el._stile, p);
  if (proprio) return proprio;
  let meglio = null;
  D.css.forEach((r, i) => {
    const m = leggiDaMappa(new Map(r.dichiarazioni.filter(d => valido(d[0], d[1].toLowerCase()))), p);
    if (!m) return;
    let sel; try { sel = leggiSelettore(r.selettore); } catch (e) { return; }
    for (const uno of sel) if (corrisponde(el, uno)) {
      const forza = peso(uno) * 10000 + i;
      if (!meglio || forza >= meglio[0]) meglio = [forza, m];
    }
  });
  if (meglio) return meglio[1].replace(/\s*!important/i, "");
  if (p === "display") {
    if (el.hasAttribute("hidden") || el.localName === "dialog" && !el.open || /^(script|style|head|title|meta|link)$/.test(el.localName)) return "none";
    return el.localName === "li" ? "list-item" : IN_LINEA.test(el.localName) ? (/^(button|input|select|textarea)$/.test(el.localName) ? "inline-block" : "inline") : "block";
  }
  const campo = /^(button|input|select|textarea)$/.test(el.localName);
  if (campo && el.disabled && p === "color") return "rgba(16,16,16,0.3)";
  if (campo && el.disabled && p === "background-color" && el.type !== "checkbox" && el.type !== "radio") return "rgba(239,239,239,0.3)";
  if (el.localName === "dialog" && p === "background-color") return "white";
  if (campo && p === "background-color" && !/^(checkbox|radio|range)$/.test(el.type)) return el.localName === "button" || /^(button|submit|reset)$/.test(el.type) || el.localName === "select" ? "#efefef" : "white";
  if (campo && p === "color") return "black";
  if (p === "color" && el.localName === "a" && el.hasAttribute("href")) return "#0000ee";
  if (EREDITA.test(p) && el.parentElement) return calcolato(el.parentElement, p);
  return { visibility: "visible", color: "#000000", "background-color": "transparent", opacity: "1" }[p] || "";
}
function nascosto(el) {
  if (calcolato(el, "visibility") === "hidden") return true;
  for (let e = el; e; e = e.parentElement) if (calcolato(e, "display") === "none") return true;
  return !document.contains(el);
}

/* ------------------------------------------------------------------ selettori */
class ErroreSelettore extends Error {}
function leggiSelettore(testo) {
  return dividi(String(testo), ",").map(uno => {
    const pezzi = [];
    let s = uno.trim(), legame = " ";
    if (!s) throw new ErroreSelettore("'" + testo + "' is not a valid selector.");
    while (s) {
      const c = { tag: null, prove: [], forza: 0 };
      let m, letto = false;
      while (s) {
        if (!letto && (m = /^(\*|[a-z][\w-]*)/i.exec(s))) { if (m[1] !== "*") { c.tag = m[1].toLowerCase(); c.forza += 1; } }
        else if ((m = /^#([\w\u00a0-\uffff-]+)/.exec(s))) { const v = m[1]; c.prove.push(e => e.id === v); c.forza += 100; }
        else if ((m = /^\.([\w\u00a0-\uffff-]+)/.exec(s))) { const v = m[1]; c.prove.push(e => e.classList.contains(v)); c.forza += 10; }
        else if ((m = /^\[\s*([\w-]+)\s*(?:([~|^$*]?=)\s*("[^"]*"|'[^']*'|[\w-]+)\s*)?\]/.exec(s))) {
          const n = m[1].toLowerCase(), op = m[2], v = m[3] ? m[3].replace(/^["']|["']$/g, "") : "";
          c.prove.push(e => {
            const a = e.getAttribute(n);
            if (a === null) return false;
            return !op || (op === "=" ? a === v : op === "^=" ? a.startsWith(v) : op === "$=" ? a.endsWith(v) : op === "*=" ? a.includes(v) : a.split(/\s+/).includes(v));
          });
          c.forza += 10;
        } else if ((m = /^::?([\w-]+)(?:\(((?:[^()]|\([^()]*\))*)\))?/.exec(s))) { c.prove.push(pseudo(m[1], m[2])); c.forza += 10; }
        else break;
        letto = true; s = s.slice(m[0].length);
      }
      if (!letto) throw new ErroreSelettore("'" + testo + "' is not a valid selector.");
      pezzi.push([legame, c]);
      const l = /^\s*([>+~])\s*|^\s+/.exec(s);
      if (!l) { if (s) throw new ErroreSelettore("'" + testo + "' is not a valid selector."); break; }
      legame = l[1] || " "; s = s.slice(l[0].length);
      if (!s && l[1]) throw new ErroreSelettore("'" + testo + "' is not a valid selector.");
    }
    return pezzi;
  });
}
function dividi(s, sep) {
  const v = [""]; let dentro = 0;
  for (const c of s) { if ("([".includes(c)) dentro++; if (")]".includes(c)) dentro--; if (c === sep && !dentro) v.push(""); else v[v.length - 1] += c; }
  return v;
}
function pseudo(nome, arg) {
  const posto = e => fratelli(e).indexOf(e) + 1, fratelli = e => e.parentNode ? [...e.parentNode.children] : [e];
  switch (nome) {
    case "first-child": return e => posto(e) === 1;
    case "last-child": return e => posto(e) === fratelli(e).length;
    case "only-child": return e => fratelli(e).length === 1;
    case "first-of-type": return e => fratelli(e).filter(x => x.localName === e.localName)[0] === e;
    case "last-of-type": return e => fratelli(e).filter(x => x.localName === e.localName).pop() === e;
    case "nth-child": case "nth-of-type": {
      const t = arg.trim().replace(/^odd$/, "2n+1").replace(/^even$/, "2n").replace(/\s+/g, ""), m = /^([+-]?\d*)n([+-]\d+)?$/.exec(t);
      const a = m ? (/^[+-]?$/.test(m[1]) ? +(m[1] + "1") : +m[1]) : 0, b = m ? +(m[2] || 0) : +t;
      return e => {
        const i = nome === "nth-child" ? posto(e) : fratelli(e).filter(x => x.localName === e.localName).indexOf(e) + 1;
        return a ? (i - b) / a >= 0 && (i - b) % a === 0 : i === b;
      };
    }
    case "checked": return e => !!e.checked || (e.localName === "option" && e.selected);
    case "disabled": return e => e.disabled === true;
    case "enabled": return e => /^(button|input|select|textarea)$/.test(e.localName) && !e.disabled;
    case "empty": return e => !e.childNodes.length;
    case "root": return e => e.localName === "html";
    case "not": { const s = leggiSelettore(arg); return e => !s.some(x => corrisponde(e, x)); }
    case "is": case "where": { const s = leggiSelettore(arg); return e => s.some(x => corrisponde(e, x)); }
    default: return () => false;             // :hover, ::before…: qui non succedono mai
  }
}
const provaPezzo = (e, c) => (!c.tag || c.tag === e.localName) && c.prove.every(f => f(e));
function corrisponde(el, pezzi, i = pezzi.length - 1) {
  if (!provaPezzo(el, pezzi[i][1])) return false;
  if (i === 0) return true;
  const l = pezzi[i][0];
  if (l === ">") return !!el.parentElement && corrisponde(el.parentElement, pezzi, i - 1);
  if (l === "+") return !!el.previousElementSibling && corrisponde(el.previousElementSibling, pezzi, i - 1);
  if (l === "~") { for (let e = el.previousElementSibling; e; e = e.previousElementSibling) if (corrisponde(e, pezzi, i - 1)) return true; return false; }
  for (let e = el.parentElement; e; e = e.parentElement) if (corrisponde(e, pezzi, i - 1)) return true;
  return false;
}
const peso = pezzi => pezzi.reduce((s, p) => s + p[1].forza, 0);

/* ------------------------------------------------------------------ nodi */
/* gli elenchi del DOM non sono array: NodeList ha forEach, HTMLCollection no, nessuno dei due ha map o filter */
class HTMLCollection {
  constructor(v) { v.forEach((e, i) => { this[i] = e; }); Object.defineProperty(this, "length", { value: v.length }); }
  item(i) { return this[i] || null; }
  namedItem(n) { return [...this].find(e => e.id === n || e.getAttribute("name") === n) || null; }
  [Symbol.iterator]() { let i = 0; return { next: () => i < this.length ? { value: this[i++], done: false } : { value: undefined, done: true } }; }
}
class NodeList extends HTMLCollection {
  forEach(f, io) { [...this].forEach((e, i) => f.call(io, e, i, this)); }
  entries() { return [...this].entries(); }
  keys() { return [...this].keys(); }
  values() { return [...this].values(); }
}
delete NodeList.prototype.namedItem;

const nascondi = (o, campi) => { for (const k in campi) Object.defineProperty(o, k, { value: campi[k], writable: true, configurable: true, enumerable: false }); };
class EventTarget {
  constructor() { nascondi(this, { _ascolta: {}, _su: {} }); }
  addEventListener(tipo, f, opz) {
    if (f != null && typeof f !== "function" && typeof f !== "object") throw new TypeError("Failed to execute 'addEventListener' on 'EventTarget': parameter 2 is not of type 'Object'.");
    if (f == null) { stato.sordi.push([this, tipo]); return; }
    const l = this._ascolta[tipo] = this._ascolta[tipo] || [], cattura = opz === true || !!(opz && opz.capture);
    if (!l.some(x => x.f === f && x.cattura === cattura)) l.push({ f, cattura, unaVolta: !!(opz && opz.once) });
  }
  removeEventListener(tipo, f) { this._ascolta[tipo] = (this._ascolta[tipo] || []).filter(x => x.f !== f); }
  dispatchEvent(ev) { return lancia(this, ev); }
}
class Event {
  constructor(tipo, opz) {
    opz = opz || {};
    Object.assign(this, opz);
    this.type = String(tipo); this.bubbles = !!opz.bubbles; this.cancelable = !!opz.cancelable;
    this.defaultPrevented = false; this.target = null; this.currentTarget = null; this.timeStamp = stato.ora;
    nascondi(this, { _ferma: false, _fermaSubito: false });
  }
  preventDefault() { if (this.cancelable) this.defaultPrevented = true; }
  stopPropagation() { this._ferma = true; }
  stopImmediatePropagation() { this._ferma = this._fermaSubito = true; }
}
class CustomEvent extends Event { constructor(t, o) { super(t, o); this.detail = o && o.detail !== undefined ? o.detail : null; } }
function lancia(dove, ev) {
  const via = [];
  ev.target = dove;
  for (let n = dove; n; n = n.parentNode) via.push(n);
  if (via[via.length - 1] === document && dove !== document || dove === document) via.push(finestra);
  const chiama = (n, cattura) => {
    ev.currentTarget = n === finestra ? globale : n;
    const io = ev.currentTarget;
    const lista = (n._ascolta[ev.type] || []).filter(x => x.cattura === cattura);
    if (!cattura) {
      const f = n === finestra ? globale["on" + ev.type] : n._su[ev.type];
      if (typeof f === "function") lista.unshift({ f, su: true });
    }
    for (const x of lista) {
      if (ev._fermaSubito) return;
      if (x.unaVolta) n._ascolta[ev.type] = n._ascolta[ev.type].filter(y => y !== x);
      stato.sentito = true;
      const primaEvento = ambiente.event;
      Object.defineProperty(ambiente, "event", { value: ev, writable: true, configurable: true, enumerable: false });
      protetto(() => {
        const r = typeof x.f === "function" ? x.f.call(io, ev) : x.f.handleEvent(ev);
        if (x.su && r === false) ev.preventDefault();
      });
      ambiente.event = primaEvento;
    }
  };
  for (let i = via.length - 1; i > 0 && !ev._ferma; i--) chiama(via[i], true);
  if (!ev._ferma) { chiama(dove, true); if (!ev._fermaSubito) chiama(dove, false); }
  for (let i = 1; ev.bubbles && i < via.length && !ev._ferma; i++) chiama(via[i], false);
  return !ev.defaultPrevented;
}

class Node extends EventTarget {
  constructor() { super(); nascondi(this, { parentNode: null, _figli: [] }); }
  get childNodes() { return new NodeList(this._figli); }
  get children() { return new HTMLCollection(this._figli.filter(x => x instanceof Element)); }
  get childElementCount() { return this.children.length; }
  get firstChild() { return this._figli[0] || null; }
  get lastChild() { return this._figli[this._figli.length - 1] || null; }
  get firstElementChild() { return this.children[0] || null; }
  get lastElementChild() { const c = this.children; return c[c.length - 1] || null; }
  get parentElement() { return this.parentNode instanceof Element ? this.parentNode : null; }
  get ownerDocument() { return document; }
  get isConnected() { return document.contains(this); }
  _vicino(passo, soloElementi) {
    if (!this.parentNode) return null;
    const f = this.parentNode._figli;
    for (let i = f.indexOf(this) + passo; i >= 0 && i < f.length; i += passo) if (!soloElementi || f[i] instanceof Element) return f[i];
    return null;
  }
  get nextSibling() { return this._vicino(1); }
  get previousSibling() { return this._vicino(-1); }
  get nextElementSibling() { return this._vicino(1, true); }
  get previousElementSibling() { return this._vicino(-1, true); }
  hasChildNodes() { return this._figli.length > 0; }
  contains(n) { for (; n; n = n.parentNode) if (n === this) return true; return false; }
  _metti(nodi, posto) {
    for (let n of nodi) {
      if (!(n instanceof Node)) n = new Text(String(n));
      if (n.contains(this)) throw new Error("Failed to execute 'appendChild' on 'Node': The new child element contains the parent.");
      if (n instanceof DocumentFragment) { const v = n._figli.slice(); this._metti(v, posto); posto += v.length; continue; }
      if (n.parentNode) { const p = n.parentNode._figli, i = p.indexOf(n); p.splice(i, 1); if (n.parentNode === this && i < posto) posto--; }
      this._figli.splice(posto++, 0, n); n.parentNode = this;
    }
  }
  appendChild(n) {
    if (!(n instanceof Node)) throw new TypeError("Failed to execute 'appendChild' on 'Node': parameter 1 is not of type 'Node'.");
    this._metti([n], this._figli.length); return n;
  }
  insertBefore(n, prima) {
    if (!(n instanceof Node)) throw new TypeError("Failed to execute 'insertBefore' on 'Node': parameter 1 is not of type 'Node'.");
    this._metti([n], prima ? this._figli.indexOf(prima) : this._figli.length); return n;
  }
  append(...v) { this._metti(v, this._figli.length); }
  prepend(...v) { this._metti(v, 0); }
  before(...v) { this.parentNode._metti(v, this.parentNode._figli.indexOf(this)); }
  after(...v) { this.parentNode._metti(v, this.parentNode._figli.indexOf(this) + 1); }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  removeChild(n) {
    const i = this._figli.indexOf(n);
    if (!(n instanceof Node)) throw new TypeError("Failed to execute 'removeChild' on 'Node': parameter 1 is not of type 'Node'.");
    if (i < 0) throw new Error("Failed to execute 'removeChild' on 'Node': The node to be removed is not a child of this node.");
    this._figli.splice(i, 1); n.parentNode = null; return n;
  }
  replaceChild(nuovo, vecchio) { this.insertBefore(nuovo, vecchio); return this.removeChild(vecchio); }
  replaceWith(...v) { this.before(...v); this.remove(); }
  replaceChildren(...v) { this._svuota(); this.append(...v); }
  _svuota() { for (const n of this._figli) n.parentNode = null; this._figli.length = 0; }
  get textContent() { return this._figli.map(n => n instanceof Comment ? "" : n.textContent).join(""); }
  set textContent(v) { this._svuota(); if (v != null && String(v) !== "") this._metti([new Text(String(v))], 0); }
  get nodeValue() { return null; }
  cloneNode(tutto) {
    const c = this._copia();
    if (tutto) for (const n of this._figli) c._metti([n.cloneNode(true)], c._figli.length);
    return c;
  }
  _tutti() { const v = []; for (const n of this._figli) if (n instanceof Element) v.push(n, ...n._tutti()); return v; }
  querySelectorAll(s) { const sel = leggiSelettore(s); return new NodeList(this._tutti().filter(e => sel.some(x => corrisponde(e, x)))); }
  querySelector(s) { const sel = leggiSelettore(s); return this._tutti().find(e => sel.some(x => corrisponde(e, x))) || null; }
  getElementsByTagName(t) { t = String(t).toLowerCase(); return new HTMLCollection(this._tutti().filter(e => t === "*" || e.localName === t)); }
  getElementsByClassName(c) { const v = String(c).split(/\s+/).filter(Boolean); return new HTMLCollection(v.length ? this._tutti().filter(e => v.every(x => e.classList.contains(x))) : []); }
}
class Text extends Node {
  constructor(t) { super(); nascondi(this, { data: String(t) }); }
  get nodeType() { return 3; } get nodeName() { return "#text"; }
  get textContent() { return this.data; } set textContent(v) { this.data = String(v); }
  get nodeValue() { return this.data; } set nodeValue(v) { this.data = String(v); }
  _copia() { return new Text(this.data); }
}
class Comment extends Text { get nodeType() { return 8; } get nodeName() { return "#comment"; } _copia() { return new Comment(this.data); } }
class DocumentFragment extends Node { get nodeType() { return 11; } _copia() { return new DocumentFragment(); } }

const VUOTI = /^(area|base|br|col|embed|hr|img|input|link|meta|param|source|track|wbr)$/;
const EVENTI = ["click", "dblclick", "input", "change", "submit", "reset", "keydown", "keyup", "keypress", "mouseover", "mouseout", "mouseenter",
  "mouseleave", "mousedown", "mouseup", "mousemove", "focus", "blur", "load", "error", "contextmenu", "invalid", "select", "scroll", "toggle"];
class Element extends Node {
  constructor(tag) {
    super();
    nascondi(this, { localName: tag, _attr: new Map(), _stile: new Map(), _valore: null, _spuntato: null, _scelta: null, _libero: undefined, _riga: 1 });
  }
  get nodeType() { return 1; }
  get tagName() { return this.localName.toUpperCase(); }
  get nodeName() { return this.tagName; }
  _copia() { const c = new Element(this.localName); for (const [k, v] of this._attr) c.setAttribute(k, v); c._valore = this._valore; c._spuntato = this._spuntato; return c; }
  getAttribute(n) {
    n = String(n).toLowerCase();
    if (n === "style" && this._stile.size) return this.style.cssText;
    return this._attr.has(n) ? this._attr.get(n) : null;
  }
  setAttribute(n, v) {
    n = String(n).toLowerCase(); v = String(v);
    this._attr.set(n, v);
    if (n === "style") { this._stile.clear(); for (const [k, x] of leggiStile(v)) this._stile.set(k, x); }
    else if (n === "id") nomeGlobale(v);
    else if (n.startsWith("on") && EVENTI.includes(n.slice(2))) this._su[n.slice(2)] = daAttributo(n, v);
  }
  removeAttribute(n) { n = String(n).toLowerCase(); this._attr.delete(n); if (n === "style") this._stile.clear(); if (n.startsWith("on")) delete this._su[n.slice(2)]; }
  hasAttribute(n) { return this._attr.has(String(n).toLowerCase()); }
  toggleAttribute(n, si) { const c = si === undefined ? !this.hasAttribute(n) : si; if (c) this.setAttribute(n, this.getAttribute(n) || ""); else this.removeAttribute(n); return c; }
  getAttributeNames() { return [...this._attr.keys()]; }
  get id() { return this.getAttribute("id") || ""; } set id(v) { this.setAttribute("id", v); }
  get className() { return this.getAttribute("class") || ""; } set className(v) { this.setAttribute("class", v); }
  get htmlFor() { return this.getAttribute("for") || ""; } set htmlFor(v) { this.setAttribute("for", v); }
  get classList() {
    const el = this, leggi = () => el.className.split(/\s+/).filter(Boolean);
    const scrivi = v => el.setAttribute("class", [...new Set(v)].join(" "));
    const prova = c => { if (c === "" || /\s/.test(c)) throw new Error("Failed to execute on 'DOMTokenList': The token provided ('" + c + "') must not be empty or contain spaces."); return String(c); };
    return {
      add(...c) { scrivi(leggi().concat(c.map(prova))); }, remove(...c) { c.map(prova); if (leggi().some(x => c.includes(x))) scrivi(leggi().filter(x => !c.includes(x))); },
      contains(c) { return leggi().includes(String(c)); },
      toggle(c, si) { prova(c); const v = si === undefined ? !leggi().includes(c) : !!si; if (v) this.add(c); else this.remove(c); return v; },
      replace(a, b) { const v = leggi(), i = v.indexOf(a); if (i < 0) return false; v[i] = b; scrivi(v); return true; },
      item(i) { return leggi()[i] || null; }, forEach(f) { leggi().forEach(f); }, entries: () => leggi().entries(), keys: () => leggi().keys(), values: () => leggi().values(), get length() { return leggi().length; }, get value() { return el.className; },
      toString() { return el.className; }, [Symbol.iterator]() { return leggi()[Symbol.iterator](); }
    };
  }
  get style() { return stileDi(this); } set style(v) { this.setAttribute("style", v); }
  get dataset() {
    const el = this;
    return new Proxy({}, {
      get: (_, p) => typeof p === "string" && el.hasAttribute("data-" + trattini(p)) ? el.getAttribute("data-" + trattini(p)) : undefined,
      set: (_, p, v) => { el.setAttribute("data-" + trattini(p), v); return true; }, deleteProperty: (_, p) => { el.removeAttribute("data-" + trattini(p)); return true; },
      has: (_, p) => el.hasAttribute("data-" + trattini(String(p)))
    });
  }
  get innerHTML() { return /^(script|style)$/.test(this.localName) ? this.textContent : this._figli.map(inHTML).join(""); }
  set innerHTML(v) { this._svuota(); leggiHTML(v == null ? "" : String(v), this); }
  get outerHTML() { return inHTML(this); }
  set outerHTML(v) { const f = new DocumentFragment(); leggiHTML(String(v), f); this.replaceWith(f); }
  get innerText() { return testoVisibile(this, "\n"); }
  set innerText(v) { this._svuota(); String(v == null ? "" : v).split("\n").forEach((r, i) => { if (i) this.append(new Element("br")); if (r) this.append(r); }); }
  insertAdjacentHTML(dove, h) { const f = new DocumentFragment(); leggiHTML(String(h), f); this._accanto(dove, f); }
  insertAdjacentText(dove, t) { this._accanto(dove, new Text(t)); }
  insertAdjacentElement(dove, e) { this._accanto(dove, e); return e; }
  _accanto(dove, n) {
    switch (String(dove).toLowerCase()) {
      case "beforebegin": this.before(n); break; case "afterbegin": this.prepend(n); break;
      case "beforeend": this.append(n); break; case "afterend": this.after(n); break;
      default: throw new Error("Failed to execute 'insertAdjacentHTML' on 'Element': The value provided ('" + dove + "') is not one of 'beforebegin', 'afterbegin', 'beforeend', or 'afterend'.");
    }
  }
  matches(s) { return leggiSelettore(s).some(x => corrisponde(this, x)); }
  closest(s) { const sel = leggiSelettore(s); for (let e = this; e; e = e.parentElement) if (sel.some(x => corrisponde(e, x))) return e; return null; }

  /* ------ campi dei moduli */
  get type() { const t = (this.getAttribute("type") || "").toLowerCase(); return this.localName === "button" ? (/^(button|reset)$/.test(t) ? t : "submit") : this.localName === "input" ? t || "text" : this.localName === "select" ? "select-one" : this.localName === "textarea" ? "textarea" : t; }
  set type(v) { this.setAttribute("type", v); }
  _sana(v) {
    v = String(v == null ? "" : v);
    if (this.localName !== "input") return v;
    if (this.type === "number") return /^\s*-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?\s*$/i.test(v) && !/\.$/.test(v.trim()) ? v.trim() : "";
    if (this.type === "range") {
      const min = +(this.getAttribute("min") || 0), max = +(this.getAttribute("max") || 100);
      return String(Math.max(min, Math.min(max, v === "" || isNaN(v) ? min + (max - min) / 2 : +v)));
    }
    if (this.type === "date") return /^\d{4}-\d\d-\d\d$/.test(v) ? v : "";
    if (this.type === "color") return /^#[0-9a-f]{6}$/i.test(v) ? v.toLowerCase() : "#000000";
    return v.replace(/[\r\n]/g, "");
  }
  get value() {
    if (/^(input|textarea|select)$/.test(this.localName)) { if (stato.fase === "passi") this._lettoDopo = true; else nascondi(this, { _lettoPrima: true }); }
    return this._leggiValore();
  }
  _leggiValore() {
    switch (this.localName) {
      case "input":
        if (/^(checkbox|radio)$/.test(this.type)) return this.hasAttribute("value") ? this.getAttribute("value") : "on";
        return this._sana(this._valore !== null ? this._valore : this.getAttribute("value"));
      case "textarea": return this._valore !== null ? this._valore : this.textContent.replace(/^\n/, "");
      case "select": { const o = this.selectedOptions[0]; return o ? o.value : ""; }
      case "option": return this.hasAttribute("value") ? this.getAttribute("value") : pulito(this.textContent);
      case "button": case "param": case "data": return this.getAttribute("value") || "";
      default: return this._libero;            // un paragrafo non ha value: è una proprietà qualsiasi
    }
  }
  set value(v) {
    switch (this.localName) {
      case "input": if (/^(checkbox|radio|submit|button|reset|hidden)$/.test(this.type)) this.setAttribute("value", v); else this._valore = this._sana(v); break;
      case "textarea": this._valore = String(v == null ? "" : v); break;
      case "select": this._scelta = [...this.options].find(o => o.value === String(v)) || false; break;
      case "option": case "button": case "param": case "data": this.setAttribute("value", v); break;
      default: this._libero = v;
    }
  }
  get valueAsNumber() { const v = this._leggiValore(); return v === "" ? NaN : +v; }
  set valueAsNumber(v) { this.value = v; }
  get defaultValue() { return this.getAttribute("value") || ""; }
  get options() { return this.localName === "select" ? new HTMLCollection(this._tutti().filter(e => e.localName === "option")) : undefined; }
  get selectedOptions() {
    const o = [...this.options], c = this._scelta;
    if (c === false) return [];
    if (c && o.includes(c)) return [c];
    const p = o.filter(x => x.hasAttribute("selected")).pop() || o.find(x => !x.hasAttribute("disabled"));
    return p ? [p] : [];
  }
  get selectedIndex() { return this.localName === "select" ? [...this.options].indexOf(this.selectedOptions[0]) : undefined; }
  set selectedIndex(i) { this._scelta = this.options[i] || false; }
  get selected() { const s = this.closest("select"); return s ? s.selectedOptions[0] === this : this.hasAttribute("selected"); }
  set selected(v) { const s = this.closest("select"); if (s && v) s._scelta = this; }
  add(o) { this.append(o); }
  get checked() { return this.localName === "input" ? (this._spuntato !== null ? this._spuntato : this.hasAttribute("checked")) : this._spuntato === null ? undefined : this._spuntato; }
  set checked(v) {
    if (stato.fase !== "passi") nascondi(this, { _lettoPrima: false });
    if (v && this.type === "radio") for (const r of gruppo(this)) r._spuntato = false;
    this._spuntato = this.localName === "input" ? !!v : v;
  }
  get form() { return this.closest("form"); }
  get elements() { return new HTMLCollection(this._tutti().filter(e => /^(input|select|textarea|button)$/.test(e.localName))); }
  get labels() { return new NodeList(document._tutti().filter(e => e.localName === "label" && (e.htmlFor === this.id && this.id || e.contains(this)))); }
  checkValidity() { return !campoNonValido(this); }
  reportValidity() { return this.checkValidity(); }
  setCustomValidity(t) { nascondi(this, { _personale: String(t) }); }
  reset() {
    if (!lancia(this, new Event("reset", { bubbles: true, cancelable: true }))) return;
    for (const e of this.elements) { e._valore = null; e._spuntato = null; e._scelta = null; }
  }
  submit() { ricarica(this); }
  requestSubmit() { inviaModulo(this); }
  click() { if (!this.disabled) premi(this); }
  focus() { document.activeElement = this; lancia(this, new Event("focus")); }
  blur() { lancia(this, new Event("blur")); }
  get attributes() { return [...this._attr].map(([name, value]) => ({ name, value })); }
  hasAttributes() { return this._attr.size > 0; }
  get outerText() { return this.innerText; }
  item(i) { return this.options ? this.options.item(i) : undefined; }
  isSameNode(n) { return n === this; } isEqualNode(n) { return !!n && inHTML(n) === inHTML(this); } getRootNode() { return document; } normalize() {}
  scrollTo() {} scrollBy() {} scroll() {} getClientRects() { return []; }
  checkVisibility() { return !nascosto(this); }
  select() {} scrollIntoView() {} setSelectionRange() {} setPointerCapture() {} play() { return Promise.resolve(); } pause() {} load() {}
  animate() { return { cancel() {}, finish() {}, play() {}, pause() {} }; }
  getBoundingClientRect() { return { x: 0, y: 0, top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0 }; }
  get offsetWidth() { return 0; } get offsetHeight() { return 0; } get clientWidth() { return 0; } get clientHeight() { return 0; } get offsetTop() { return 0; } get offsetLeft() { return 0; }

  /* ------ tabelle */
  get rows() { return this.localName === "textarea" ? +(this.getAttribute("rows") || 2) : new HTMLCollection(this._tutti().filter(e => e.localName === "tr")); }
  get cells() { return new HTMLCollection(this._figli.filter(e => /^(td|th)$/.test(e.localName))); }
  get tBodies() { return new HTMLCollection(this._figli.filter(e => e.localName === "tbody")); }
  insertRow(i = -1) {
    const r = [...this.rows], tr = new Element("tr");
    if (i === -1 || i === r.length) {
      if (this.localName === "table") { let b = [...this.tBodies].pop(); if (!b && !r.length) { b = new Element("tbody"); this.append(b); } (r.length ? r[r.length - 1].parentNode : b).append(tr); }
      else this.append(tr);
    } else r[i].before(tr);
    return tr;
  }
  deleteRow(i) { const r = [...this.rows]; r[i === -1 ? r.length - 1 : i].remove(); }
  insertCell(i = -1) { const c = [...this.cells], td = new Element("td"); if (i === -1 || i === c.length) this.append(td); else c[i].before(td); return td; }
  deleteCell(i) { const c = [...this.cells]; c[i === -1 ? c.length - 1 : i].remove(); }
}
for (const p of ["title", "name", "alt", "placeholder", "min", "max", "step", "target", "action", "method", "lang", "rel", "src", "href", "pattern"])
  Object.defineProperty(Element.prototype, p, { get() { return this.getAttribute(p) || ""; }, set(v) { this.setAttribute(p, v); }, configurable: true });
for (const p of ["disabled", "hidden", "required", "multiple", "autofocus", "open", "readOnly"])
  Object.defineProperty(Element.prototype, p, { get() { return this.hasAttribute(p); }, set(v) { this.toggleAttribute(p, !!v); }, configurable: true });
for (const t of EVENTI)
  Object.defineProperty(Element.prototype, "on" + t, {
    get() { return this._su[t] || null; }, configurable: true,
    set(f) { if (f == null) stato.sordi.push([this, t]); this._su[t] = typeof f === "function" ? f : null; }
  });
/* proprietà che hanno solo alcuni elementi: negli altri sono una proprietà qualsiasi, come nel browser */
function soloPer(tag, nome, leggi, scrivi) {
  Object.defineProperty(Element.prototype, nome, {
    get() { return tag.test(this.localName) ? leggi.call(this) : undefined; }, configurable: true,
    set(v) { if (!tag.test(this.localName)) Object.defineProperty(this, nome, { value: v, writable: true, configurable: true, enumerable: true }); else if (scrivi) scrivi.call(this, v); }
  });
}
const CAMPI = /^(input|select|textarea|button)$/;
soloPer(/^(option|a|title|script)$/, "text", function () { return this.localName === "option" ? pulito(this.textContent) : this.textContent; }, function (v) { this.textContent = v; });
soloPer(/^option$/, "label", function () { return this.getAttribute("label") || pulito(this.textContent); }, function (v) { this.setAttribute("label", v); });
soloPer(/^option$/, "index", function () { const c = this.closest("select"); return c ? [...c.options].indexOf(this) : 0; });
soloPer(/^(select|form)$/, "length", function () { return this.localName === "select" ? this.options.length : this.elements.length; });
soloPer(/^tr$/, "rowIndex", function () { const t = this.closest("table"); return t ? [...t.rows].indexOf(this) : -1; });
soloPer(/^(td|th)$/, "cellIndex", function () { return [...this.parentNode.cells].indexOf(this); });
soloPer(/^table$/, "tHead", function () { return this._figli.find(e => e.localName === "thead") || null; });
soloPer(/^table$/, "tFoot", function () { return this._figli.find(e => e.localName === "tfoot") || null; });
for (const [p, a] of [["colSpan", "colspan"], ["rowSpan", "rowspan"]]) soloPer(/^(td|th)$/, p, function () { return +(this.getAttribute(a) || 1); }, function (v) { this.setAttribute(a, v); });
for (const [p, a] of [["maxLength", "maxlength"], ["minLength", "minlength"]]) soloPer(CAMPI, p, function () { return this.hasAttribute(a) ? +this.getAttribute(a) : -1; }, function (v) { this.setAttribute(a, v); });
for (const p of ["width", "height"]) soloPer(/^(img|canvas|video|iframe)$/, p, function () { return +(this.getAttribute(p) || (this.localName === "canvas" ? { width: 300, height: 150 }[p] : 0)); }, function (v) { this.setAttribute(p, v); });
soloPer(/^input$/, "defaultChecked", function () { return this.hasAttribute("checked"); }, function (v) { this.toggleAttribute("checked", !!v); });
soloPer(CAMPI, "validity", function () { return { valid: !campoNonValido(this), valueMissing: this.required && this._leggiValore() === "" }; });
soloPer(CAMPI, "validationMessage", function () { return campoNonValido(this) ? this._personale || "Valore non valido" : ""; });
for (const [p, segno] of [["stepUp", 1], ["stepDown", -1]]) soloPer(/^input$/, p, function () { return n => { this._valore = this._sana(+this._leggiValore() + segno * (n || 1) * +(this.step || 1)); }; });
for (const p of ["selectionStart", "selectionEnd"]) soloPer(/^(input|textarea)$/, p, function () { return this._leggiValore().length; }, function () {});
soloPer(/^(dialog)$/, "show", function () { return () => { this.open = true; }; });
soloPer(/^(dialog)$/, "showModal", function () { return () => { this.open = true; }; });
soloPer(/^(dialog)$/, "close", function () { return () => { this.open = false; lancia(this, new Event("close")); }; });
soloPer(/^canvas$/, "getContext", function () { return () => new Proxy({}, { get: (t, p) => p in t ? t[p] : p === "measureText" ? () => ({ width: 0 }) : p === "canvas" ? this : () => undefined, set: (t, p, v) => { t[p] = v; return true; } }); });
for (const [p, v] of [["scrollTop", 0], ["scrollLeft", 0], ["scrollHeight", 0], ["scrollWidth", 0], ["tabIndex", 0], ["contentEditable", "inherit"], ["draggable", false], ["spellcheck", true], ["dir", ""], ["currentTime", 0], ["volume", 1], ["paused", true], ["muted", false]])
  Object.defineProperty(Element.prototype, p, { get() { return v; }, set(x) { Object.defineProperty(this, p, { value: x, writable: true, configurable: true, enumerable: true }); }, configurable: true });
const gruppo = r => document._tutti().filter(e => e.localName === "input" && e.type === "radio" && r.name && e.name === r.name && e.form === r.form);

function inHTML(n) {
  if (n instanceof Comment) return "<!--" + n.data + "-->";
  if (n instanceof Text) return scappa(n.data);
  const a = n.getAttributeNames().map(k => " " + k + '="' + n.getAttribute(k).replace(/&/g, "&amp;").replace(/"/g, "&quot;") + '"').join("");
  const s = !n._attr.has("style") && n._stile.size ? ' style="' + n.style.cssText + '"' : "";
  return "<" + n.localName + a + s + ">" + (VUOTI.test(n.localName) ? "" : n.innerHTML + "</" + n.localName + ">");
}
const BLOCCHI = /^(address|article|aside|blockquote|div|dl|dd|dt|fieldset|figure|footer|form|h[1-6]|header|hr|li|main|nav|ol|p|pre|section|table|tr|ul)$/;
function testoVisibile(n, acapo) {
  if (n instanceof Comment) return "";
  if (n instanceof Text) return n.data.replace(/\s+/g, " ");
  if (n.localName === "br") return acapo;
  if (/^(script|style|head)$/.test(n.localName)) return "";
  const cella = f => /^(td|th)$/.test(f.localName) && f.previousElementSibling ? (acapo === " " ? " " : "\t") : "";
  return n._figli.map(f => f instanceof Element && calcolato(f, "display") === "none" ? "" : f instanceof Element && cella(f) ? cella(f) + testoVisibile(f, acapo) : (f instanceof Element && BLOCCHI.test(f.localName) ? acapo + testoVisibile(f, acapo) + acapo : testoVisibile(f, acapo)))
    .join("").replace(/\n[ \n]*\n/g, "\n").replace(/^\n|\n$/g, "");
}

/* ------------------------------------------------------------------ lettura dell'HTML */
const CHIUDE = { li: /^li$/, dt: /^(dt|dd)$/, dd: /^(dt|dd)$/, option: /^option$/, tr: /^(tr|td|th)$/, td: /^(td|th)$/, th: /^(td|th)$/, tbody: /^(tr|td|th|thead|tbody)$/, tfoot: /^(tr|td|th|tbody)$/ };
const LIMITE = { li: /^(ul|ol)$/, dt: /^dl$/, dd: /^dl$/, option: /^(select|datalist)$/, tr: /^table$/, td: /^(table|tr)$/, th: /^(table|tr)$/, tbody: /^table$/, tfoot: /^table$/ };
/* il tag che comincia in posizione i, letto carattere per carattere come fa il browser: anche con le virgolette
   dimenticate. null se lì non c'è un tag. */
function leggiTag(t, i) {
  if (t.startsWith("<!--", i)) { const f = t.indexOf("-->", i + 4); return { commento: t.slice(i + 4, f < 0 ? t.length : f), fine: f < 0 ? t.length : f + 3 }; }
  if (/^<[!?]/.test(t.substr(i, 2))) { const f = t.indexOf(">", i); return { niente: true, fine: f < 0 ? t.length : f + 1 }; }
  const nome = /<(\/?)([a-z][^\s\/>]*)/iy;
  nome.lastIndex = i;
  const m = nome.exec(t);
  if (!m) return null;
  const attr = [], n = t.length;
  let p = nome.lastIndex;
  while (true) {
    while (p < n && /[\s\/]/.test(t[p])) p++;
    if (p >= n) return { niente: true, fine: n };                    // tag mai chiuso: il browser lo butta
    if (t[p] === ">") break;
    let q = p + 1;
    while (q < n && !/[\s\/>=]/.test(t[q])) q++;
    const chiave = t.slice(p, q).toLowerCase();
    let v = "";
    p = q;
    while (p < n && /\s/.test(t[p])) p++;
    if (t[p] === "=") {
      p++;
      while (p < n && /\s/.test(t[p])) p++;
      if (t[p] === '"' || t[p] === "'") {
        q = t.indexOf(t[p], p + 1);
        if (q < 0) return { niente: true, fine: n };
        v = t.slice(p + 1, q); p = q + 1;
      } else { q = p; while (q < n && !/[\s>]/.test(t[q])) q++; v = t.slice(p, q); p = q; }
    }
    attr.push([chiave, entita(v)]);
  }
  return m[1] ? { chiude: m[2].toLowerCase(), fine: p + 1 } : { apre: m[2].toLowerCase(), attr, fine: p + 1 };
}
function leggiHTML(testo, dove, pagina) {
  let i = 0, qui = pagina ? document.documentElement : dove;
  const metti = n => { qui._metti([n], qui._figli.length); return n; };
  const inBody = () => { if (pagina && (qui === document.head || qui === document.documentElement)) qui = document.body; };
  while (i < testo.length) {
    if (pagina) stato.scritto = "";
    const m = leggiTag(testo, i);
    if (!m) {
      let j = testo.indexOf("<", i + 1);
      if (j < 0) j = testo.length;
      const t = entita(testo.slice(i, j));
      if (t.trim()) inBody();
      metti(new Text(t)); i = j; continue;
    }
    i = m.fine;
    if (m.commento !== undefined) { metti(new Comment(m.commento)); continue; }
    if (m.niente) continue;
    if (m.chiude) {
      const t = m.chiude;
      if (pagina && t === "head") { qui = document.documentElement; continue; }
      if (pagina && (t === "body" || t === "html")) continue;
      let e = qui;
      while (e && e !== dove && e.localName !== t) e = e.parentNode;
      if (e && e !== dove && e.localName === t) qui = e.parentNode;
      continue;
    }
    const tag = m.apre, attr = m.attr;
    if (pagina && /^(html|head|body)$/.test(tag)) {
      const e = tag === "html" ? document.documentElement : document[tag];
      for (const [k, v] of attr) if (!e.hasAttribute(k)) e.setAttribute(k, v);
      if (tag === "body" && e._su.load) { globale.onload = e._su.load; delete e._su.load; }
      qui = e; continue;
    }
    if (pagina && qui === document.documentElement) qui = /^(title|meta|link|style|script|base)$/.test(tag) && !document.body._figli.length ? document.head : document.body;
    else if (pagina && qui === document.head && !/^(title|meta|link|style|script|base|noscript)$/.test(tag)) qui = document.body;
    if (CHIUDE[tag]) {
      for (let e = qui; e && e !== dove && !LIMITE[tag].test(e.localName || ""); e = e.parentNode) if (CHIUDE[tag].test(e.localName || "")) qui = e.parentNode;
    } else if (BLOCCHI.test(tag)) for (let e = qui; e && e !== dove; e = e.parentNode) { if (e.localName === "p") { qui = e.parentNode; break; } if (/^(button|td|th|table)$/.test(e.localName || "")) break; }
    if (tag === "tr" && qui.localName === "table") qui = metti(new Element("tbody"));
    const e = new Element(tag);
    for (const [k, v] of attr) if (!e._attr.has(k)) e.setAttribute(k, v);
    metti(e);
    if (/^(input|select|textarea|button)$/.test(tag)) nomeNelModulo(e);
    if (VUOTI.test(tag)) continue;
    if (/^(script|style|textarea|title)$/.test(tag)) {
      const f = new RegExp("</" + tag + "\\s*>", "i").exec(testo.slice(i));
      const dentro = f ? testo.slice(i, i + f.index) : testo.slice(i);
      i = f ? i + f.index + f[0].length : testo.length;
      if (dentro) e._metti([new Text(/^(script|style)$/.test(tag) ? dentro : entita(dentro))], 0);
      if (pagina && tag === "script") {
        e._riga = testo.slice(0, i - (f ? f[0].length : 0) - dentro.length).split("\n").length;
        stato.scritto = ""; eseguiScript(e);
        if (stato.scritto) testo = testo.slice(0, i) + stato.scritto + testo.slice(i);    // document.write
      }
      continue;
    }
    qui = e;
  }
}
/* modulo.email è il campo con name="email" */
function nomeNelModulo(e) {
  const f = e.closest("form");
  for (const n of [e.name, e.id]) if (f && n && !(n in f)) Object.defineProperty(f, n, { get: () => [...f.elements].find(x => x.name === n || x.id === n), configurable: true, enumerable: false });
}

/* ------------------------------------------------------------------ moduli e azioni del browser */
function campoNonValido(e) {
  if (e.localName === "form") return [...e.elements].find(campoNonValido) || null;
  if (e.disabled || !/^(input|select|textarea)$/.test(e.localName)) return null;
  const v = e._leggiValore();
  if (e._personale) return e;
  if (e.required && (e.type === "checkbox" ? !e.checked : e.type === "radio" ? !gruppo(e).concat(e).some(r => r.checked) : v === "")) return e;
  if (v === "" || e.localName !== "input") return null;
  if (e.type === "email" && !/^[^\s@]+@[^\s@]+$/.test(v)) return e;
  if (/^(number|range|date)$/.test(e.type)) {
    const n = x => e.type === "date" ? x : +x;
    if (e.min !== "" && n(v) < n(e.min) || e.max !== "" && n(v) > n(e.max)) return e;
    if (e.type === "number" && e.step !== "any") { const s = +(e.step || 1), r = (+v - +(e.min || 0)) / s; if (Math.abs(r - Math.round(r)) > 1e-6) return e; }
  }
  if (e.pattern && !new RegExp("^(?:" + e.pattern + ")$").test(v)) return e;
  if (e.hasAttribute("minlength") && v.length < +e.getAttribute("minlength")) return e;
  return null;
}
function ricarica(f) { stato.ricarica = f ? "modulo" : "pagina"; }
function inviaModulo(f) {
  const no = f.hasAttribute("novalidate") ? null : campoNonValido(f);
  if (no) { stato.nonValido = no; lancia(no, new Event("invalid", { cancelable: true })); return; }
  if (lancia(f, new Event("submit", { bubbles: true, cancelable: true }))) ricarica(f);
}
function premi(el, tipo = "click") {
  let prima = null;
  const spunta = el.localName === "input" && /^(checkbox|radio)$/.test(el.type);
  if (spunta) { prima = [el, ...gruppo(el)].map(r => [r, r._spuntato]); el.checked = el.type === "radio" ? true : !el.checked; }
  const cambiato = spunta && prima[0][1] !== el._spuntato;
  const va = lancia(el, new Event(tipo, { bubbles: true, cancelable: true, button: 0, clientX: 0, clientY: 0 }));
  if (!va) { if (prima) for (const [r, v] of prima) r._spuntato = v; return; }
  if (spunta) { if (cambiato) { lancia(el, new Event("input", { bubbles: true })); lancia(el, new Event("change", { bubbles: true })); } return; }
  const b = el.closest("button, input"), f = b && b.form;
  if (b && !b.disabled && f && (b.type === "submit" || b.type === "image")) return inviaModulo(f);
  if (b && f && b.type === "reset") return f.reset();
  const et = !b && el.closest("label");
  if (et) { const c = et.htmlFor ? document.getElementById(et.htmlFor) : et.querySelector("input, select, textarea"); if (c && c !== el) premi(c); return; }
  const a = el.closest("a");
  if (a && a.hasAttribute("href") && a.target !== "_blank" && !/^(#|javascript:|mailto:|tel:)/i.test(a.getAttribute("href"))) stato.ricarica = "link";
}

/* ------------------------------------------------------------------ document e window */
class Document extends Node {
  constructor() { super(); nascondi(this, { readyState: "loading", activeElement: null, cookie: "" }); }
  get nodeType() { return 9; }
  get documentElement() { return this._figli.find(e => e.localName === "html"); }
  get head() { return this.documentElement._figli.find(e => e.localName === "head"); }
  get body() { return this.documentElement._figli.find(e => e.localName === "body") || null; }
  get title() { const t = this.querySelector("title"); return t ? pulito(t.textContent) : ""; }
  set title(v) { let t = this.querySelector("title"); if (!t) { t = new Element("title"); this.head.append(t); } t.textContent = v; }
  get forms() { return this.getElementsByTagName("form"); }
  get images() { return this.getElementsByTagName("img"); }
  get links() { return this.querySelectorAll("a[href]"); }
  get defaultView() { return globale; }
  get location() { return luogo; } set location(u) { stato.ricarica = "link"; }
  get scripts() { return this.getElementsByTagName("script"); }
  get hidden() { return false; } get visibilityState() { return "visible"; } get URL() { return luogo.href; } get referrer() { return ""; }
  createComment(t) { return new Comment(t); }
  open() { return this; } close() {} execCommand() { return false; } getSelection() { return ""; }
  getElementById(id) { id = String(id); return this._tutti().find(e => e.id === id) || null; }
  getElementsByName(n) { return new NodeList(this._tutti().filter(e => e.getAttribute("name") === String(n))); }
  createElement(t) {
    if (!/^[a-z][\w-]*$/i.test(String(t))) throw new Error("Failed to execute 'createElement' on 'Document': The tag name provided ('" + t + "') is not a valid name.");
    return new Element(String(t).toLowerCase());
  }
  createTextNode(t) { return new Text(t); }
  createDocumentFragment() { return new DocumentFragment(); }
  createEvent() { const e = new Event(""); e.initEvent = (t, b, c) => { e.type = t; e.bubbles = b; e.cancelable = c; }; return e; }
  write(...t) {
    if (stato.fase === "lettura") { stato.scritto = (stato.scritto || "") + t.join(""); return; }
    if (!stato.riscritta) { stato.riscritta = true; this.head._svuota(); this.body._svuota(); }
    leggiHTML(t.join(""), this.body);
  }
  writeln(...t) { this.write(...t, "\n"); }
  hasFocus() { return true; }
}
for (const t of EVENTI) Object.defineProperty(Document.prototype, "on" + t, { get() { return this._su[t] || null; }, set(f) { this._su[t] = f; }, configurable: true });
const document = new Document();
const html = new Element("html");
document._metti([html], 0); html._metti([new Element("head"), new Element("body")], 0);

const finestra = new EventTarget();
/* un elemento con un id è anche una variabile globale con quel nome, se lo script non ne dichiara una uguale */
const nomi = {};
function nomeGlobale(id) {
  if (!id || id in nomi || id in Object.prototype) return;
  Object.defineProperty(nomi, id, {
    get: () => document.getElementById(id) || undefined, configurable: true,
    set(v) { Object.defineProperty(ambiente, id, { value: v, writable: true, configurable: true, enumerable: true }); }
  });
}
const ambiente = Object.create(nomi);
const magazzino = () => {
  const m = new Map(), metodi = {
    getItem: k => m.has(String(k)) ? m.get(String(k)) : null, setItem: (k, v) => { m.set(String(k), String(v)); }, removeItem: k => { m.delete(String(k)); }, clear: () => m.clear(), key: i => [...m.keys()][i] || null
  };
  return new Proxy(metodi, { get: (t, p) => p === "length" ? m.size : p in t ? t[p] : m.get(p), set: (t, p, v) => { m.set(String(p), String(v)); return true; }, deleteProperty: (t, p) => { m.delete(p); return true; } });
};
const metti = (f, ms, a, ogni) => {
  if (typeof f !== "function") { const c = String(f); f = () => vm.runInContext(c, contesto, { filename: "setTimeout" }); }
  stato.timer.push({ id: ++stato.contaTimer, f, a, quando: stato.ora + Math.max(+ms || 0, ogni ? 4 : 0), ogni: ogni ? Math.max(+ms || 0, 4) : 0 });
  return stato.contaTimer;
};
const togli = id => { stato.timer = stato.timer.filter(t => t.id !== id); };
const muto = () => {};
const luogo = { href: "http://localhost/" + D.nome, pathname: "/" + D.nome, hash: "", search: "", host: "localhost", hostname: "localhost", protocol: "http:", origin: "http://localhost", reload: () => ricarica(null), assign: () => { stato.ricarica = "link"; }, replace: () => { stato.ricarica = "link"; }, toString() { return this.href; } };
const rispondi = () => { const v = D.risposte; return stato.domande < v.length ? v[stato.domande++] : undefined; };
const suGlobale = {
  document, console: { log: muto, error: muto, warn: muto, info: muto, debug: muto, table: muto, clear: muto, dir: muto, group: muto, groupEnd: muto, assert: muto, time: muto, timeEnd: muto, count: muto, trace: muto },
  alert: t => { stato.avvisi.push(t === undefined ? "" : String(t)); },
  confirm: () => { const r = rispondi(); return r === undefined ? true : !!r; },
  prompt: (t, d) => { const r = rispondi(); return r === undefined ? (d === undefined ? "" : String(d)) : r === null || r === false ? null : String(r); },
  setTimeout: (f, ms, ...a) => metti(f, ms, a, false), setInterval: (f, ms, ...a) => metti(f, ms, a, true), clearTimeout: togli, clearInterval: togli,
  requestAnimationFrame: f => metti(f, 16, [stato.ora + 16], false), cancelAnimationFrame: togli, queueMicrotask: f => metti(f, 0, [], false),
  addEventListener: (...a) => finestra.addEventListener(...a), removeEventListener: (...a) => finestra.removeEventListener(...a), dispatchEvent: e => lancia(finestra, e),
  localStorage: magazzino(), sessionStorage: magazzino(), navigator: { language: "it-IT", userAgent: "browser simulato", onLine: true }, history: { back: muto, forward: muto, pushState: muto, length: 1 },
  screen: { width: 1920, height: 1080 }, innerWidth: 1280, innerHeight: 720, scrollX: 0, scrollY: 0, scrollTo: muto, scrollBy: muto, focus: muto, print: muto, close: muto, open: muto,
  getComputedStyle: el => new Proxy({ getPropertyValue: p => perScript(el, p) }, { get: (t, p) => p in t || typeof p !== "string" ? t[p] : perScript(el, trattini(p)) }),
  matchMedia: () => ({ matches: false, addEventListener: muto, addListener: muto }), structuredClone, TextEncoder, URL, URLSearchParams, performance: { now: () => stato.ora },
  Event, CustomEvent, MouseEvent: Event, KeyboardEvent: Event, InputEvent: Event, SubmitEvent: Event, EventTarget, Node, Text, Element, HTMLElement: Element, HTMLInputElement: Element, HTMLButtonElement: Element, HTMLFormElement: Element, Document, NodeList, HTMLCollection,
  Option: function (t, v) { const o = new Element("option"); if (t !== undefined) o.textContent = t; if (v !== undefined) o.setAttribute("value", v); return o; },
  Image: function () { return new Element("img"); }, Audio: function () { return new Element("audio"); }, btoa, atob, crypto: { randomUUID: () => "00000000-0000-4000-8000-" + String(++stato.contaTimer).padStart(12, "0"), getRandomValues: a => a.map(() => Math.floor(Math.random() * 256)) },
  getSelection: () => "", devicePixelRatio: 1, pageXOffset: 0, pageYOffset: 0, scroll: muto, blur: muto, moveTo: muto, resizeTo: muto, stop: muto, name: "", closed: false, isSecureContext: true, speechSynthesis: { speak: muto, cancel: muto }
};
function perScript(el, p) {
  const v = calcolato(el, p), c = /color$/.test(p) ? rgb(v) : null;
  return c ? (c.split(",").length > 3 ? "rgba(" : "rgb(") + c.split(",").join(", ") + ")" : v;
}
for (const k in suGlobale) Object.defineProperty(ambiente, k, { value: suGlobale[k], writable: true, configurable: true, enumerable: false });
Object.defineProperty(ambiente, "location", { get: () => luogo, set: () => { stato.ricarica = "link"; }, configurable: true });
const contesto = vm.createContext(ambiente, { microtaskMode: "afterEvaluate" });
const globale = vm.runInContext("this", contesto);
for (const k of ["window", "self", "top", "parent", "frames"]) Object.defineProperty(ambiente, k, { value: globale, writable: k !== "window", configurable: true, enumerable: false });
if (D.casuali.length) { let i = 0; vm.runInContext("Math", contesto).random = () => D.casuali[i++ % D.casuali.length]; }
/* gli elementi mancanti danno null nel mondo dello script: un instanceof Array degli studenti funziona da solo */

/* ------------------------------------------------------------------ esecuzione protetta */
class Bloccato extends Error {}
function registra(e, sintassi) {
  if (errori.length >= 20) return;
  const pila = String(e && e.stack || ""), nomiFile = Object.values(D.script).map(x => x.nome).concat(D.nome);
  let posto = null;
  for (const r of pila.split("\n")) {
    const m = /(?:\(|at |^)([^()]*?):(\d+)(?::\d+)?\)?$/.exec(r.trim());
    if (m && nomiFile.includes(m[1])) { posto = [m[1], +m[2]]; break; }
  }
  errori.push({ sintassi: !!sintassi, fase: stato.fase, tipo: e && e.name || "", messaggio: e && e.message !== undefined ? String(e.message) : String(e), nome: posto && posto[0], riga: posto && posto[1], simile: simile(e) });
}
/* il nome giusto quando cambiano solo le maiuscole: getElementByID, innerHtml, addeventlistener */
const CONOSCIUTI = (() => {
  const v = new Set();
  for (const o of [Element.prototype, Node.prototype, EventTarget.prototype, Document.prototype, Event.prototype, String.prototype, Array.prototype, Math, NodeList.prototype]) for (const n of Object.getOwnPropertyNames(o)) if (n[0] !== "_") v.add(n);
  return [...v, ...Object.keys(suGlobale), "Math", "Number", "String", "parseInt", "parseFloat", "isNaN", "JSON"];
})();
const giusto = n => { const b = String(n).toLowerCase(), c = CONOSCIUTI.find(x => x.toLowerCase() === b); return c && c !== n ? c : null; };
function simile(e) {
  const m = /([\w$]+) is not (?:a function|defined|a constructor)/.exec(e && e.message || "");
  return m ? giusto(m[1]) : null;
}
function protetto(f) {
  try { return f(); } catch (e) { if (e && e.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") throw e; registra(e); }
}
function dentro(f) {                    // ogni ingresso nel codice dello studente ha un tempo massimo
  Object.defineProperty(ambiente, "__passo__", { value: f, writable: true, configurable: true, enumerable: false });
  try { return vm.runInContext("__passo__()", contesto, { timeout: TEMPO }); }
  catch (e) { if (e && e.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") throw new Bloccato(); throw e; }
}
function daAttributo(nome, codice) {
  let f;
  try { f = vm.runInContext("(function(event){" + codice + "\n})", contesto, { filename: nome }); }
  catch (e) { errori.push({ sintassi: true, fase: stato.fase, tipo: "SyntaxError", messaggio: e.message, nome: "l'attributo " + nome, riga: null, simile: null }); return null; }
  return f;
}
const rimandati = [];
function eseguiScript(e, adesso) {
  const tipo = (e.getAttribute("type") || "").toLowerCase();
  if (tipo && !/javascript|^module$/.test(tipo)) return;
  const conSrc = e.hasAttribute("src");
  if (!adesso && (tipo === "module" || conSrc && e.hasAttribute("defer"))) { rimandati.push(e); return; }
  const s = conSrc ? D.script[e.getAttribute("src")] : { nome: D.nome, codice: e.textContent, riga: e._riga };
  if (!s) return;                       // file che manca o di un altro sito: il browser va avanti
  const codice = tipo === "module" ? '"use strict";(()=>{' + s.codice + "\n})()" : s.codice;
  let pronto;
  try { pronto = new vm.Script(codice, { filename: s.nome, lineOffset: s.riga - 1 }); }
  catch (x) { registra(x, true); return; }
  try { pronto.runInContext(contesto, { timeout: TEMPO }); }
  catch (x) { if (x && x.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") throw new Bloccato(); registra(x); }
}
function passaTempo(ms) {
  const fine = stato.ora + ms;
  for (let giri = 0; giri < 5000; giri++) {
    const t = stato.timer.filter(x => x.quando <= fine).sort((a, b) => a.quando - b.quando || a.id - b.id)[0];
    if (!t) break;
    stato.ora = Math.max(stato.ora, t.quando);
    if (t.ogni) t.quando += t.ogni; else togli(t.id);
    dentro(() => protetto(() => t.f.apply(globale, t.a)));
  }
  stato.ora = fine;
}

/* ------------------------------------------------------------------ i passi del test */
const fatti = [];
class Manca extends Error {}
function trovaElemento(chi) {
  let e = document.getElementById(chi);
  if (!e && /[#.\[\s>:]/.test(chi) || !e && document._tutti().every(x => x.id !== chi) && /^[a-z][a-z0-9]*$/.test(chi) && document.querySelector(chi)) e = document.querySelector(chi);
  if (!e) {
    const s = document._tutti().find(x => x.id && x.id.toLowerCase() === chi.toLowerCase());
    throw new Manca("nella pagina non c'è l'elemento " + (/^[\w-]+$/.test(chi) ? 'con id="' + chi + '"' : chi) + (s ? ' (c\'è id="' + s.id + '": maiuscole e minuscole contano)' : ""));
  }
  return e;
}
const corto = (s, n = 160) => s.length > n ? s.slice(0, n) + "…" : s;
const nomeDi = e => { const t = pulito(e.localName === "input" ? (/^(submit|button|reset)$/.test(e.type) ? e._leggiValore() : "") : e.localName === "select" ? "" : e.textContent); return t && t.length < 40 ? "«" + t + "»" : e.id ? e.id : "<" + e.localName + ">"; };
const chiama = chi => /^[\w-]+$/.test(chi) ? (document.getElementById(chi) ? 'l\'elemento con id="' + chi + '"' : "l'elemento <" + chi + ">") : "l'elemento " + chi;
const testoDi = e => pulito(/^(input|textarea)$/.test(e.localName) ? e._leggiValore() : e.localName === "select" ? (e.selectedOptions[0] ? e.selectedOptions[0].textContent : "") : testoVisibile(e, " "));
function numeri(t) {
  const v = [];
  for (const m of t.matchAll(/(^|[^\d.,])([-\u2212]\s?)?(\d+(?:[.,]\d+)*)|(?<=[\d.,])-(\d+(?:[.,]\d+)*)/g)) {
    const s = m[3] || m[4], segno = m[2] ? -1 : 1, letture = new Set();
    if (/^\d+$/.test(s)) letture.add(+s);
    if (/^\d+[.,]\d+$/.test(s)) letture.add(+s.replace(",", "."));
    if (/^\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) letture.add(+s.replace(/\./g, "").replace(",", "."));
    if (/^\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) letture.add(+s.replace(/,/g, ""));
    for (const n of letture) v.push(segno * n);
  }
  return v;
}
/* un numero si confronta come numero (180 va bene anche in «180.00 euro», non in «1800»), il resto come testo */
function contiene(t, atteso) {
  const a = pulito(atteso);
  if (/^-?\d+(\.\d+)?$/.test(a)) return numeri(t).some(n => Math.abs(n - +a) < 1e-6);
  const basso = t.toLowerCase(), b = a.toLowerCase();
  for (let i = basso.indexOf(b); i >= 0; i = basso.indexOf(b, i + 1))
    if (!(/^\d/.test(b) && /\d/.test(basso[i - 1] || "")) && !(/\d$/.test(b) && /^([.,]?\d)/.test(basso.slice(i + b.length)))) return true;
  return false;
}
function consigli(e) {
  const v = [];
  if (stato.riscritta) v.push("document.write, usato quando la pagina è già aperta, la cancella tutta.");
  if (stato.ricarica === "modulo") v.push('Il modulo è stato inviato e la pagina si è ricaricata, quindi il risultato è sparito: usa type="button" sul pulsante, oppure event.preventDefault() nella funzione.');
  if (stato.ricarica === "link") v.push("Il clic ha portato a un'altra pagina, quindi il risultato è sparito: usa event.preventDefault() nella funzione, o un pulsante al posto del link.");
  if (stato.ricarica === "pagina") v.push("Lo script ricarica la pagina (reload), quindi il risultato è sparito.");
  if (stato.nonValido) v.push("Il browser non ha inviato il modulo: il valore del campo " + (stato.nonValido.id || stato.nonValido.name) + " non rispetta le sue regole (required, min, max, type…).");
  if (stato.sordo) v.push(stato.sordo);
  if (e) for (const k of Object.keys(e)) { const g = giusto(k); if (g) v.push("Lo script usa ." + k + ": si scrive ." + g + "."); }
  if (e && /^(input|textarea|select)$/.test(e.localName) && e._figli.some(n => n instanceof Text && n.data.trim()) && e.localName === "input") v.push("Il testo di un campo si cambia con .value, non con .textContent o .innerHTML.");
  if (e && e._libero !== undefined) v.push("Un elemento <" + e.localName + "> non ha .value: il suo testo si cambia con .textContent.");
  if (!errori.length) for (const c of scritti) if (c._lettoPrima && !c._lettoDopo) { v.push("Lo script legge il valore del campo " + (c.id || c.name) + " una volta sola, quando la pagina si apre e il campo non è ancora compilato: va letto dentro la funzione."); break; }
  return [...new Set(v)];
}
const scritti = [];
function verifica(ok, testo, e, nudo) { if (!ok) esiti.push({ passi: nudo ? [] : fatti.slice(-6), nudo: !!nudo, testo, consigli: consigli(e) }); }
/* dopo un invio non fermato, o un link, la pagina non è più quella: quello che lo script ha scritto non si vede */
function sparita(e, chi) { if (stato.ricarica) verifica(false, chiama(chi) + " non mostra il risultato, perché la pagina non è più quella di prima", e); return !!stato.ricarica; }
const paragona = (p, a, b) => { const x = rgb(a), y = rgb(b); return x && y ? x === y : pulito(a).toLowerCase() === pulito(b).toLowerCase(); };
const PASSI = {
  scrivi(chi, v) {
    const e = trovaElemento(chi);
    if (!/^(input|textarea|select)$/.test(e.localName)) throw new Manca(chiama(chi) + " è un <" + e.localName + ">, non un campo da compilare");
    fatti.push(v === "" ? "svuoto " + (e.id || chi) : "scrivo «" + v + "» in " + (e.id || chi));
    if (!scritti.includes(e)) scritti.push(e);
    nascondi(e, { _lettoDopo: false });
    if (e.localName === "select") {
      const o = [...e.options].find(x => x.value === v) || [...e.options].find(x => pulito(x.textContent).toLowerCase() === v.toLowerCase());
      if (!o) throw new Manca("nel menù " + (e.id || chi) + " non c'è l'opzione «" + v + "»");
      fatti[fatti.length - 1] = "scelgo «" + pulito(o.textContent) + "» in " + (e.id || chi);
      e._scelta = o;
    } else e._valore = e._sana(v);
    const tasto = v.slice(-1);
    dentro(() => {
      lancia(e, new Event("focus")); 
      lancia(e, new Event("keydown", { bubbles: true, cancelable: true, key: tasto })); lancia(e, new Event("input", { bubbles: true, data: tasto }));
      lancia(e, new Event("keyup", { bubbles: true, cancelable: true, key: tasto })); lancia(e, new Event("change", { bubbles: true })); lancia(e, new Event("blur"));
    });
  },
  spunta(chi, si) {
    const e = trovaElemento(chi);
    if (e.localName !== "input" || !/^(checkbox|radio)$/.test(e.type)) throw new Manca(chiama(chi) + " non è una casella da spuntare");
    fatti.push((si ? "spunto " : "tolgo la spunta a ") + (e.id || chi));
    if (e.checked !== si) dentro(() => premi(e));
  },
  clic(chi, tipo) {
    const e = trovaElemento(chi);
    fatti.push((tipo === "dblclick" ? "faccio doppio clic su " : tipo === "click" ? "premo " : "arriva l'evento " + tipo + " su ") + nomeDi(e));
    if (e.disabled) { stato.sordo = "L'elemento " + nomeDi(e) + " è disabilitato."; return; }
    stato.sentito = false; stato.sordo = "";
    dentro(() => tipo === "click" || tipo === "dblclick" ? (premi(e), tipo === "dblclick" && (premi(e), lancia(e, new Event(tipo, { bubbles: true, cancelable: true })))) :
      lancia(e, new Event(tipo, { bubbles: !/^(mouseenter|mouseleave|focus|blur)$/.test(tipo), cancelable: true })));
    if (!stato.sentito) {
      const s = stato.sordi.find(x => x[0] === e), male = Object.keys(e._ascolta).find(t => /^on/i.test(t) || t.toLowerCase() === tipo && t !== tipo);
      stato.sordo = "L'evento " + tipo + " su " + nomeDi(e) + " non è collegato a nessuna funzione." + (s ? " Nel collegamento la funzione va scritta senza parentesi: con le parentesi viene eseguita subito, quando la pagina si apre." : male ? " Lo script usa «" + male + "»: il nome dell'evento è «" + tipo + "»." : "");
    }
  },
  tasto(chi, t) {
    const e = trovaElemento(chi);
    fatti.push("premo il tasto " + t + " in " + (e.id || chi));
    dentro(() => {
      const o = () => ({ bubbles: true, cancelable: true, key: t, code: t, keyCode: { Enter: 13, Escape: 27, " ": 32 }[t] || t.toUpperCase().charCodeAt(0) });
      if (lancia(e, new Event("keydown", o())) && t === "Enter" && e.localName === "input" && e.form && e.form.querySelector("button:not([type=button]):not([type=reset]), input[type=submit]")) inviaModulo(e.form);
      lancia(e, new Event("keyup", o()));
    });
  },
  aspetta(ms) { fatti.push("aspetto " + (ms >= 1000 ? ms / 1000 + (ms === 1000 ? " secondo" : " secondi") : ms + " millisecondi")); passaTempo(ms); },
  mostra(chi, voci) {
    const e = trovaElemento(chi), t = testoDi(e), no = voci.filter(v => !contiene(t, v));
    if (sparita(e, chi)) return;
    if (nascosto(e) && !no.length) return verifica(false, chiama(chi) + " ha il testo giusto, ma è nascosto", e);
    verifica(!no.length, chiama(chi) + (t ? " mostra «" + corto(t) + "»" : " è vuoto") + ", invece deve mostrare " + no.map(v => "«" + v + "»").join(" e "), e);
  },
  non_mostra(chi, voci) {
    const e = trovaElemento(chi), t = testoDi(e), si = nascosto(e) ? [] : voci.filter(v => contiene(t, v));
    verifica(!si.length, chiama(chi) + " mostra «" + corto(t) + "», invece non deve mostrare " + si.map(v => "«" + v + "»").join(" né "), e);
  },
  vuoto(chi) { const e = trovaElemento(chi), t = testoDi(e); verifica(!t, chiama(chi) + " contiene «" + corto(t) + "», invece deve essere vuoto", e); },
  visibile(chi) { const e = trovaElemento(chi); if (sparita(e, chi)) return; verifica(!nascosto(e), chiama(chi) + " è nascosto, invece si deve vedere", e); },
  nascosto(chi) { let e; try { e = trovaElemento(chi); } catch (x) { return; } verifica(nascosto(e), chiama(chi) + " si vede, invece deve essere nascosto", e); },
  quanti(sel, n) { const c = document.querySelectorAll(sel).length; verifica(c === n, "nella pagina " + (c === 1 ? "c'è 1 elemento «" : "ci sono " + c + " elementi «") + sel + "», invece " + (n === 1 ? "deve essercene 1" : "devono essercene " + n), null); },
  ha_classe(chi, c, si) { const e = trovaElemento(chi); if (sparita(e, chi)) return; verifica(e.classList.contains(c) === si, chiama(chi) + (si ? " non ha la classe " + c : " ha la classe " + c + ", invece non deve averla"), e); },
  ha_stile(chi, p, v) {
    const e = trovaElemento(chi), a = calcolato(e, p);
    if (sparita(e, chi)) return;
    verifica(v.some(x => paragona(p, a, x)), chiama(chi) + " ha " + p + " " + (a ? "«" + a + "»" : "non impostato") + ", invece deve essere «" + v[0] + "»", e);
  },
  ha_attributo(chi, n, v) {
    const e = trovaElemento(chi), a = n === "value" ? e._leggiValore() : e.getAttribute(n), via = x => pulito(x).replace(/^\.\//, "");
    if (sparita(e, chi)) return;
    verifica(v === null ? a !== null : a !== null && via(a) === via(v), chiama(chi) + (a === null ? " non ha l'attributo " + n : " ha " + n + '="' + a + '"') + (v === null ? "" : ', invece deve avere ' + n + '="' + v + '"'), e);
  },
  avviso(voci) {
    const t = stato.avvisi.map(pulito), no = voci.filter(v => !t.some(x => contiene(x, v)));
    verifica(t.length && !no.length, t.length ? "la finestra di avviso (alert) dice «" + corto(t[t.length - 1]) + "», invece deve dire " + no.map(v => "«" + v + "»").join(" e ") : "non si apre nessuna finestra di avviso (alert)", null);
    stato.avvisi = [];
  },
  nessun_avviso() { verifica(!stato.avvisi.length, "si apre una finestra di avviso (alert) con «" + corto(pulito(stato.avvisi[0])) + "», invece non deve aprirsi", null); stato.avvisi = []; },
  restituisce(espr, v) {
    let r, prima = errori.length;
    dentro(() => protetto(() => { r = vm.runInContext("(" + espr + ")", contesto, { filename: "controllo" }); }));
    if (errori.length > prima) return verifica(false, espr + " non si può calcolare", null, true);
    const scrivi = x => { try { const j = JSON.stringify(x); return j === undefined ? String(x) : typeof x === "number" ? String(x) : j; } catch (e) { return String(x); } };
    const uguali = typeof v === "number" && typeof r === "number" ? Math.abs(v - r) < 1e-6 : scrivi(r) === scrivi(v);
    verifica(uguali, espr + (r === undefined ? " non restituisce niente (manca return?)" : " restituisce " + corto(scrivi(r))) + ", invece deve restituire " + scrivi(v), null, true);
  },
  js_si_avvia() {}
};

/* ------------------------------------------------------------------ via */
let blocco = null, manca = null;
try {
  leggiHTML(D.html, document, true);
  stato.fase = "apertura";
  document.readyState = "interactive";
  for (const e of rimandati) eseguiScript(e, true);
  dentro(() => lancia(document, new Event("DOMContentLoaded", { bubbles: true })));
  document.readyState = "complete";
  dentro(() => { const ev = new Event("load"); lancia(finestra, ev); });
  passaTempo(20);
  stato.ricarica = "";
  stato.fase = "passi";
  for (const [nome, ...arg] of D.passi) { PASSI[nome](...arg); if (!/^(aspetta|js_si_avvia)$/.test(nome) && stato.timer.length) passaTempo(20); }
} catch (e) {
  if (e instanceof Bloccato) blocco = { fase: stato.fase, passi: fatti.slice(-6) };
  else if (e instanceof Manca) manca = { testo: e.message, passi: fatti.slice(-6), consigli: consigli(null) };
  else throw e;
}
const foto = !D.fotografia ? undefined : document._tutti().filter(e => e.id).map(e => [e.id, { testo: testoDi(e), nascosto: nascosto(e), classe: e.className, colore: rgb(calcolato(e, "color")), sfondo: rgb(calcolato(e, "background-color")), spuntato: e.checked === true }]);
fs.writeFileSync("__esito__.json", JSON.stringify({ errori, esiti, blocco, manca, foto }));
process.exit(0);
