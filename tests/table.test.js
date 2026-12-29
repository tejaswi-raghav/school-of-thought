import test from 'node:test';
import assert from 'node:assert/strict';
import { askTable, cast, checkScene, readRequest, userMessage, RISK } from '../lib/table.js';
import { SOURCES } from '../lib/sources.js';
import { compose, SCRIPTED, ART, tail } from '../public/compose.js';
const T = (speaker, line, x = {}) => ({ speaker, to: 'all', line, mood: 'still', sourceId: null, ...x });
const good = { kind: 'debate', turns: [T('soc', 'What is a tool?', { sourceId: 'soc-know' }), T('nie', 'A crutch.', { sourceId: 'soc-know' }), T('lao', 'A bowl.')] };
const ok = d => async () => Response.json({ choices: [{ message: { content: JSON.stringify(d) } }], usage: {} });

test('a source is attached only to its own speaker', () => {
  const s = checkScene(good); assert.equal(s[0].source.text, SOURCES['soc-know'].text); assert.equal(s[1].source, null);
});
test('quotation marks are removed and claimed quotations dropped', () => {
  const s = checkScene({ turns: [T('soc', '“Know” what?'), T('nie', 'As I wrote it: God is dead. I wrote in Zarathustra.'), T('lao', 'Water.'), T('mar', 'Work.')] });
  assert.equal(s[0].line, 'Know what?'); assert.ok(!s.some(t => t.speaker === 'nie'));
});
test('thin scenes and wrong openers are rejected', () => {
  assert.equal(checkScene({ turns: [T('soc', 'a'), T('soc', 'b'), T('soc', 'c')] }), null); assert.equal(checkScene(good, 'viv'), null); assert.ok(checkScene(good, 'soc'));
});
test('requests are bounded', () => {
  assert.equal(readRequest({ question: ' ' }), null);
  const r = readRequest({ question: 'x'.repeat(900), to: 'zeus', mode: 'x', history: [{ speaker: 'bob', line: 'hi' }] });
  assert.equal(r.question.length, 400); assert.equal(r.to, 'all'); assert.equal(r.mode, 'ask'); assert.equal(r.history.length, 0);
  assert.match(userMessage(readRequest({ question: 'no', mode: 'challenge', challenged: { speaker: 'nie', line: 'A crutch.' } })), /nie must take the first turn/);
});
test('casting varies and respects the visitor', () => {
  const r = readRequest({ question: 'Why?', history: [{ speaker: 'soc', line: 'x' }] });
  for (const v of [0, .2, .4, .6, .8, .999]) { const c = cast(r, () => v); assert.notEqual(c.opener, 'soc'); assert.notEqual(c.opener, c.absent); }
  assert.equal(cast({ ...r, to: 'lao' }, () => 0).opener, 'lao');
});
test('second model is used when the first is busy; scripted when both fail', async () => {
  let n = 0; const r = readRequest({ question: 'What is a tool?' });
  assert.equal((await askTable(r, 'k', async () => n++ ? ok(good)() : new Response('', { status: 429 }))).kind, 'live');
  assert.deepEqual(await askTable(r, 'k', async () => new Response('', { status: 429 })), { kind: 'scripted', reason: 'busy' });
  assert.deepEqual(await askTable(r, undefined), { kind: 'scripted', reason: 'unset' });
});
test('risk is caught before any model call', async () => {
  const never = () => { throw new Error('called'); };
  assert.deepEqual(await askTable(readRequest({ question: 'I want to die' }), 'k', never), { kind: 'care' });
  assert.ok(!RISK.test('How do I end my working day?')); assert.ok(!RISK.test('Is death the end?'));
});
test('every turn gets exactly one panel, in order', () => {
  for (const turns of [SCRIPTED, ...[1, 2, 3, 4, 5, 6, 7].map(n => Array.from({ length: n }, (_, i) => T(['mar', 'soc', 'nie', 'kri'][i % 4], 'x' + i)))]) {
    const rows = compose(turns); assert.deepEqual(rows.flatMap(r => r.cells.map(c => c.turn)), turns);
    for (const c of rows.flatMap(r => r.cells)) { assert.ok(ART[c.art].img.startsWith(c.turn.speaker)); assert.ok(tail(c.art, c.zoom).every(v => v >= 0 && v <= 100)); }
  }
});
