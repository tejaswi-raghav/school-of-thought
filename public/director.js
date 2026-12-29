// The scene director: turns an exchange into a sequence of panels. Pure data in, pure data out, so it can be tested.
import { pose, SYMBOL, IDS } from './art.js';

const rng = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const TYPES = ['splash', 'duo', 'clash', 'shoulder', 'reactions', 'close', 'silence', 'table', 'window', 'closing'];
const FIELD = { 0: 'paper', 1: 'mustard', 2: 'terracotta', 3: 'vermilion' };

export function direct(x, n = 0, lastSymbol = null) {
  const r = rng(97 + n * 131 + x.turns.length * 17), panels = [], turns = x.turns;
  const say = (turn, from = 0, to = turn.balloons.length, extra = {}) => ({ turn: turns.indexOf(turn), speaker: turn.speaker, balloons: turn.balloons.slice(from, to), first: from === 0, last: to >= turn.balloons.length, ...extra });
  const fig = (id, p, extra = {}) => ({ id, pose: p, ...extra });
  const asleep = new Set(); let start = 0, half = 0, duels = 0, since = 9, reacted = false, prev = '';
  const alone = new Set(turns.map(t => t.speaker)).size === 1;

  // Opening: a symbol when the subject is new, otherwise the whole table.
  const sym = SYMBOL[x.symbol];
  if (sym && x.symbol !== lastSymbol) {
    const t = turns[0]; panels.push({ type: 'splash', span: 12, plate: sym, symbol: x.symbol, says: [say(t, 0, 1, { voice: true })], figs: [] }); half = 1;
  } else if (!alone && x.mode !== 'challenge') {
    const t = turns[0]; panels.push({ type: 'table', span: 12, plate: 'pov', speaking: t.speaker, says: [say(t)], figs: IDS.map(id => fig(id, id === t.speaker ? pose(id, t.stance, t.heat) : 'front')) }); start = 1;
  }
  const cycle = alone ? ['close', 'window', 'shoulder', 'close'] : [];
  let col = 0;
  const place = p => { // pairs of single panels share a tier: 7 + 5, then 5 + 7
    p.span = p.want === 'narrow' ? 5 : 7; panels.push(p); col++;
  };
  for (let i = start; i < turns.length; i++) {
    const t = turns[i], u = turns[i + 1], from = i === 0 ? half : 0;
    if (from >= t.balloons.length) continue;
    const len = t.balloons.slice(from).join(' ').length;
    if (u && u.to === t.speaker && u.speaker !== t.speaker && since >= 2 && from === 0 && len + u.balloons.join(' ').length < 760) {
      const clash = Math.max(t.heat, u.heat) >= 2 || duels % 2 === 1; duels++; since = 0;
      panels.push({ type: clash ? 'clash' : 'duo', span: 12, plate: clash ? null : 'opp', overlay: clash ? 'rays' : null, pair: [t.speaker, u.speaker], heat: Math.max(t.heat, u.heat), says: [say(t, 0, undefined, { side: 0 }), say(u, 0, undefined, { side: 1 })],
        figs: [fig(t.speaker, t.heat >= 2 ? pose(t.speaker, t.stance, t.heat) : r() < .5 ? 'side' : 'three', { x: .2, look: 1 }), fig(u.speaker, u.heat >= 2 ? pose(u.speaker, u.stance, u.heat) : r() < .5 ? 'side' : 'three', { x: .8, look: -1 })] });
      prev = 'duo'; i++;
      if (Math.max(t.heat, u.heat) >= 2 && !reacted && !alone) { react([t.speaker, u.speaker]); }
      continue;
    }
    let type = cycle.length ? cycle[i % cycle.length] : t.stance === 'reflects' ? 'window' : t.heat >= 2 || t.stance === 'objects' ? 'close' : t.to !== 'you' && prev !== 'shoulder' ? 'shoulder' : t.stance === 'questions' && prev !== 'close' ? 'close' : 'window';
    if (type === prev && !cycle.length) type = type === 'close' ? 'shoulder' : 'close';
    const p = pose(t.speaker, t.stance, t.heat), s = [say(t, from)];
    if (type === 'close') place({ type, plate: t.heat ? null : r() < .5 ? 'shelfL' : 'shelfR', field: FIELD[t.heat] || 'paper', overlay: t.heat ? 'rays' : null, want: len < 190 ? 'narrow' : 'wide', says: s, figs: [fig(t.speaker, p, { x: .5 })] });
    else if (type === 'window') place({ type, plate: t.stance === 'reflects' ? null : 'win', field: t.stance === 'reflects' ? 'indigo' : 'paper', overlay: t.stance === 'reflects' ? 'night' : null, want: len < 210 ? 'narrow' : 'wide', says: s, figs: [fig(t.speaker, p, { x: .56 })] });
    else { const other = t.to !== 'you' ? t.to : null; place({ type: 'shoulder', plate: 'ots', want: 'wide', says: s, figs: [fig(t.speaker, p, { x: .66, look: -1 }), other ? fig(other, 'side', { x: .1, look: 1, shade: true, near: true }) : null].filter(Boolean) }); }
    prev = type; since++;
    if (t.heat >= 3 && !reacted && !alone) react([t.speaker]);
  }
  function react(busy) {
    const rest = IDS.filter(id => !busy.includes(id)).sort(() => r() - .5).slice(0, 3), look = ['reflects', 'questions', 'concedes'];
    panels.push({ type: 'reactions', span: 12, says: [], figs: rest.map((id, k) => fig(id, pose(id, look[k]), { field: ['indigo', 'mustard', 'moss'][k] })) }); reacted = true;
  }
  // Fill tiers: neighbours split 12 columns, a panel on its own takes the full width.
  for (let i = 0; i < panels.length; i++) {
    const a = panels[i], b = panels[i + 1]; if (a.span === 12) continue;
    if (b && b.span !== 12) { const w = p => p.type === 'shoulder' ? 2 : p.want === 'wide' ? 1 : 0, wide = w(a) === w(b) ? i % 2 === 0 : w(a) > w(b);
      a.span = wide ? 7 : 5; b.span = 12 - a.span; if (a.type === 'shoulder' && b.type === 'shoulder') a.span = b.span = 12; i++; } else { a.span = 12; a.aside = a.type !== 'shoulder'; }
  }
  if (x.unresolved) panels.push({ type: 'closing', span: 12, plate: n % 2 ? 'still' : 'over', says: [], figs: [], question: x.unresolved });
  return panels;
}
