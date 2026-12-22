# 11 · CI/CD with GitHub Actions: ship bundles while you sleep

> After this module you can validate a bundle on every pull request and deploy it from main to dev and prod with GitHub Actions, authenticating as a service principal without storing a Databricks secret.

### English

**Mission.** Sara still deploys by hand from her laptop, and last Friday she deployed the wrong target. DataDevilAngel wants every change reviewed, tested and shipped by a robot with a limited key.

**After this module you can:**

- Build a GitHub Actions workflow that tests, validates and plans a bundle on every pull request
- Deploy a bundle to dev and prod from main, with the CLI version pinned
- Set up a service principal with OIDC federation and write the subject that matches your repository
- Use GitHub environments to keep secrets and approvals apart per target

| Skills | Badge | Duration | Level | Prerequisites | Free Edition | Status |
|---|---|---|---|---|---|---|
| `ci-cd`, `github-actions`, `service-principals`, `oidc`, `testing` | 🏅 Pipeline Pilot | 55 min | intermediate | `09-dabs-101` | none | verified |

**What is inside**

- [Slides](https://viciuslio.github.io/databricks-academy/en/11-cicd/slides.html) · `slides.en.md`
- [Theory recap](https://viciuslio.github.io/databricks-academy/en/11-cicd/theory.html) · `theory.en.md`
- Lab (bundle): [`lab/`](lab/)
- Sources: [`sources.yml`](sources.yml)

### Italiano

**Missione.** Sara deploya ancora a mano dal portatile e venerdì scorso ha deployato sul target sbagliato. DataDevilAngel vuole che ogni modifica sia rivista, testata e rilasciata da un robot con una chiave limitata.

**Dopo questo modulo sai:**

- Costruire un workflow GitHub Actions che testa, valida e pianifica un bundle a ogni pull request
- Deployare un bundle su dev e prod da main, con la versione della CLI fissata
- Configurare un service principal con federazione OIDC e scrivere il subject giusto per il tuo repository
- Usare gli environment di GitHub per tenere separati secret e approvazioni per ogni target

| Competenze | Badge | Durata | Livello | Prerequisiti | Free Edition | Stato |
|---|---|---|---|---|---|---|
| `ci-cd`, `github-actions`, `service-principals`, `oidc`, `testing` | 🏅 Pilota di Pipeline | 55 min | intermediate | `09-dabs-101` | none | verified |

**Cosa contiene**

- [Slide](https://viciuslio.github.io/databricks-academy/it/11-cicd/slides.html) · `slides.it.md`
- [Ripasso teorico](https://viciuslio.github.io/databricks-academy/it/11-cicd/theory.html) · `theory.it.md`
- Lab (bundle): [`lab/`](lab/)
- Fonti: [`sources.yml`](sources.yml)

<sub>Generated from module.yml by scripts/gen_readmes.py. Edit module.yml, not this file.</sub>
