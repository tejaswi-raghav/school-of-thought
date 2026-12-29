// Draws panels: background plate, seated figures, table in front of them, balloons above. Text stays real text.
import { NAMES, FIG, SEATS, PLATES, HAS_TOP, SYMBOL_ALT, FACING, pose } from './art.js';

export const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
const NS = 'http://www.w3.org/2000/svg';
const svg = (n, a) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
const rand = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647 - .5;
const img = (src, alt = '') => { const i = new Image(); i.decoding = 'sync'; i.alt = alt; i.src = `art/${src}.webp`; i.draggable = false; return i; };

export function figure(f, tag = 'div') {
  const n = el(tag, 'fig'), key = `${f.id}-${f.pose}`; n.dataset.id = f.id; n._f = f;
  const i = img(key); n.append(i); setPose(n, f.pose); return n;
}
export function setPose(n, p) {
  const f = n._f; f.pose = p; const key = `${f.id}-${p}`, i = n.firstElementChild;
  if (!i.src.endsWith(key + '.webp')) i.src = `art/${key}.webp`;
  const face = FACING(key); n.classList.toggle('flip', !!f.look && face !== 0 && face !== f.look);
  n.classList.toggle('shade', !!f.shade); n.style.setProperty('--fw', FIG[key][0]); n.style.setProperty('--fh', FIG[key][1]);
}

function balloonsFor(s, x, act) {
  const g = el('div', 'says' + (s.side === 1 ? ' right' : '')); const t = x.turns[s.turn];
  s.balloons.forEach((text, k) => {
    const b = el(s.voice ? 'p' : 'div', (s.voice ? 'voice' : 'balloon') + ' c-' + s.speaker);
    if (k === 0) b.append(el('span', 'by', NAMES[s.speaker] + (t.to !== 'you' && s.first && !s.voice ? ', to ' + NAMES[t.to] : '')));
    b.append(el('span', 'line', text));
    if (k === s.balloons.length - 1 && s.last && act) {
      const row = el('span', 'acts');
      if (act.back) { const a = el('button', 'quiet', 'Answer back'); a.type = 'button'; a.setAttribute('aria-label', `Answer back to ${NAMES[s.speaker]}`); a.onclick = () => act.back(t); row.append(a); }
      const q = el('button', 'quiet', t.source ? 'Source' : 'Basis'); q.type = 'button'; q.setAttribute('aria-label', `What ${NAMES[s.speaker]}'s words rest on`); q.setAttribute('aria-haspopup', 'dialog'); q.onclick = () => act.source(t); row.append(q);
      b.append(row);
    }
    g.append(b);
  });
  return g;
}

// On a phone two people cannot share a panel and both keep their balloons, so the exchange becomes two panels.
export const forWidth = (specs, narrow) => !narrow ? specs : specs.flatMap(p => p.type === 'table' && p.plate === 'pov' ? [{ ...p, plate: 'povm' }] : p.type !== 'duo' && p.type !== 'clash' ? [p] : p.says.map((s, i) => ({ ...p, type: p.type === 'clash' ? 'close' : 'shoulder', plate: p.type === 'clash' ? null : i ? 'opp' : 'ots', field: p.type === 'clash' ? (i ? 'terracotta' : 'mustard') : null, says: [{ ...s, side: 0 }], figs: [{ ...p.figs[i], x: p.type === 'clash' ? .5 : i ? .64 : .4 }] })));

export function panel(p, x, act) {
  const n = el('figure', `panel t-${p.type} s-${p.span}` + (p.field ? ` f-${p.field}` : '') + (p.aside ? ' aside' : '')); n._p = p;
  if (p.type === 'reactions') {
    n.setAttribute('role', 'img'); n.setAttribute('aria-label', 'Nobody speaks. ' + p.figs.map(f => NAMES[f.id]).join(', ') + ' react.');
    for (const f of p.figs) { const c = el('div', `cell f-${f.field}`), a = el('div', 'art'); a.append(img(f.field === 'indigo' ? 'night' : 'rays'), figure(f)); a.firstChild.className = 'over'; c.append(a, el('div', 'cap', NAMES[f.id])); n.append(c); }
    return n;
  }
  const art = el('div', 'art'); if (p.pair) { art.style.setProperty('--a', `var(--k-${p.pair[0]})`); art.style.setProperty('--b', `var(--k-${p.pair[1]})`); }
  if (p.plate) { const b = img(p.plate, p.symbol ? SYMBOL_ALT[p.symbol] : ''); b.className = 'plate'; art.append(b); }
  if (p.overlay) { const o = img(p.overlay); o.className = 'over'; art.append(o); }
  const cast = [...p.figs]; if (SEATS[p.plate]) cast.sort((a, b) => SEATS[p.plate][b.id][3] - SEATS[p.plate][a.id][3]);
  for (const f of cast.filter(f => !f.near)) art.append(figure({ ...f, look: f.look || (SEATS[p.plate] ? (SEATS[p.plate][f.id][0] < .5 ? 1 : -1) : 0) }));
  if (HAS_TOP.has(p.plate)) { const t = img(p.plate + 'T'); t.className = 'plate'; art.append(t); }
  for (const f of cast.filter(f => f.near)) art.append(figure(f));
  n.append(art);
  if (p.says.length) { const w = el('div', 'talk' + (SEATS[p.plate] ? ' low' : '') + (p.type === 'duo' || p.type === 'clash' ? ' two' : '')); p.says.forEach(s => w.append(balloonsFor(s, x, act))); n.append(w); }
  if (p.cap) n.append(el('figcaption', 'cap', p.cap));
  if (p.question) { const c = el('div', 'ending'); c.append(el('span', 'by', 'They turn to you'), el('p', 'ask', p.question)); if (act?.reply) { const b = el('button', 'cut', 'Answer them'); b.type = 'button'; b.onclick = () => act.reply(p.question); c.append(b); } n.append(c); }
  const room = el('div', 'room'), low = n.querySelector('.talk.low'); low ? n.insertBefore(room, low) : n.append(room);
  return n;
}

/* ---------- layout: everything is placed from the plate's own geometry ---------- */
const HEAD = { duo: [.150, 72, 158], clash: [.2, 90, 215], shoulder: [.185, 92, 165], close: [.40, 150, 250], window: [.27, 118, 190] };
export function layout(n) {
  const p = n._p; if (!p) return;
  const w = n.clientWidth; if (!w) return;
  if (p.type === 'reactions') { n.querySelectorAll('.cell').forEach(c => { const cw = c.clientWidth, h = c.clientHeight, f = c.querySelector('.fig'), hw = Math.min(cw * .62, h * .62); put(f, cw / 2, -hw * .62, hw); edge(c, 0); }); return; }
  const [pw, ph, rest] = PLATES[p.plate] || [1200, 1200, 0], talk = n.querySelector('.talk'), th = talk ? talk.offsetHeight : 0, room = n.querySelector('.room');
  const seats = SEATS[p.plate]; let u = w / pw, need;
  if (seats) { const free = p.plate === 'povm' ? .40 : .37; u = w / pw; need = Math.max(ph * u, talk ? ph * u * (1 - free) + th + 18 : 0); room.style.height = (talk ? need - th : need) + 'px'; n._sink = talk ? need - ph * u : 0; }
  else {
    const [k, lo, hi] = HEAD[p.type] || [0, 0, 0], hw = Math.max(lo, Math.min(hi, w * k)); n._hw = hw;
    if (rest) { // the table edge moves with the plate, so solve for a height that leaves the whole figure above it
      const fig = Math.max(...p.figs.filter(f => !f.near).map(f => FIG[`${f.id}-${f.pose}`][1])) * hw + 14; u = Math.max(w / pw, (th + fig) / (1 - rest) / ph); need = fig + rest * ph * u;
    } else need = p.type === 'close' ? hw * 1.72 : p.type === 'window' ? hw * 2.02 : p.type === 'clash' ? hw * 1.62 : p.type === 'splash' ? Math.min(w * .7, 640) : p.type === 'seat' ? Math.max(300, Math.min(w * .5, 560)) : Math.min(w * .5, 460);
    if (p.aside && w >= 620) need = Math.max(26, hw * 1.95 - th);
    room.style.height = need + 'px';
  }
  if (p.type === 'splash') n.querySelector('.plate').style.height = need + 'px';
  const h = n.clientHeight, sink = n._sink || 0; if (!seats) u = Math.max(w / pw, h / ph); else n.querySelectorAll('.plate').forEach(i => { i.style.height = ph * u + 'px'; i.style.top = '0'; i.style.bottom = 'auto'; });
  const dx = (w - pw * u) / 2;
  n.querySelectorAll('.fig').forEach(f => {
    const d = f._f;
    if (seats) { const [sx, sy, m] = seats[d.id]; put(f, dx + sx * pw * u, (1 - sy - .17 * m * pw / ph) * ph * u + sink, (p.plate === 'povm' ? .56 : .46) * m * pw * u); return; }
    const hw = n._hw * (d.near ? 1.5 : 1);
    const b = d.near ? -hw * .5 : p.type === 'close' ? -hw * .28 : p.type === 'clash' ? -hw * .42 : p.type === 'window' ? -hw * .12 : rest * ph * u;
    put(f, (p.aside && w >= 620 ? .82 : p.plate === 'ots' && !d.near && dx < -40 ? .34 : d.x) * w, b, hw);
  });
  const nearest = s => { const f = [...n.querySelectorAll('.fig')].find(f => s.querySelector('.c-' + f._f.id)), bs = [...s.children]; if (!f || bs.length < 2 || bs[1].offsetTop > bs[0].offsetTop + bs[0].offsetHeight - 4) return bs[0]; const x = parseFloat(f.style.left); return bs.reduce((a, b) => Math.abs(at(b, n)[0] + b.offsetWidth / 2 - x) < Math.abs(at(a, n)[0] + a.offsetWidth / 2 - x) ? b : a); };
  n.querySelectorAll('.balloon').forEach(b => {
    const s = b.closest('.says'), last = b === s.lastElementChild, id = [...b.classList].find(c => c.startsWith('c-')).slice(2);
    const f = [...n.querySelectorAll('.fig')].find(f => f._f.id === id);
    drawBalloon(b, (seats ? b === nearest(s) : last) && f ? head(f) : null, last ? null : b.nextElementSibling, last && p.aside && w >= 620 && f, seats && b === nearest(s) && f);
  });
  edge(n, 1);
}
function put(f, x, bottom, hw) { f.style.setProperty('--hw', hw + 'px'); f.style.left = x + 'px'; f.style.bottom = bottom + 'px'; f._hw = hw; }
function head(f) { const h = +f.style.getPropertyValue('--fh') * f._hw, box = f.offsetParent; return [parseFloat(f.style.left), box.clientHeight - parseFloat(f.style.bottom) - h + f._hw * .10]; }
const at = (e, root) => { let x = 0, y = 0; while (e && e !== root) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; } return [x, y]; };

function drawBalloon(b, target, next, side, up) {
  b.querySelector(':scope>svg')?.remove();
  const w = b.offsetWidth, h = b.offsetHeight, r = rand(w * 31 + h * 7 + 1), n = b.closest('.panel'), [bx, by] = at(b, n);
  const cx = w / 2, cy = h / 2, N = 44, e = w < 420 ? .34 : .4, pts = [];
  let X = null, Y; if (target) { X = target[0] - bx; Y = target[1] - by; const reach = 120; if (Y - h > reach) Y = h + reach; X = Math.max(-40, Math.min(w + 40, X)); if (Y < h + 12) Y = h + 12; }
  if (side) { X = Math.min(w + 120, side._hw * -.52 + parseFloat(side.style.left) - bx); Y = Math.max(8, Math.min(h + 60, target[1] - by + side._hw * .75)); }
  if (up) { X = Math.max(20, Math.min(w - 20, target[0] - bx)); Y = Math.max(-74, Math.min(-22, target[1] - by + up._hw * 1.6)); }
  const ta = up ? Math.atan2(-h, (Math.max(w * .15, Math.min(w * .85, X)) - cx) / w * h * 1.6) : side ? .12 : target ? Math.atan2(h, (Math.max(w * .2, Math.min(w * .8, X)) - cx) / w * h * 1.6) : 0, gap = target ? .10 : 0;
  for (let i = 0; i < N; i++) { const a = ta + gap + (Math.PI * 2 - gap * 2) * i / (target ? N - 1 : N), c = Math.cos(a), q = Math.sin(a); pts.push([cx + Math.sign(c) * Math.abs(c) ** e * (w / 2 + 2) + r() * 3, cy + Math.sign(q) * Math.abs(q) ** e * (h / 2 + 2) + r() * 3]); }
  let d = `M${pts[0]}`; for (let i = 1; i < N - 1; i++) d += `Q${pts[i]} ${[(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2]}`;
  if (target) { const a = pts[N - 1], z = pts[0], mx = (a[0] + X) / 2 + (X > cx ? -9 : 9), my = (a[1] + Y) / 2; d += `L${a}Q${[mx, my]} ${X},${Y}Q${[(z[0] + X) / 2 + (X > cx ? -4 : 4), (z[1] + Y) / 2]} ${z}Z`; } else d += `L${pts[N - 1]}Z`;
  const v = svg('svg', { 'aria-hidden': 'true' });
  if (next && at(next, n)[1] < by + h - 4) next = null;
  if (next) { const [nx] = at(next, n), jx = Math.max(40, Math.min(w - 40, nx + next.offsetWidth / 2 - bx)); v.append(svg('path', { d: `M${jx - 13},${h - 8}L${jx - 10},${h + 22}L${jx + 10},${h + 22}L${jx + 13},${h - 8}Z`, class: 'link' })); }
  v.append(svg('path', { d })); b.prepend(v);
}
// Hand-ruled, slightly crooked panel borders. The artwork is clipped to the same line; balloons may break it.
function edge(n, slant) {
  n.querySelector(':scope>.edge')?.remove(); const w = n.clientWidth, h = n.clientHeight, r = rand(w * 13 + h * 3 + n.className.length * 71), j = slant ? 13 : 6;
  const c = [[0, 0], [w, 0], [w, h], [0, h]].map(([x, y]) => [x + (x ? -1 : 1) * (r() + .5) * j, y + (y ? -1 : 1) * (r() + .5) * j]);
  const art = n.querySelector(':scope>.art'); if (art) art.style.clipPath = `polygon(${c.map(q => q.map(v => v.toFixed(1) + 'px').join(' ')).join(',')})`;
  const v = svg('svg', { class: 'edge', 'aria-hidden': 'true' });
  for (const sw of [4.6, 1.6]) { let d = ''; c.forEach((a, i) => { const b = c[(i + 1) % 4]; d += `M${a}`; for (let k = 1; k <= 5; k++) d += `L${a[0] + (b[0] - a[0]) * k / 5 + r() * 2.4},${a[1] + (b[1] - a[1]) * k / 5 + r() * 2.4}`; }); v.append(svg('path', { d, 'stroke-width': sw })); }
  n.append(v);
}
export const relayout = root => root.querySelectorAll('.panel').forEach(layout);

/* ---------- the reader's own seat ---------- */
export function seatTable(root, plate, onPick) {
  root.replaceChildren(); const seats = SEATS[plate], [pw, ph] = PLATES[plate]; root.style.aspectRatio = `${pw}/${ph}`;
  const b = img(plate); b.className = 'plate'; b.fetchPriority = 'high'; root.append(b); const figs = {};
  Object.keys(seats).sort((a, c) => seats[c][3] - seats[a][3]).forEach(id => {
    const [x, y, m] = seats[id], f = figure({ id, pose: ['kri', 'mar'].includes(id) ? 'front' : 'three', look: x < .5 ? 1 : -1 }, 'button');
    f.type = 'button'; f.setAttribute('aria-pressed', 'false'); f.setAttribute('aria-label', NAMES[id]);
    f.style.setProperty('--hw', (plate === 'povm' ? .56 : .46) * m * 100 + 'cqw'); f.style.left = x * 100 + '%'; f.style.bottom = (1 - y - .17 * m * pw / ph) * 100 + '%';
    f.onclick = () => onPick(id); figs[id] = f; root.append(f);
  });
  const t = img(plate + 'T'); t.className = 'plate top'; root.append(t);
  for (const id in figs) { const [x, y, m] = seats[id], tag = el('span', 'plateTag', NAMES[id]); tag.style.left = Math.max(11.5, Math.min(88, x * 100)) + '%'; tag.style.top = (y + .09 * m * pw / ph) * 100 + '%'; tag.setAttribute('aria-hidden', 'true'); figs[id]._tag = tag; root.append(tag); }
  return figs;
}
export { pose };
