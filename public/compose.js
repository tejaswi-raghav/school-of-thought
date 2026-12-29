// Panel composition: turns dialogue data into rows of panels chosen from the prepared artwork.
// head and eyes are percentages of the visible square crop.
export const ART = {
  soc:  { img: 'soc.jpg',  head: [44, 10], eyes: [47, 33], alt: 'Socrates at the table' },
  soc2: { img: 'soc2.jpg', head: [44, 10], eyes: [55, 28], alt: 'Socrates raises one finger' },
  nie:  { img: 'nie.jpg',  head: [47, 9],  eyes: [53, 35], alt: 'Nietzsche with clenched fists' },
  nie2: { img: 'nie2.jpg', head: [56, 6],  eyes: [45, 32], alt: 'Nietzsche leans in, fist on the table' },
  kri:  { img: 'kri.jpg',  head: [50, 14], eyes: [51, 35], alt: 'Krishnamurti, motionless, looking at you' },
  mar:  { img: 'mar.jpg',  head: [47, 7],  eyes: [42, 31], alt: 'Marcus Aurelius with folded hands' },
  lao:  { img: 'lao.jpg',  head: [42, 15], eyes: [47, 39], alt: 'Lao Tzu, unhurried' },
  viv:  { img: 'viv.jpg',  head: [55, 7],  eyes: [49, 38], alt: 'Vivekananda, palm raised' },
};
const pair = (a, b) => a && b && a.line && b.line && [a.speaker, b.speaker].sort().join() === 'nie,soc';

export function compose(turns) {
  const rows = [];
  let run = [], singles = 0, duos = 0;
  const flush = () => {
    while (run.length) {
      const n = run.length === 4 || run.length === 5 ? 2 : Math.min(run.length, 3);
      const cells = run.splice(0, n).map(t => ({ turn: t, art: t.speaker, zoom: t.mood === 'press' ? 1.3 : 1 }));
      rows.push({ layout: 'n' + n, flip: n === 1 ? singles++ % 2 === 1 : n === 2 ? duos++ % 2 === 1 : false, cells });
    }
  };
  for (let i = 0; i < turns.length; i++) {
    const t = turns[i];
    if (!t.line) { flush(); rows.push({ layout: 'silence', cells: [{ turn: t, art: t.speaker, zoom: 1 }] }); continue; }
    // The drawing has Socrates on the left, so the wide clash is used only when he speaks first.
    if (t.speaker === 'soc' && pair(t, turns[i + 1])) {
      flush();
      rows.push({ layout: 'clash', cells: [{ turn: t, art: 'soc2', zoom: 1 }, { turn: turns[++i], art: 'nie2', zoom: 1 }] });
      continue;
    }
    run.push(t);
  }
  flush();
  return rows;
}

// Where the balloon tail should land once the picture is zoomed around the eyes.
export function tail(art, zoom) {
  const { head: [x, y], eyes: [ex, ey] } = ART[art];
  return [ex + zoom * (x - ex), Math.max(4, ey + zoom * (y - ey))].map(n => Math.round(n * 10) / 10);
}

export const SCRIPTED = [
  { speaker: 'soc', to: 'you', line: 'You came with a question. Before anyone answers it, which word in it are you least sure of?', mood: 'still' },
  { speaker: 'nie', to: 'soc', line: 'Our guest knows the words well enough. Ask what the question is hiding.', mood: 'press' },
  { speaker: 'mar', to: 'nie', line: 'Whatever it protects, there is work waiting that needs no answer from either of you.', mood: 'still' },
  { speaker: 'kri', to: 'you', line: '', mood: 'silent' },
  { speaker: 'lao', to: 'mar', line: 'You put down the question to pick up the work. Try putting down both.', mood: 'still' },
].map(t => ({ ...t, source: null }));
