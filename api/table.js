import { askTable, readRequest } from '../lib/table.js';

// Best effort only: each server instance keeps its own count. Groq's own limits are the hard stop.
const seen = new Map();
const WINDOW = 10 * 60e3, MAX = 12;
function tooMany(ip) {
  const now = Date.now();
  if (seen.size > 2000) seen.clear();
  const hits = (seen.get(ip) || []).filter(t => now - t < WINDOW);
  hits.push(now); seen.set(ip, hits);
  return hits.length > MAX;
}
const reply = (body, status = 200) => Response.json(body, { status, headers: { 'cache-control': 'no-store' } });

export async function POST(request) {
  const origin = request.headers.get('origin');
  if (origin && new URL(origin).host !== request.headers.get('host')) return reply({ error: 'origin' }, 403);
  const raw = await request.text();
  if (raw.length > 6000) return reply({ error: 'too long' }, 413);
  let body; try { body = JSON.parse(raw); } catch { return reply({ error: 'bad request' }, 400); }
  const r = readRequest(body);
  if (!r) return reply({ error: 'empty question' }, 400);
  if (tooMany((request.headers.get('x-forwarded-for') || 'local').split(',')[0].trim())) return reply({ kind: 'scripted', reason: 'visitor' });
  return reply(await askTable(r, process.env.GROQ_API_KEY));
}
