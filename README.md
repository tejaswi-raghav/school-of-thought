# The School of Thought: The Seventh Chair

*Where answers end, inquiry begins.*

A scrolling graphic novel. Six thinkers from different centuries sit around a table and argue about whether humanity has grown wiser or only built cleverer tools. The seventh chair is yours.

Made for [InnovArt 2027](https://innovart2027.devpost.com/).

## Status

**Chapter I:** an authored comic. The dialogue is fixed.

**The seventh chair:** ask your own question and the six answer live in new panels. You can address one thinker, push back on a line, or make them disagree harder. If the AI is unavailable, a scene written in advance plays instead and says so.

The other nine chapters are not built.

## Run it

There is no build step and there are no dependencies. Put a Groq key in `GROQ_API_KEY` and run `npx vercel dev`.

Tests: `npm test`. To check the page, serve it with `python3 -m http.server -d public 8000` and run `python3 tests/smoke.py` (needs Playwright).

## How it works

- `public/index.html` holds the page. Speech is real text; JavaScript draws each balloon around it and points the tail at the speaker.
- Wide scenes are two halves of one drawing. They sit side by side on desktop and stack on phones.
- [`docs/visual-direction.md`](docs/visual-direction.md) has the art rules and the list of drawings still needed.

## The live table

1. `api/table.js` checks the request and limits visitors (a best-effort count per server instance).
2. `lib/table.js` holds the moderator: six voices, the rules of the argument and a strict output format. One request writes the whole scene, first with `gpt-oss-120b`, then `gpt-oss-20b` if that fails.
3. `lib/sources.js` holds the source library. The model may only name a source id. The page prints the stored text, and a source is dropped if it belongs to a different thinker.
4. `public/compose.js` turns the dialogue data into panels chosen from the drawings.

Questions about suicide, self-harm or eating disorders stop the comic and point to help.

## Honesty notes

- This is fiction. The six never met, and every word in a balloon is invented.
- The illustrations were made with AI image generators (Canva and Gamma) from original prompts. The character designs are interpretations; no likeness of Lao Tzu is known.
- Code and text were developed with AI assistance (Claude).
- Fonts: Patrick Hand SC and Londrina Solid; licences are in `public/fonts`.
