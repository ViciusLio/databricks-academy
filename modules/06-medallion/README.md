# 06 · Medallion in practice: bronze, silver, gold

> After this module you can design bronze, silver and gold layers for a real feed, apply changes with AUTO CDC (SCD Type 1 and 2), model a small gold star, and spot the common anti-patterns.

### English

**Mission.** Sara's revenue dashboard changes overnight because cancelled orders, deleted rows and bad quantities leak in from raw files. She builds bronze, silver and gold to stop it.

**After this module you can:**

- Design bronze, silver and gold layers and say who reads each one
- Apply a change feed with AUTO CDC as SCD Type 1 and Type 2
- Quarantine bad rows with expectations instead of losing them
- Model a small gold star with materialized views
- Spot the common medallion anti-patterns

| Skills | Badge | Duration | Level | Prerequisites | Free Edition | Status |
|---|---|---|---|---|---|---|
| `medallion`, `auto-cdc`, `scd`, `expectations`, `data-modeling` | 🏅 Medallion Maker | 55 min | intermediate | `02-unity-catalog`, `03-delta`, `05-pipelines` | partial | draft |

**What is inside**

- [Slides](https://viciuslio.github.io/databricks-academy/en/06-medallion/slides.html) · `slides.en.md`
- [Theory recap](https://viciuslio.github.io/databricks-academy/en/06-medallion/theory.html) · `theory.en.md`
- Lab (bundle): [`lab/`](lab/)
- Sources: [`sources.yml`](sources.yml)

### Italiano

**Missione.** La dashboard del fatturato di Sara cambia nella notte perché ordini annullati, righe cancellate e quantità sbagliate arrivano dai file grezzi. Costruisce bronze, silver e gold per fermarlo.

**Dopo questo modulo sai:**

- Progettare i livelli bronze, silver e gold e dire chi legge ciascuno
- Applicare un change feed con AUTO CDC come SCD Type 1 e Type 2
- Mettere in quarantena le righe sbagliate con le expectation invece di perderle
- Modellare una piccola gold a stella con le materialized view
- Riconoscere gli anti-pattern più comuni del medallion

| Competenze | Badge | Durata | Livello | Prerequisiti | Free Edition | Stato |
|---|---|---|---|---|---|---|
| `medallion`, `auto-cdc`, `scd`, `expectations`, `data-modeling` | 🏅 Maestro del Medallion | 55 min | intermediate | `02-unity-catalog`, `03-delta`, `05-pipelines` | partial | draft |

**Cosa contiene**

- [Slide](https://viciuslio.github.io/databricks-academy/it/06-medallion/slides.html) · `slides.it.md`
- [Ripasso teorico](https://viciuslio.github.io/databricks-academy/it/06-medallion/theory.html) · `theory.it.md`
- Lab (bundle): [`lab/`](lab/)
- Fonti: [`sources.yml`](sources.yml)

<sub>Generated from module.yml by scripts/gen_readmes.py. Edit module.yml, not this file.</sub>
