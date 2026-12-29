// The only file that knows which provider is used.
const URL_ = 'https://api.groq.com/openai/v1/chat/completions';
export const WRITERS = ['qwen/qwen3.8-27b', 'openai/gpt-oss-120b', 'openai/gpt-oss-20b'];
export const SCOUT = 'openai/gpt-oss-20b';

export async function complete({ model, system, user, schema, name, max, effort = 'low', temperature = .8, ms = 22000 }, key, fetchFn, signal) {
  const signals = [AbortSignal.timeout(ms)]; if (signal) signals.push(signal);
  const res = await fetchFn(URL_, {
    method: 'POST', signal: AbortSignal.any(signals),
    headers: { authorization: `Bearer ${key}`, 'content-type': 'application/json' },
    body: JSON.stringify({
      model, temperature, max_completion_tokens: max, reasoning_effort: effort, ...(model.startsWith('qwen') ? { reasoning_format: 'hidden' } : { include_reasoning: false }),
      messages: [{ role: 'system', content: system }, { role: 'user', content: user }],
      response_format: { type: 'json_schema', json_schema: { name, strict: true, schema } },
    }),
  });
  if (!res.ok) {
    const text = (await res.text()).slice(0, 300).replace(/org_\w+/g, 'org');
    const e = new Error(`${model} ${res.status} ${text}`); e.status = res.status; e.busy = res.status === 429; e.daily = /per day|TPD|RPD/i.test(text); throw e;
  }
  const json = await res.json(), u = json.usage || {};
  console.log(name, model, u.prompt_tokens, u.completion_tokens);
  return JSON.parse(json.choices?.[0]?.message?.content || 'null');
}
