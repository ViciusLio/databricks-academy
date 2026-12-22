# Academy style guide: make it stick

A course must be remembered, not only correct. Correctness comes first (docs/VERIFICATION.md), personality second, and the two never mix:
**a joke never carries a technical claim.** Facts live in text with a `src:` link; humour lives in the framing around them.

## The story thread
See docs/NARRATIVE.md for the Dante and alchemy frame (books, stages, Virgilio = the docs, Beatrice = Genie, the canto slide).

- Hero: **Sara**, junior data engineer at **DataDevilAngel**, a fictional data company (synthetic orders, customers, regions). Sidekick: **Gigi**, the ancient
  legacy script nobody dares touch. Villain: **the 3 a.m. alert**. Keep cast and company fictional and generic; no real people, brands or clients.
- Each module opens with a **Mission** (one realistic problem Sara faces) and closes with a **Badge unlocked** slide (what you can now do).
- The whole course is "From Zero to Hero": Sara's arc from clicking in the UI to a reviewed, deployed, audited pipeline.

## Voice
- Talk to one person. Short sentences. Concrete before abstract: scenario, then concept, then docs.
- Humour that works: understatement, relatable pain ("it worked on my laptop"), light self-irony, food puns used sparingly (one per few slides).
- Humour that does not: sarcasm about tools or people, memes that need explaining, jokes on every slide, hype words, long dashes, AI-sounding triplets.
- 1 to 2 jokes per slide at most, and a slide may have none. A good slide has a surprise in its title or its last line.

## Slide recipe (14 to 18 slides)
1. Title with a promise ("Your first bundle, before the coffee gets cold").
2. **Mission** slide: the problem, in story form.
3. 3 to 5 concept slides, one idea each, with a visual (diagram, flow, table, terminal) instead of a bullet wall.
4. A "watch it happen" sequence: terminal commands with the expected output, revealed step by step (fragments).
5. **Pitfalls** slide ("Where Sara got burned").
6. Quiz slide (3 questions, answers on the next slide).
7. **Badge unlocked** slide: badge name, 3 outcomes, link to the lab and the theory page.

## Visual toolkit (all available in `site/theme.css`, see `modules/_template/slides.en.md`)
- `<div class="terminal" markdown="1">`: command-line look, for commands and outputs.
- `<div class="flow" markdown="1">` with `<span class="step">`: horizontal process with arrows (e.g. init, validate, deploy, run).
- `<div class="cards" markdown="1">`: 2 to 4 cards with an icon in the title (emoji allowed in cards, like the owner's decks).
- `<div class="callout tip|warn|danger" markdown="1">`: tips, warnings, "Sara got burned here".
- `<div class="joke" markdown="1">`: a small gold aside, for the joke or the one-liner. Never for facts.
- Fragments: add `{: .fragment }` after a block (or an `attr_list` class on HTML) to reveal it on click.
- Inline SVG diagrams are welcome (architecture, medallion layers, bundle lifecycle). Keep them inside the 1280x720 stage and add a `src:` link.
- `<div class="badge-slide" markdown="1">` for the closing Badge slide.

## module.yml fields that feed READMEs and the index (single source of truth)
`mission` (EN/IT one-liner), `outcomes` (3 to 5 "You can ..." bullets, EN/IT), `skills` (tags), `badge` (EN/IT name), `use_case` (EN/IT).
Per-module `README.md` files and the module table in the root README are GENERATED from these (`python scripts/gen_readmes.py`); do not edit them by hand.

## Do not
Invent numbers for effect, put a claim in a joke, copy memes or lyrics, name real companies or people, show real data, leave a slide without `src:`.
