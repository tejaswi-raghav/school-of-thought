# The School of Thought

A graphic novel you can walk into. Six thinkers who never met are arguing at a round table, and the seventh chair is yours. A fiction: nobody here said any of this.

## What a visitor can do

- **Ask one thinker** by clicking him. **Debate:** click two or more. **Roundtable:** click nobody.
- **Challenge:** "Answer back" on any balloon.
- **Explore:** "Their books" holds 24 principles, each with the passage behind it.
- Listen to three discussions written in advance. They are labelled and work without the live table.

## How it works

| Part | Where |
|---|---|
| Scene director: exchange in, panels out (nine compositions) | `public/director.js` |
| Panel renderer: figures, table, balloons as real text | `public/scene.js` |
| Measured artwork data, exported from the Blender cameras | `public/art.js` |
| Six separate philosophical profiles | `lib/thinkers/*.js` |
| About 3,500 passages, searched per thinker (BM25) | `lib/corpus.json`, `lib/retrieve.js` |
| Conversation: scout, plan, write, check | `lib/roundtable.js` |
| The only file that knows the AI provider | `lib/model.js` |
| HTTP endpoint | `api/table.js` |

Each live question makes three calls to Groq. A scout reads it, checks for risk and picks search words. A planner works out the argument beat by beat from the profiles and retrieved passages. A writer turns the beats into balloons. The code then drops claimed quotations, detaches passages that belong to another thinker, and never lets a turn without a passage call itself documented.

If the live table fails, the page says so, keeps the question and offers a retry. Written scenes are never passed off as live ones.

## Sources

Plato (Jowett), Nietzsche (Common, Zimmern), Marcus Aurelius (Long) and the Tao Te Ching (Legge) from Project Gutenberg; Vivekananda from Wikisource. Krishnamurti's work is in copyright, so he is represented only by 17 short summaries of ours, with links. Passages with slurs, or that could be harmful out of context, were filtered out.

## Artwork

The arms and hands are posed from the MakeHuman base body, whose assets are released under CC0 1.0 (`tools/art/arms.py`, `arm.npz`). The room was modelled in Blender (`tools/art/room.py`) and turned into pen, hatching and spot colour by `tools/art/ink.py`. The thinkers come from the project's own AI-generated character sheets (`docs/character-sheets.jpg`), cut out and coloured by `tools/art/cut.py`. These scripts record how the art was made; their file paths are from the machine that ran them.

## Run

`npm test` runs the tests. Live answers need `GROQ_API_KEY` in the server environment, never in the repository.
