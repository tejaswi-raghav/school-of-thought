import { ART, compose, tail, SCRIPTED } from './compose.js';

const NAMES = { soc: 'Socrates', nie: 'Nietzsche', kri: 'Krishnamurti', mar: 'Marcus Aurelius', lao: 'Lao Tzu', viv: 'Vivekananda' };
const $ = id => document.getElementById(id);
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; };
let last = null, history = [], challenged = null, busy = false;

for (const [id, name] of [['all', 'Everyone'], ...Object.entries(NAMES)]) {
  const l = el('label', '', name), i = el('input'); i.type = 'radio'; i.name = 'who'; i.value = id; i.checked = id === 'all'; l.prepend(i); $('who').append(l);
}
const who = () => document.querySelector('[name=who]:checked').value;
const look = id => { document.querySelector(`[name=who][value=${id}]`).checked = true; };
const aim = c => { challenged = c; $('aim').hidden = !c; if (c) { $('aim').firstElementChild.textContent = `You are pushing back on ${NAMES[c.speaker]}.`; look(c.speaker); $('q').focus(); } };
$('unaim').onclick = () => { aim(null); look('all'); };

$('sit').onclick = () => { $('room').hidden = false; $('roomh').focus({ preventScroll: true }); $('room').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); };

function picture(art, zoom, strip) {
  const a = ART[art], p = el('div', 'p fr'), crop = el('div', 'crop'), im = el('img');
  im.src = 'img/' + a.img; im.alt = a.alt; im.style.transformOrigin = a.eyes.map(v => v + '%').join(' ');
  if (strip) im.style.objectPosition = `50% ${a.eyes[1]}%`; else if (zoom !== 1) im.style.transform = `scale(${zoom})`;
  crop.append(im); p.append(crop); return p;
}
function slipFor(source, name) {
  const b = el('button', 'link', 'Source note'), s = el('div', 'slip'); b.type = 'button'; s.hidden = true;
  b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-label', 'Source note for ' + name);
  if (source.kind === 'quote') s.append(el('q', '', source.text)); else s.append(el('b', '', 'Our summary, not a quotation: '), source.text);
  const c = el('small', '', source.cite + '. '), a = el('a', '', 'Read it'); a.href = source.url; a.target = '_blank'; a.rel = 'noopener'; c.append(a); s.append(c);
  b.onclick = () => { s.hidden = !s.hidden; b.setAttribute('aria-expanded', String(!s.hidden)); };
  return [b, s];
}
function cellFor({ turn, art, zoom }, live) {
  const name = NAMES[turn.speaker], c = el('div', 'cell ink');
  const say = el('div', 'say pop', turn.line); say.dataset.t = tail(art, zoom).join();
  const by = el('p', 'who', name + ' '), to = turn.to === 'you' ? 'to you' : NAMES[turn.to] ? 'to ' + NAMES[turn.to] : '';
  if (to) by.append(el('small', '', to));
  c.append(say, picture(art, zoom), by);
  const tools = el('div', 'tools');
  if (live) { const b = el('button', 'link', 'Push back'); b.type = 'button'; b.setAttribute('aria-label', 'Push back on ' + name); b.onclick = () => aim({ speaker: turn.speaker, line: turn.line }); tools.append(b); }
  let slip; if (turn.source) { const [b, s] = slipFor(turn.source, name); tools.append(b); slip = s; }
  if (tools.childElementCount) c.append(tools); if (slip) c.append(slip);
  return c;
}
function rowFor(row, live) {
  if (row.layout === 'silence') {
    const r = el('div', 'row eyesrow ink'), p = picture(row.cells[0].art, 1, true); p.append(el('div', 'cap', NAMES[row.cells[0].turn.speaker] + ' says nothing.')); r.append(p); return r;
  }
  const r = el('div', `row ${row.layout === 'clash' ? 'clashrow' : row.layout}${row.flip ? (row.layout === 'n1' ? ' right' : ' alt2') : ''}`);
  r.append(...row.cells.map(c => cellFor(c, live))); return r;
}
const settle = async root => {
  await Promise.all([...root.querySelectorAll('img')].map(i => i.decode().catch(() => {})));
  root.querySelectorAll('.fr').forEach(comic.frame); root.querySelectorAll('.say').forEach(comic.balloon);
};
const wait = ms => new Promise(r => setTimeout(r, ms));

async function draw(turns, live) {
  const cells = [];
  for (const row of compose(turns)) { const r = rowFor(row, live); $('story').append(r); await settle(r); cells.push(...(r.matches('.ink') ? [r] : r.querySelectorAll('.ink'))); }
  cells[0].scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'center' });
  for (const c of cells) { c.classList.add('in'); await wait(calm ? 0 : 1100); }
}
function mine(text, to) {
  const m = el('div', 'mine cell'), s = el('div', 'say pop', text), p = el('div', 'p'), i = el('img'); i.src = 'img/hand.jpg'; i.alt = 'Your hand on the seventh chair';
  s.dataset.t = '8,52'; p.append(i); m.append(s, p); $('story').append(m); return m;
}
const note = (text, link) => { const n = el('div', 'note', text); if (link) { const a = el('a', '', link[0]); a.href = link[1]; a.target = '_blank'; a.rel = 'noopener'; n.append(' ', a); } $('story').append(n); n.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); };

async function send(mode) {
  if (busy) return;
  const question = mode === 'disagree' ? last : $('q').value.trim();
  if (!question) return;
  busy = true; $('go').disabled = $('more').disabled = true;
  const body = { question, to: mode === 'disagree' ? 'all' : who(), mode, history, challenged };
  const m = mine(mode === 'disagree' ? 'You cannot all be right. Go on.' : question); await settle(m); m.querySelector('.pop').classList.add('in');
  m.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
  $('status').textContent = 'The table is thinking.';
  let out;
  try {
    const res = await fetch('/api/table', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(50000) });
    out = await res.json(); if (!res.ok) out = { kind: 'scripted', reason: 'failed' };
  } catch { out = { kind: 'scripted', reason: 'failed' }; }
  $('status').textContent = '';
  if (out.kind === 'live') {
    await draw(out.turns, true);
    history = out.turns.filter(t => t.line).map(({ speaker, line }) => ({ speaker, line }));
    last = question; $('more').hidden = false; $('q').value = ''; aim(null); look('all');
    $('status').textContent = 'They are waiting for you.';
  } else if (out.kind === 'care') {
    note('The comic stops here for a moment. If this is about you, please do not sit with it alone: talk to someone you trust today, and call your local emergency number if you might be in danger. You can find a free helpline in your country at', ['findahelpline.com', 'https://findahelpline.com']);
  } else if (out.kind === 'decline') {
    note('The table will not take that one up. Try asking what lies underneath it.');
  } else {
    note((out.reason === 'visitor' ? 'You have asked a lot in a short time. Wait a few minutes for live answers.' : out.reason === 'busy' ? 'The live table has reached its limit for now.' : 'The live table could not answer.') + ' The scene below was written in advance and does not reply to you. Your question is still in the box.');
    if (mode === 'disagree') $('q').value = question;
    await draw(SCRIPTED, false);
  }
  busy = false; $('go').disabled = $('more').disabled = false;
}
$('ask').onsubmit = e => { e.preventDefault(); send(challenged ? 'challenge' : 'ask'); };
$('more').onclick = () => send('disagree');
