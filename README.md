# The School of Thought: The Seventh Chair

*Where answers end, inquiry begins.*

A scrolling graphic novel. Six thinkers from different centuries sit around a table and argue about whether humanity has grown wiser or only built cleverer tools. The seventh chair is yours.

Made for [InnovArt 2027](https://innovart2027.devpost.com/).

## Status

**Working:** Chapter I, the authored comic, on desktop and phones, with reduced-motion support.

**Not built yet:** the live conversation. "Take your seat" currently shows a note. Planned: a server-side moderator, replies drawn as new comic panels, and quotations looked up from a checked source library so the model never writes one.

## Run it

It is a static page with no build step.

```sh
python3 -m http.server -d public 8000
```

Smoke test (needs Python and Playwright): `python3 tests/smoke.py`

## How it works

- `public/index.html` holds the page. Speech is real text; JavaScript draws each balloon around it and points the tail at the speaker.
- Wide scenes are two halves of one drawing. They sit side by side on desktop and stack on phones.
- [`docs/visual-direction.md`](docs/visual-direction.md) has the art rules and the list of drawings still needed.

## Honesty notes

- This is fiction. The six never met, and every word in a balloon is invented.
- The illustrations were made with AI image generators (Canva and Gamma) from original prompts. The character designs are interpretations; no likeness of Lao Tzu is known.
- Code and text were developed with AI assistance (Claude).
- Fonts: Patrick Hand SC and Londrina Solid; licences are in `public/fonts`.
