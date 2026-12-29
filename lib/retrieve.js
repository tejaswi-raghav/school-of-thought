// Small BM25 search over each thinker's own passages. No thinker can be handed another thinker's text.
import { readFileSync } from 'node:fs';
const CORPUS = JSON.parse(readFileSync(new URL('./corpus.json', import.meta.url), 'utf8'));
const STOP = new Set('a an and are as at be been but by can could did do does for from had has have he her his how i if in into is it its may me more most my no nor not of on or our she should so some such than that the thee their them then there these they this thou thy to too unto us was we were what when which who whom why will with would ye you your yet shall must let one upon out up all any'.split(' '));
const stem = w => w.replace(/(ings?|edly|ed|ness|ments?|ly|eth|est|ies|es|s)$/,'').slice(0, 9);
export const words = s => (s.toLowerCase().match(/[a-z]+/g) || []).filter(w => w.length > 2 && !STOP.has(w)).map(stem).filter(w => w.length > 2);

const index = {};
for (const p of CORPUS) {
  const ix = index[p.w] ||= { docs: [], df: new Map(), len: 0 };
  const tf = new Map(); const ws = words(p.t);
  for (const w of ws) tf.set(w, (tf.get(w) || 0) + 1);
  for (const w of tf.keys()) ix.df.set(w, (ix.df.get(w) || 0) + 1);
  ix.docs.push({ p, tf, n: ws.length }); ix.len += ws.length;
}
const BY_ID = new Map(CORPUS.map(p => [p.id, p]));
export const passage = id => BY_ID.get(id) || null;

export function search(thinker, query, n = 3, seen = []) {
  const ix = index[thinker]; if (!ix) return [];
  const q = [...new Set(words(query))], N = ix.docs.length, avg = ix.len / N, used = new Set(seen);
  return ix.docs.filter(d => !used.has(d.p.id)).map(d => {
    let s = 0;
    for (const w of q) { const f = d.tf.get(w); if (!f) continue; const df = ix.df.get(w); s += Math.log(1 + (N - df + .5) / (df + .5)) * f * 2.2 / (f + 1.2 * (.4 + .6 * d.n / avg)); }
    return { p: d.p, s };
  }).filter(x => x.s > 0).sort((a, b) => b.s - a.s).slice(0, n).map(x => x.p);
}
