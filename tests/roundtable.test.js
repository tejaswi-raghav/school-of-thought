import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { brief, castFor, check, converse, readRequest, readsLikeNotes, IDS, RISK } from '../lib/roundtable.js';
import { search, passage } from '../lib/retrieve.js';
import { THINKERS } from '../lib/thinkers/index.js';
import { direct, TYPES } from '../public/director.js';
import { FIG, POSE, PLATES, HAS_TOP } from '../public/art.js';

const T = (speaker, to, text, x = {}) => ({ who: speaker, to, say: [text], stance: 'builds', heat: 0, basis: 'extension', src: '', ...x });
const reply = d => Response.json({ choices: [{ message: { content: JSON.stringify(d) } }], usage: {} });
const SCOUT = { kind: 'talk', crux: 'c', symbol: 'cage', speakers: ['mar', 'nie', 'lao'], search: {} };
const provider = (scene, log = []) => async (_, o) => { const b = JSON.parse(o.body); log.push(b); const n = b.response_format.json_schema.name; return reply(n === 'scout' ? SCOUT : n === 'plan' ? { beats: scene.turns.map(({ say, ...t }) => ({ ...t, claim: 'c', because: 'b', detail: 'd' })), unresolved: 'u' } : { turns: scene.turns.filter(t => b.messages[1].content.includes(t.who === 'nie' ? 'Nietzsche to' : 'Socrates to')).map(t => ({ say: t.say })), unresolved: scene.unresolved }); };
const content = JSON.parse(readFileSync(new URL('../public/content.json', import.meta.url)));

test('the mode follows from who is selected', () => {
  const m = b => readRequest({ question: 'Why?', ...b }).mode;
  assert.equal(m({ seats: ['nie'] }), 'ask'); assert.equal(m({ seats: ['nie', 'soc'] }), 'debate');
  assert.equal(m({}), 'roundtable'); assert.equal(m({ seats: IDS }), 'roundtable');
  assert.equal(m({ seats: ['nie'], challenged: { speaker: 'lao', text: 'x' } }), 'challenge');
});

test('requests are bounded and junk is dropped', () => {
  assert.equal(readRequest({ question: ' ' }), null); assert.equal(readRequest(null), null);
  const r = readRequest({ question: 'x'.repeat(2000), seats: ['zeus', 'soc', 'soc'], history: [...Array(40)].map(() => ({ who: 'you', text: 'hi' })), used: ['mar1', '<b>'] });
  assert.equal(r.question.length, 600); assert.deepEqual(r.seats, ['soc']); assert.equal(r.history.length, 10); assert.deepEqual(r.used, ['mar1']);
});

test('each thinker has his own profile and is searched only in his own texts', () => {
  for (const id of IDS) {
    for (const k of ['method', 'holds', 'quarrels', 'weak', 'voice', 'avoid']) assert.ok(THINKERS[id][k]?.length, id + k);
    const hits = search(id, 'work soul freedom thought people', 5); assert.ok(hits.length, id); assert.ok(hits.every(p => p.w === id));
  }
  const first = search('mar', 'work bee hive', 1)[0].id; assert.notEqual(search('mar', 'work bee hive', 1, [first])[0].id, first);
});

test('a private conversation holds only the chosen thinker and carries the history', async () => {
  const log = [], r = readRequest({ question: 'And if I fail?', seats: ['nie'], history: [{ who: 'you', text: 'I quit my job in Pune' }, { who: 'nie', text: 'Good.' }] });
  const out = await converse(r, 'k', { fetchFn: provider({ plan: '', unresolved: 'What next?', turns: [T('nie', 'you', 'a.'), T('soc', 'nie', 'intruder'), T('nie', 'you', 'b.')] }, log) });
  assert.equal(out.kind, 'live'); assert.deepEqual(out.turns.map(t => t.speaker), ['nie', 'nie']);
  assert.equal(log.length, 3); for (const c of log.slice(1)) { const w = c.messages; assert.match(w[1].content, /Pune/); assert.match(w[0].content, /Nietzsche/); assert.doesNotMatch(w[0].content, /### soc|^Socrates: /m); assert.doesNotMatch(w[1].content, /Socrates/); }
});

test('a challenge is answered by the person challenged', () => {
  const r = readRequest({ question: 'No.', challenged: { speaker: 'lao', text: 'Leave it.' } });
  assert.equal(castFor(r)[0], 'lao'); assert.match(brief(r, ['lao'], ''), /Leave it\./);
  assert.equal(check({ turns: [T('mar', 'you', 'xx')] }, r, ['lao', 'mar'], new Map()), null);
});

test('sources: own passages only, no claim of documentation without one, no invented quotations', () => {
  const r = readRequest({ question: 'Why?', seats: ['soc', 'nie'] }), p = search('soc', 'wisdom', 1)[0], ids = new Map([[p.id, p]]);
  const s = check({ turns: [T('soc', 'nie', '“Know” what?', { src: p.id, basis: 'teaching' }), T('nie', 'soc', 'No.', { src: p.id, basis: 'teaching' }), T('soc', 'nie', 'As I said, I wrote in Athens.'), T('nie', 'soc', 'So.')] }, r, ['soc', 'nie'], ids).turns;
  assert.equal(s[0].source.text, passage(p.id).t); assert.equal(s[0].balloons[0], 'Know what?');
  assert.equal(s[1].source, null); assert.equal(s[1].basis, 'reading'); assert.equal(s.length, 3);
});

test('failure is reported, never papered over with scripted lines', async () => {
  const r = readRequest({ question: 'Why?' });
  assert.deepEqual(await converse(r, undefined), { kind: 'unavailable', reason: 'unset' });
  assert.deepEqual(await converse(r, 'k', { fetchFn: async () => new Response('tokens per day (TPD)', { status: 429 }) }), { kind: 'unavailable', reason: 'daily' });
  assert.deepEqual(await converse(r, 'k', { fetchFn: async () => new Response('x', { status: 500 }) }), { kind: 'unavailable', reason: 'failed' });
});

test('risk stops before any model call; ordinary questions about death do not', async () => {
  assert.deepEqual(await converse(readRequest({ question: 'I want to die' }), 'k', { fetchFn: () => { throw new Error('called'); } }), { kind: 'care' });
  assert.ok(!RISK.test('Is death the end?')); assert.ok(!RISK.test('How do I end my working day?'));
});

test('the director draws every balloon once, in order, with artwork that exists', () => {
  const art = f => existsSync(new URL(`../public/art/${f}.webp`, import.meta.url)), seen = new Set();
  for (const c of content.chapters) for (const n of [0, 1, 2, 3]) for (const cut of [2, 3, 5, 9, 99]) {
    const x = { mode: 'debate', symbol: n % 2 ? c.symbol : 'none', turns: c.turns.slice(0, cut), unresolved: 'x' }, panels = direct(x, n);
    assert.deepEqual(panels.flatMap(p => p.says.flatMap(s => s.balloons)), x.turns.flatMap(t => t.balloons));
    let col = 0;
    for (const p of panels) {
      seen.add(p.type); assert.ok(TYPES.includes(p.type)); col += p.span; assert.ok(col <= 12, 'tier overflow'); if (col === 12) col = 0;
      if (p.plate) { assert.ok(PLATES[p.plate] && art(p.plate)); if (HAS_TOP.has(p.plate)) assert.ok(art(p.plate + 'T')); }
      for (const f of p.figs) assert.ok(FIG[`${f.id}-${f.pose}`] && art(`${f.id}-${f.pose}`));
      if (p.type !== 'splash') for (const s of p.says) assert.ok(p.figs.some(f => f.id === s.speaker));
    }
    assert.equal(col, 0);
  }
  assert.ok(seen.size >= 8, [...seen].join());
  for (const id of IDS) for (const p of Object.values(POSE[id])) assert.ok(art(`${id}-${p}`));
});

test('authored passages belong to their speakers and match the library', () => {
  const all = [...content.chapters.flatMap(c => c.turns.filter(t => t.source).map(t => [t.speaker, t.source])), ...Object.entries(content.principles).flatMap(([w, l]) => l.map(p => [w, p.source]))];
  for (const [w, s] of all) { const p = passage(s.id); assert.equal(p.w, w); assert.equal(p.t, s.text); }
});

test('a planner reading its notes aloud is caught, and gets one rewrite', async () => {
  const b = { claim: 'He should take the safe job now', because: 'personal gain harms the community around him', detail: 'the father' };
  // Real lines from the live site, 29 December 2026.
  for (const bad of ["What is wrong in Vivekananda's reason is that even a surrendered effort still pursues a personal project.", 'Suppose you are a 28-year-old software engineer with a supportive family.', 'Take the same engineer and have him explain to his father.', 'I think he should take the safe job now, personal gain harms the community around him.']) assert.ok(readsLikeNotes([bad], b), bad);
  for (const good of ['Your father is frightened, and he has called it advice.', 'Suppose Lina keeps the job. Who does she eat dinner with?', "He'll ask about the shop. That's your reason to ring first."]) assert.ok(!readsLikeNotes([good], b), good);
  let writes = 0;
  const beats = ['soc', 'nie', 'soc'].map((who, i) => ({ who, to: i ? (who === 'soc' ? 'nie' : 'soc') : 'you', claim: 'c', because: 'b', detail: 'd', stance: 'objects', heat: 1, basis: 'extension', src: '' }));
  const f = async (_, o) => { const n = JSON.parse(o.body).response_format.json_schema.name;
    const c = n === 'scout' ? { kind: 'talk', told: ['their father wants them to take a safe job'], crux: 'x', symbol: 'none', speakers: ['soc', 'nie'], search: { soc: 'a', nie: 'b' } } : n === 'plan' ? { beats, unresolved: 'u' }
      : { turns: beats.map(() => ({ say: [++writes <= 3 ? 'Suppose you are a young engineer with a kind family.' : 'Ring him tonight, before he hears it from your aunt.'] })), unresolved: 'u' };
    return new Response(JSON.stringify({ choices: [{ message: { content: JSON.stringify(c) } }] })); };
  const out = await converse(readRequest({ question: 'My father wants me to take the safe job.', seats: ['soc', 'nie'] }), 'k', { fetchFn: f });
  assert.equal(out.kind, 'live'); assert.match(out.turns[0].balloons[0], /^Ring him/); assert.equal(writes, 6);
});

test('a visitor with a story is the case; only a general question gets an imagined person', () => {
  const r = readRequest({ question: 'My father wants me to take the safe job.', seats: ['soc', 'nie'] });
  assert.match(brief(r, r.seats, '', ['their father wants a safe job']), /no other person/i);
  assert.match(brief(r, r.seats, '', []), /introduced with Suppose/);
});
