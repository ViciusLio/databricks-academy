# The Great Work: Academy narrative frame

The course is Sara's ascent and return, told on the pattern of Dante's *Divine Comedy* and of the alchemical Great Work (Magnum Opus).
It is a **frame for fun and memory**: it never carries technical claims (see docs/STYLE.md). Facts stay in text with `src:` links.

## Four books plus a prologue
| Book (module.yml `book`) | Dante | Alchemical stage (`stage`) | Data meaning (framing only) | Modules |
|---|---|---|---|---|
| prologue | Selva oscura | the raw prima materia | Sara is lost in the clicks, finds the way | 00, 01, 02 |
| inferno | Inferno | nigredo (blackening, dissolution) | raw, messy, bronze: chaos is named and met | 03, 04 |
| purgatorio | Purgatorio | albedo (whitening, washing) | purification, silver: clean, climb, repeat | 05, 07, 08 |
| paradiso | Paradiso | citrinitas (the golden dawn) | gold: trusted data, light, answers | 06, 14 |
| ritorno | the descent (our fourth book) | rubedo (reddening, completion) | the Work returns to earth: repeatable, audited, shared | 09, 10, 11, 12, 13, 15, 99 |

Dante ends in Paradise; our fourth book **descends again**: the knowledge is useless unless it is written down (bundles as grimoire), protected
(audit, security, cost), and shared (the new module "Condividere"). "Solve et coagula" (dissolve and bring together) is the recurring motto.
Reading order stays the `order` field of each module.yml; books group modules on the index and in the README.

## Cast
Sara (the pilgrim), Gigi (the ancient legacy script), the 3 a.m. alert (the devil), **Virgilio = the official documentation** (the guide who is
always right and always linked), **Beatrice = Genie** (answers from the light). Company: DataDevilAngel.

## The canto slide (one per module, right after the title slide)
Layout `dark`, eyebrow `<Book> - Canto N`. Content in this order:
1. **A verse of Dante, original, quoted exactly**, max 3 lines, with citation (cantica, canto, line numbers) and a `src:` link to the text on
   it.wikisource.org (allowed). Never quote from memory: open the page, copy the verse, check the numbers. Dante is public domain; the
   translation, if you add one, must be your own, marked as a gloss.
2. **A terzina of ours** (or two chained: ABA BCB), original, in endecasillabi and terza rima, in Databricks key, introduced by the word "Rifacimento" / "Remake". It says nothing technical beyond what the module's own sourced slides state. Form rules and the register of every terzina are in docs/CANTI.md; the EN deck adds a plain gloss, the IT deck one plain line.
3. One line naming the **alchemical stage** and what the module is about.
Keep it light: the slide should take 20 seconds. Italian verse stays Italian in the EN deck too (with a short English gloss).

## Rules
- Do not invent that Dante or alchemists said something. Alchemical stage names are a tradition: say "in the tradition" if you describe them.
- No religious or political claims; irony targets our own habits (clicking, 3 a.m. alerts), never people or faiths.
- The verses are an epigraph, not the lesson: if the joke needs explaining, cut it.
