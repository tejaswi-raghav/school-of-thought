import soc from './soc.js'; import nie from './nie.js'; import kri from './kri.js'; import mar from './mar.js'; import lao from './lao.js'; import viv from './viv.js';
export const THINKERS = { soc, nie, kri, mar, lao, viv };
export const IDS = Object.keys(THINKERS);
export const NAMES = Object.fromEntries(IDS.map(id => [id, THINKERS[id].name]));
