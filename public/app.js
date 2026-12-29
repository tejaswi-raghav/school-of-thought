import { NAMES, IDS } from './art.js';
import { direct } from './director.js';
import { el, panel, forWidth, layout, relayout, seatTable, setPose, pose } from './scene.js';

const $ = id => document.getElementById(id), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const go = (n, block = 'start') => n.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block });
let picked = new Set(), log = [], challenged = null, busy = null, figs = {}, view = '', last = null, symbol = null, content = null;
const getContent = () => content ||= fetch('content.json').then(r => r.json()).catch(() => { content = null; return { chapters: [], principles: {} }; });

/* ---------- drawing ---------- */
const reveal = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('pop'); reveal.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
const resize = new ResizeObserver(es => es.forEach(e => layout(e.target)));
function mount(root, specs, x, act) {
  return forWidth(specs, innerWidth <= 760).map(p => { const n = panel(p, x, act); n.querySelectorAll('.balloon,.voice').forEach((b, i) => b.style.setProperty('--i', i)); root.append(n); layout(n); resize.observe(n); if (!calm) reveal.observe(n); return n; });
}
document.fonts.ready.then(() => document.querySelectorAll('.page').forEach(relayout));

/* ---------- the prologue uses the same engine as the live conversation ---------- */
const PRO = { turns: [
  { speaker: 'soc', to: 'nie', stance: 'questions', heat: 0, balloons: ['Their machine has an answer for everything.', 'Has anyone asked it whether it knows when it doesn\'t know?'] },
  { speaker: 'nie', to: 'soc', stance: 'objects', heat: 2, balloons: ['Leave the machine alone. Look at who built it, and why.', 'They wanted a servant that thinks, so that nobody would have to become anything.'] },
  { speaker: 'viv', to: 'nie', stance: 'objects', heat: 1, balloons: ['Or they were tired, and wanted to get home to their children. You always leave out the children.'] },
  { speaker: 'kri', to: 'you', stance: 'reflects', heat: 0, balloons: ['Everyone here is so certain. Has anyone noticed that we\'re being watched?'] }] };
const all = p => IDS.map(id => ({ id, pose: p[id] || 'front' }));
const SPECS = [
  { type: 'table', span: 12, plate: 'wide', says: [], cap: 'A room outside time. They have been arguing for a while.', figs: all({ soc: 'three', nie: 'e1', viv: 'three', lao: 'e3' }) },
  { type: 'duo', span: 12, plate: 'opp', says: [{ turn: 0, speaker: 'soc', balloons: PRO.turns[0].balloons, first: true, last: true, side: 0 }, { turn: 1, speaker: 'nie', balloons: PRO.turns[1].balloons, first: true, last: true, side: 1 }], figs: [{ id: 'soc', pose: 'three', x: .2, look: 1 }, { id: 'nie', pose: 'side', x: .8, look: -1 }] },
  { type: 'close', span: 7, plate: null, field: 'mustard', overlay: 'rays', says: [{ turn: 2, speaker: 'viv', balloons: PRO.turns[2].balloons, first: true, last: true }], figs: [{ id: 'viv', pose: 'e2', x: .5, look: -1 }] },
  { type: 'window', span: 5, plate: null, field: 'indigo', overlay: 'night', says: [{ turn: 3, speaker: 'kri', balloons: PRO.turns[3].balloons, first: true, last: true }], figs: [{ id: 'kri', pose: 'front', x: .5 }] },
  { type: 'seat', span: 12, plate: 'chair', says: [], figs: [] },
];
const pro = mount($('prologue'), SPECS, PRO, null), chair = pro.at(-1);
{ const c = el('div', 'ending'); c.append(el('p', 'ask', 'The seventh chair is empty.')); const b = el('button', 'cut', 'Sit down'); b.type = 'button'; b.dataset.sit = ''; c.append(b); chair.insertBefore(c, chair.querySelector('.room')); layout(chair); }

/* ---------- sitting down ---------- */
function drawSeat() {
  const v = innerWidth <= 760 || innerWidth / innerHeight < 1.12 ? 'povm' : 'pov'; $('seat').classList.toggle('tall', v === 'povm'); if (v === view) return; view = v;
  figs = seatTable($('view'), v, toggle); showPicked();
}
function sit(push = true) {
  if (!document.body.classList.contains('seated')) {
    const enter = () => { document.body.classList.add('seated'); $('opening').hidden = true; $('table').hidden = $('dock').hidden = false; drawSeat(); relayout($('pages')); scrollTo(0, 0); $('seath').focus({ preventScroll: true }); };
    if (calm || !push) enter(); else { const w = el('div', 'wipe'); document.body.append(w); setTimeout(enter, 340); w.onanimationend = () => w.remove(); }
  }
  if (push && location.hash !== '#table') history.pushState(null, '', '#table');
  slips();
}
function stand() { document.body.classList.remove('seated'); $('opening').hidden = false; $('table').hidden = $('dock').hidden = true; relayout($('prologue')); scrollTo(0, 0); }
document.addEventListener('click', e => { if (e.target.closest('[data-sit]')) sit(); });
$('home').onclick = () => { history.pushState(null, '', location.pathname); stand(); };
addEventListener('popstate', () => location.hash === '#table' ? sit(false) : stand());
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (document.body.classList.contains('seated')) drawSeat(); }, 150); });
async function slips() {
  const { chapters } = await getContent(); if ($('slips').childElementCount) return;
  for (const c of chapters) { const b = el('button', '', c.title); b.type = 'button'; b.append(el('small', '', 'Listen in')); b.onclick = () => play(c); $('slips').append(b); }
}
// Somebody shifts in their seat now and then.
if (!calm) setInterval(() => {
  if (document.hidden || busy || !document.body.classList.contains('seated') || scrollY > innerHeight) return;
  const free = IDS.filter(id => figs[id] && !picked.has(id)), id = free[Math.random() * free.length | 0]; if (!id) return;
  const f = figs[id], was = f._f.pose; setPose(f, was === 'front' ? 'three' : 'front');
}, 4200);

/* ---------- who you are talking to ---------- */
for (const id of IDS) { const b = el('button'); b.type = 'button'; b.dataset.id = id; b.setAttribute('aria-label', NAMES[id]); b.title = NAMES[id]; const i = new Image(); i.src = `art/${id}-front.webp`; i.alt = ''; i.loading = 'lazy'; b.append(i); b.onclick = () => toggle(id); $('faces').append(b); }
function toggle(id) { if (busy) return; challenged = null; picked.has(id) ? picked.delete(id) : picked.add(id); if (picked.size === 6) picked.clear(); showPicked(); }
const listNames = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a.at(-1);
function showPicked() {
  const some = picked.size > 0, names = [...picked].map(id => NAMES[id]);
  $('view').classList.toggle('some', some); $('faces').classList.toggle('some', some);
  for (const id of IDS) { const on = picked.has(id), f = figs[id]; if (f) { f.setAttribute('aria-pressed', on); f._tag.classList.toggle('on', on); if (on) setPose(f, 'front'); } $('faces').querySelector(`[data-id=${id}]`).setAttribute('aria-pressed', on); }
  const w = $('whom'); w.replaceChildren();
  if (challenged) { w.append(`Answering ${NAMES[challenged.speaker]}: “${challenged.text.slice(0, 64).trim()}…”`); const b = el('button', 'quiet', 'Let it go'); b.type = 'button'; b.onclick = () => { challenged = null; showPicked(); }; w.append(b); }
  else w.append(!some ? 'To the whole table' : picked.size === 1 ? `Alone with ${names[0]}` : `${listNames(names)} will debate it`);
  $('everyone').hidden = !some && !challenged;
}
$('everyone').onclick = () => { picked.clear(); challenged = null; showPicked(); };
function answerBack(t) { if (busy) return; challenged = { speaker: t.speaker, text: t.balloons.join(' ') }; picked = new Set([t.speaker]); showPicked(); $('q').placeholder = `Tell ${NAMES[t.speaker]} what is wrong with that`; $('q').focus(); }

/* ---------- notes on sources ---------- */
const BASIS = { teaching: ['Documented', 'This is something the texts themselves say. The wording in the balloon is ours.'], reading: ['An interpretation', 'This depends on a reading of the texts that others dispute.'], extension: ['Our extension', 'Nothing in the texts addresses this directly. We applied the thinker\'s reasoning to it.'] };
function passageNode(s) { const f = document.createDocumentFragment(), q = el('blockquote', '', s.text); const c = el('small', '', (s.kind === 'summary' ? 'Our summary, not his words. ' : 'Exact text. ') + s.cite + '. '); const a = el('a', '', 'Open the source'); a.href = s.url; a.target = '_blank'; a.rel = 'noopener'; c.append(a); q.append(c); f.append(q); return f; }
function open(d, ...nodes) { const x = el('button', 'quiet close', 'Close'); x.type = 'button'; x.onclick = () => d.close(); d.replaceChildren(x, ...nodes); d.onclick = e => { if (e.target === d) d.close(); }; if (!d.open) d.showModal(); d.scrollTop = 0; }
const title = (id, t) => { const h = el('h2', '', t); h.id = id; return h; };
function showSource(t) { const [k, why] = BASIS[t.basis] || BASIS.extension; open($('note'), title('noteh', k), el('p', '', why), ...(t.source ? [el('p', '', 'The passage behind it:'), passageNode(t.source)] : [el('p', '', 'No single passage stands behind this balloon.')])); }
$('about').onclick = () => open($('note'), title('noteh', 'What is this?'),
  el('p', '', 'A graphic novel you can walk into. Six thinkers from different centuries argue about present-day questions, and you can interrupt.'),
  el('p', '', 'The thinkers are characters. They did not say these things. Live balloons are written by an AI model working from a profile of each thinker and passages retrieved from his texts. Krishnamurti\'s books are still in copyright, so he is represented by our own short summaries with links.'),
  el('p', '', 'Conversations marked “Written in advance” were written for this comic and never change.'),
  el('p', '', 'What you type goes to Groq, which runs the model. This site keeps it only in this browser tab. Leave out names and private details. This is not medical, legal or financial advice.'));
async function showBooks(id = [...picked][0] || 'soc') {
  const { principles } = await getContent(), tabs = el('div', 'tabs');
  for (const k of IDS) { const b = el('button', '', NAMES[k]); b.type = 'button'; b.setAttribute('aria-pressed', k === id); b.onclick = () => showBooks(k); tabs.append(b); }
  const body = (principles[id] || []).map(p => { const s = el('section', 'tenet'), b = el('button', 'cut', 'Ask: ' + p.ask); b.type = 'button'; b.onclick = () => { $('shelf').close(); picked = new Set([id]); challenged = null; showPicked(); $('q').value = p.ask; grow(); $('q').focus(); }; s.append(el('h3', '', p.title), el('p', '', p.text), passageNode(p.source), b); return s; });
  open($('shelf'), title('shelfh', 'Their books'), tabs, ...(body.length ? body : [el('p', '', 'The shelf could not be loaded. Check your connection and try again.')]));
}
$('books').onclick = () => showBooks();

/* ---------- pages ---------- */
const actions = { back: answerBack, source: showSource, reply: q => { challenged = null; showPicked(); $('q').placeholder = q; $('q').focus(); } };
function mine(text, to) { const m = el('div', 'say-you'); m.append(el('span', 'by', 'You, to ' + to), el('span', '', text)); $('pages').append(m); return m; }
function drawExchange(e, i) {
  if (e.label) $('pages').append(el('p', 'cap label', e.label));
  const m = mine(e.q, e.to), n = mount($('pages'), direct(e.out, i, symbol), e.out, actions); symbol = e.out.symbol && e.out.symbol !== 'none' ? e.out.symbol : symbol; return [m, n];
}
const save = () => { try { sessionStorage.setItem('school', JSON.stringify(log.slice(-12))); } catch {} };
function talking() { document.body.classList.add('talking'); $('leave').hidden = false; $('deeper').hidden = !log.length || log.at(-1).label; }
const historyFor = () => log.slice(-3).flatMap(e => [{ who: 'you', text: e.q }, ...e.out.turns.map(t => ({ who: t.speaker, text: t.balloons.join(' ') }))]).slice(-10);
const usedIds = () => log.flatMap(e => e.out.turns.map(t => t.source?.id).filter(Boolean)).slice(-24);

function play(c) {
  if (busy) return;
  const e = { q: c.question, to: 'the whole table', label: 'Written in advance: ' + c.title, out: { mode: 'debate', symbol: c.symbol, turns: c.turns, unresolved: c.unresolved } };
  symbol = null; log.push(e); const [m] = drawExchange(e, log.length); save(); talking(); go(m); $('status').textContent = c.title;
}

const WHY = {
  busy: 'Too many people are talking to the table this minute. Give it a moment.', daily: 'The live table has used up its free allowance for today. It opens again tomorrow.', visitor: 'You\'ve asked a great deal in a short time. Wait a few minutes.',
  unset: 'The live table isn\'t connected here.', offline: 'You seem to be offline.', failed: 'Nobody managed an answer to that. It happens.' };
function quiet(plate, cap, extra = []) { const [n] = mount($('pages'), [{ type: 'silence', span: 12, plate, says: [], figs: [] }], { turns: [] }, null); const c = el('div', 'ending'); c.append(el('p', 'ask', cap), ...extra); n.insertBefore(c, n.querySelector('.room')); layout(n); return n; }
const btn = (text, fn, cls = 'cut') => { const b = el('button', cls, text); b.type = 'button'; b.onclick = fn; return b; };

async function send({ question, sharper = false } = {}) {
  if (busy) return;
  question = (question ?? $('q').value).trim(); if (question.length < 2) { $('q').focus(); return; }
  const seats = [...picked], who = challenged ? NAMES[challenged.speaker] : seats.length ? listNames(seats.map(id => NAMES[id])) : 'the whole table';
  const req = { question, seats, challenged, sharper, history: historyFor(), used: usedIds(), m: new URLSearchParams(location.search).get('m') || undefined }; last = { question, seats, challenged, sharper };
  busy = new AbortController(); const ctl = busy, timer = setTimeout(() => ctl.abort('slow'), 58000);
  document.body.classList.add('talking'); $('go').hidden = true; $('stop').hidden = false; $('stop').focus({ preventScroll: true }); $('leave').hidden = false;
  const m = mine(sharper ? 'Go deeper. You haven\'t reached the bottom of it.' : question, who);
  const waiting = quiet('still', seats.length === 1 ? `${who} is thinking it over.` : 'They are looking at each other.'); go(m);
  const p2 = setTimeout(() => { const a = waiting.querySelector('.ask'); if (a) a.textContent = seats.length === 1 ? `${who} is taking his time.` : 'Someone is about to speak.'; }, 7000);
  $('status').textContent = 'Waiting for an answer.';
  let out; try {
    const res = await fetch('/api/table', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(req), signal: ctl.signal }); out = await res.json(); if (!res.ok) out = { kind: 'unavailable', reason: 'failed' };
  } catch { out = { kind: ctl.signal.aborted && ctl.signal.reason !== 'slow' ? 'stopped' : 'unavailable', reason: navigator.onLine ? 'failed' : 'offline' }; }
  clearTimeout(timer); clearTimeout(p2); resize.unobserve(waiting); waiting.remove(); m.remove(); busy = null; $('go').hidden = false; $('stop').hidden = true;
  if (out.kind === 'live') {
    const e = { q: sharper ? 'Go deeper. You haven\'t reached the bottom of it.' : question, to: who, out }; log.push(e); const [mm] = drawExchange(e, log.length); save();
    if (!sharper) $('q').value = ''; $('q').placeholder = 'Say something back'; grow(); challenged = null; showPicked(); talking(); go(mm); $('status').textContent = 'They have answered. ' + out.turns.length + ' turns.'; return;
  }
  if (!sharper) { $('q').value = question; grow(); } challenged = last.challenged; showPicked();
  let n;
  if (out.kind === 'stopped') { $('status').textContent = 'Stopped. Your words are still in the box.'; if (!log.length) { document.body.classList.remove('talking'); $('leave').hidden = true; } return; }
  if (out.kind === 'care') { $('q').value = ''; grow(); const a = el('a', 'cut', 'Find a free helpline near you'); a.href = 'https://findahelpline.com'; a.target = '_blank'; a.rel = 'noopener'; n = quiet('sym-candle', 'The comic stops here for a moment. If this is about you, please don\'t sit with it alone. Talk to someone you trust today, and call your local emergency number if you might be in danger.', [a]); }
  else if (out.kind === 'decline') n = quiet('still', 'The table won\'t take that one up. Try asking about what lies underneath it.');
  else n = quiet('sym-candle', WHY[out.reason] || WHY.failed, [el('p', '', 'Your question is still in the box.'), btn('Try again', () => { n.remove(); send(last); })]);
  go(n, 'center'); $('status').textContent = n.querySelector('.ask').textContent;
}
$('dock').onsubmit = e => { e.preventDefault(); send(); };
$('stop').onclick = () => busy?.abort('you');
$('deeper').onclick = () => { const e = log.at(-1); if (e) send({ question: e.q.startsWith('Go deeper') ? (log.findLast(x => !x.q.startsWith('Go deeper')) || e).q : e.q, sharper: true }); };
const grow = () => { const q = $('q'); q.style.height = 'auto'; q.style.height = Math.min(130, q.scrollHeight) + 'px'; };
$('q').oninput = grow; $('q').onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); } };
function clear() { log = []; symbol = null; challenged = null; picked.clear(); $('pages').replaceChildren(); try { sessionStorage.removeItem('school'); } catch {} document.body.classList.remove('talking'); $('leave').hidden = $('deeper').hidden = true; $('q').placeholder = 'Ask what is actually on your mind'; showPicked(); }
$('leave').onclick = () => {
  busy?.abort('you'); const qs = log.map(e => e.out.unresolved).filter(Boolean).slice(-3);
  const n = quiet('chair', 'You push back the chair. They were still talking when you closed the door.', [...(qs.length ? [el('p', '', 'What nobody settled:'), ...qs.map(q => el('p', '', q))] : []), btn('Keep these pages (print or PDF)', () => print()), ' ', btn('Start a new chapter', () => { clear(); scrollTo(0, 0); })]); go(n, 'center');
};
try { log = JSON.parse(sessionStorage.getItem('school') || '[]').filter(e => e?.out?.turns?.length); } catch { log = []; }
showPicked();
if (location.hash === '#table') sit(false);
if (log.length) { log.forEach((e, i) => drawExchange(e, i + 1)); talking(); }
