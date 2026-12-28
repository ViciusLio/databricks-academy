<!-- slide title | eyebrow: 16 - Operare -->
# La <span class="accent">mappa della fiducia</span>

Governance e qualità dei dati in Unity Catalog: etichettare, proteggere, certificare, controllare, tracciare. Il modulo che completa il modulo 02.

Note: Circa 55 minuti. Prerequisiti: Unity Catalog (02) e pipeline (05). Solo dati sintetici. I fatti sono stati letti dai docs live il 2026-12-28; diverse funzioni hanno etichette Beta o Preview e le ripetiamo sulle slide. Il lab è scritto dai docs e NON è stato eseguito su un workspace.

<!-- slide dark | eyebrow: Il Ritorno - Canto 7 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_IV -->
## Canto 7: il maestro di color che sanno

<p class="mission">Poi ch’innalzai un poco più le ciglia,<br>vidi ’l maestro di color che sanno<br>seder tra filosofica famiglia.</p>

*Dante, Inferno, canto IV, versi 130-132.*

<div class="joke" markdown="1">
**Rifacimento:** Il maestro dei tag l'elenco ha dato,<br>e solo chi ha ASSIGN lo può attaccare;<br>certified è un valore guadagnato.

*In breve: La policy del tag governato fissa i valori ammessi, solo chi ha ASSIGN può attaccarlo, e certified è un valore che ci si guadagna.*
</div>

Stadio: **rubedo**, il rossore. Nella tradizione, l'Opera è compiuta quando dura. Qui: una fiducia che non dipende dalla memoria di Sara.

Note: 20 secondi. Il verso è stato copiato da it.wikisource.org (Inferno IV, versi 130-132, letto il 2026-12-28). Il rifacimento è nostro e ripete solo ciò che dicono le slide con fonte: un governed tag ha una policy con i valori ammessi, per attaccarlo serve ASSIGN, certified è un valore di un tag di sistema.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## La missione di Sara

<p class="mission">DataDevilAngel ha ormai centinaia di tabelle. Le mask che Sara ha scritto una tabella alla volta sono già in ritardo. Nessuno sa dire quale tabella ordini sia quella affidabile. Un caricamento in ritardo ha rotto una dashboard senza far rumore. E il rename di una colonna sta per colpire persone che Sara non ha mai incontrato.</p>

<div class="flow" markdown="1">
<span class="step">etichetta</span><span class="arrow">→</span><span class="step">proteggi</span><span class="arrow">→</span><span class="step">certifica</span><span class="arrow">→</span><span class="step">controlla</span><span class="arrow">→</span><span class="step gold">traccia</span>
</div>

<div class="joke" markdown="1">
Anche Gigi, lo script legacy, certifica i dati: scrive "final_v7_VERO.csv" e incrocia le dita.
</div>

Note: Lo scenario è inventato. Il modulo 02 ha dato a Sara grant, una mask e il lineage. Questo modulo serve a farlo per centinaia di tabelle, senza che una persona ricordi ognuna.

<!-- slide light | eyebrow: 02 - La mappa | src: https://docs.databricks.com/aws/en/tables/constraints, https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage -->
## Una mappa, cinque tipi di controllo

| Domanda | Controllo | Dove lo trovi |
|---|---|---|
| Può entrare una riga sbagliata? | Constraint Delta (`NOT NULL`, `CHECK`) | Modulo 03, qui nel lab |
| La pipeline l'ha scartata o segnalata? | Expectation di pipeline (warn, drop, fail) | Modulo 05 |
| La tabella è fresca e completa? | Anomaly detection, data profiling | **Questo modulo** |
| Chi la vede, ed è affidabile? | Tag, ABAC, certificazione | **Questo modulo** (+ 02) |
| Chi l'ha cambiata, chi è colpito da una modifica? | Tabelle di audit, lineage, impact analysis | Modulo 12 e **questo modulo** |
| Gli altri possono averla in sicurezza? | Share di dati certified | Modulo 15 |

<div class="callout tip" markdown="1">
La mappa è **una nostra pratica**, non una pagina dei docs. Ogni riga collega una funzione documentata.
</div>

Note: Il raggruppamento in cinque domande è nostro, serve a insegnare. Constraint: NOT NULL e CHECK sono applicati, una violazione fa fallire la scrittura; primary key, foreign key e unique sono solo informativi. Expectation: warn è il default, drop e fail le altre azioni. Anomaly detection e data profiling sono le due capacità del Data quality monitoring. Controlla le pagine per le etichette attuali.

<!-- slide light | eyebrow: 03 - Tag | src: https://docs.databricks.com/aws/en/database-objects/tags, https://docs.databricks.com/aws/en/admin/governed-tags/ -->
## Due tipi di tag

| | Tag semplice (nome nostro) | Governed tag |
|---|---|---|
| Definito da | chi lo applica | una **tag policy** a livello account |
| Valori | quelli che vuoi, entro i limiti | solo i valori ammessi, se la policy li elenca |
| Per assegnarlo | owner, o `APPLY TAG` + `USE SCHEMA` + `USE CATALOG` | lo stesso **più `ASSIGN`** sul tag |
| Usato da ABAC | no | **sì** |

- Limiti nella pagina dei tag: 50 tag per oggetto, 256 caratteri per chiave e valore.
- Governed tag: 1.000 per account, 500 valori ammessi ciascuno.

<div class="joke" markdown="1">
Un tag semplice è un post-it. Un governed tag è un post-it con la firma.
</div>

Note: I docs chiamano il secondo tipo governed tag, "tag a livello account con regole imposte"; "semplice" o "free-form" è parola nostra. Le due pagine elencano caratteri vietati diversi, quindi non dare un elenco unico: manda a leggerle entrambe. I numeri sono quelli dei docs al 2026-12-28.

<!-- slide light | eyebrow: 04 - Tag | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags, https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions, https://docs.databricks.com/aws/en/database-objects/tags -->
## Crea un governed tag e usalo

```sql
CREATE GOVERNED TAG pii
  DESCRIPTION 'What kind of personal data a column holds'
  VALUES ('ssn', 'ccn', 'dob');

ALTER TABLE abac.customers.profiles
  ALTER COLUMN SSN SET TAGS ('pii' = 'ssn');
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏛️ CREATE
Crea governed tag. Gli account admin lo hanno di default.
</div>
<div class="card" markdown="1">
#### 🛠️ MANAGE
Modifica, elimina e dà permessi. Chi crea un tag ottiene MANAGE sui propri.
</div>
<div class="card" markdown="1">
#### ✍️ ASSIGN
Attacca il tag agli oggetti.
</div>
</div>

Note: Le due istruzioni sono esempi dei docs (la prima è il terzo esempio della pagina dei governed tag, la seconda l'esempio colonna della pagina dei tag). I governed tag non sono una risorsa del bundle (abbiamo controllato l'elenco), quindi il lab li esegue in SQL. I cambi di permesso sui tag possono impiegare 30 secondi o più a propagarsi.

<!-- slide dark | eyebrow: 05 - Proteggi | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/ -->
## Mask per tabella, o una sola policy?

| | Modulo 02: mask di tabella | Policy ABAC |
|---|---|---|
| Cosa scrivi | `ALTER ... SET MASK` per ogni colonna | un solo `CREATE POLICY` |
| Portata | quella colonna | ogni colonna taggata sotto catalog o schema |
| Tabella nuova con colonna taggata | mascherata solo se qualcuno si ricorda | già coperta dalla policy |
| Sulle view | non supportato | supportato (DBR 19+, non le metric view) |
| Verdetto dei docs | funziona, "più difficile da scalare e mantenere" | "l'approccio consigliato" per molte tabelle |

<div class="callout warn" markdown="1">
Non tutto in ABAC è definitivo: le policy DENY, le policy a livello metastore e gli identity attributes sono etichettati **Beta** nei docs.
</div>

Note: Le citazioni sono dalla pagina filters-and-masks. Limiti delle tabelle da ripetere: una mask per colonna, niente time travel, niente clone. La pagina overview di ABAC non ha un'etichetta di pagina; le etichette Beta sono per singola funzione. Le release notes citano altri annunci GA (lettura riassunta, non verificata): controlla la pagina prima di dire "GA" in aula.

<!-- slide light | eyebrow: 06 - Proteggi | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts -->
## Una policy, ogni colonna taggata

```sql
CREATE POLICY mask_pii
ON SCHEMA main.gov_lab_dev
COLUMN MASK mask_text
TO `account users` EXCEPT `pii_readers`
FOR TABLES
MATCH COLUMNS has_tag_value('pii', 'email') AS em
ON COLUMN em;
```

- La policy copre l'oggetto **e tutto ciò che c'è sotto**. I docs consigliano di attaccarla in alto, di solito al catalog.
- Per crearla: `MANAGE` o ownership dove si attacca, più `EXECUTE` sulla funzione.
- Serve serverless, o compute standard con DBR 16.4+ (dedicated: vedi i docs).

Note: Forma adattata dall'esempio mask_ssn dei docs (la loro policy sta su prod.customers e usa USING COLUMNS (4)). La nostra è lo stesso schema con una funzione mask costante; non è stata eseguita. L'avvertimento dei docs: il tagging è un confine di sicurezza, perché chi può attaccare un tag decide cosa prende una policy. Inoltre: se due policy danno filtri in conflitto a un utente, l'accesso è bloccato con un errore.

<!-- slide light | eyebrow: 07 - Chi può | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference, https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions -->
## Chi può fare cosa

| Azione | Chi, come lo dicono i docs |
|---|---|
| Dare privilegi su un oggetto | owner; owner del catalog o dello schema; `MANAGE`; metastore admin |
| Creare un governed tag | `CREATE` a livello account (admin account e workspace di default) |
| Attaccare un governed tag | `ASSIGN` sul tag **e** `APPLY TAG` sull'oggetto |
| Creare una policy ABAC | `MANAGE` o ownership dove si attacca, più `EXECUTE` sulla funzione |
| Segnare certified o deprecated | `ASSIGN` su `system.certification_status`, più `APPLY TAG` |
| Commentare tabella o colonna | owner, o `MODIFY` + `SELECT` (view: solo owner) |

<div class="callout tip" markdown="1">
`MANAGE` non è "tutti i privilegi": i docs dicono che `ALL PRIVILEGES` non lo include.
</div>

Note: Ogni cella viene dalle pagine collegate. Il trasferimento di ownership ha regole sue (per view, funzioni e modelli verso altri solo il metastore admin): vedi la pagina manage-privileges. Il consiglio di dare questi diritti a gruppi e non a persone è un'abitudine nostra, non una regola dei docs.

<!-- slide dark | eyebrow: 08 - Controlla | src: https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/, https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/ -->
## Data quality monitoring: due capacità

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ⏱️ Anomaly detection
Controlla **tutte le tabelle di uno schema** per freschezza e completezza. I risultati vanno in `system.data_quality_monitoring.table_results`. Serve `MANAGE` sullo schema o sul catalog.
</div>
<div class="card" markdown="1">
#### 📊 Data profiling
Statistiche e drift di **una tabella** nel tempo: due tabelle di metriche e una dashboard. Profilo snapshot, time series o inference.
</div>
</div>

- Entrambi girano su compute serverless, fatturati come DBU serverless (`DATA_QUALITY_MONITORING`). Prezzi: vedi i docs.
- Il data profiling "era noto come" Lakehouse Monitoring: rinominato, non sostituito.
- Parti Beta dell'anomaly detection: percent null, completeness slicing, incidenti risolti di recente.

Note: La pagina overview nomina le due capacità e il rename. La vecchia API quality_monitors è chiamata deprecata nella pagina API, e i docs dei bundle elencano sia quality_monitors sia data_quality_monitors senza dire quale sostituisce quale. L'anomaly detection esclude view e foreign table.

<!-- slide light | eyebrow: 09 - Fiducia | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data, https://docs.databricks.com/aws/en/comments/, https://docs.databricks.com/aws/en/search/ -->
## Certified, deprecated, trovabile

```sql
SET TAG ON TABLE main.sales.transactions `system.certification_status` = `certified`;
```

- Un system governed tag con due valori: `certified` e `deprecated`. Segno di spunta o icona di divieto nel workspace.
- Ricerca: `certificationStatus:certified`. Gli aggiornamenti possono richiedere qualche minuto.
- Anche i commenti su tabelle e colonne alimentano la ricerca. Chi ha `BROWSE` li legge.

<div class="callout warn" markdown="1">
Salvare un commento esegue un `ALTER`: su una tabella trafficata può disturbare pipeline e job.
</div>

Note: L'istruzione è l'esempio dei docs. Quali tabelle meritino "certified" è una decisione del team, non una regola dei docs: scrivila (pratica nostra). Il vecchio percorso discover/certified-deprecated oggi dà 404; la pagina sta sotto data-governance/unity-catalog. L'automazione della certificazione è etichettata beta.

<!-- slide light | eyebrow: 10 - Traccia | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage, https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis -->
## Lineage, poi impact analysis

<div class="flow" markdown="1">
<span class="step">customers</span><span class="arrow">→</span><span class="step">customers_by_country</span><span class="arrow">→</span><span class="step">dashboard</span><span class="arrow">→</span><span class="step gold">chi è colpito?</span>
</div>

- Il lineage è automatico, fino alla colonna. Guardalo in Catalog Explorer, tab **Lineage**; serve `BROWSE` sul catalog padre.
- **Impact analysis** elenca gli asset a valle con livello di impatto e owner. È **Beta**: un account admin deve attivarla dalla pagina Previews.
- Limiti: tabelle e colonne, fino a 1.000 asset a valle, risultati approssimati.

Note: Retention e limiti del lineage sono nel modulo 02. L'impact analysis mostra prima gli asset certified (docs). Di' chiaro che è Beta e approssimata.

<!-- slide dark | eyebrow: 11 - Hands-on | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Governance come codice: cosa fa il bundle

<div class="flow" markdown="1">
<span class="step">schema + grant</span><span class="arrow">→</span><span class="step">monitor (opzionale)</span><span class="arrow">→</span><span class="step gold">file SQL: tag, policy, certifica</span>
</div>

```yaml
resources:
  data_quality_monitors:
    lab_anomaly:
      object_type: schema
      object_id: ${resources.schemas.lab.schema_id}
```

- `data_quality_monitors`: solo direct engine, CLI 1.24.0 o più recente.
- Nessuna chiave del bundle per governed tag, policy ABAC, mask o certificazione (controllato il 2026-12-28): restano SQL.

Note: Lo YAML è la forma dei docs per un monitor di schema, accorciata. Nel lab sta in un file opzionale perché la CLI dell'autore era più vecchia della 1.24.0 e non poteva validarlo. Le affermazioni di assenza dipendono dal tempo: riapri la pagina delle risorse.

<!-- slide dark | eyebrow: 12 - Guardalo accadere | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies -->
## Guardalo accadere

<div class="flow" markdown="1">
<span class="step">deploy</span><span class="arrow">→</span><span class="step">tag</span><span class="arrow">→</span><span class="step">CREATE POLICY</span><span class="arrow">→</span><span class="step gold">SELECT</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
SELECT customer_id, email FROM customers;

*1  \*\*\*   (non sei in pii_readers)*
</div>
{: .fragment }

Note: Output atteso scritto dai docs, non incollato da un'esecuzione: il lab non è stato eseguito. Una seconda tabella con una colonna taggata viene mascherata senza nuove istruzioni: è questo il punto.

<!-- slide light | eyebrow: 13 - Trappole | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements, https://docs.databricks.com/aws/en/database-objects/tags -->
## Dove Sara si è scottata

- **Ha eliminato un governed tag usato da una policy.** Le query nell'ambito della policy falliscono. Prima elimina la policy.
- **Ha usato un tag semplice in una policy ABAC.** ABAC usa governed tag, non tag non governati.
- **Ha taggato la tabella e si aspettava le colonne.** I tag non si ereditano fino al livello colonna.
- **Due policy, una colonna.** Mask in conflitto per lo stesso utente bloccano l'accesso con un errore.
- **Ha clonato una tabella protetta.** I clone deep e shallow non sono supportati con policy ABAC.
- **Ha letto "Beta" come "pronto".** Controlla l'etichetta della funzione esatta.

<div class="joke" markdown="1">
Il diavolo sta nei dettagli. L'angelo sta nella tabella dei permessi.
</div>

Note: Ogni punto è un comportamento documentato; solo la battuta finale è nostra.

<!-- slide light | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions, https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/tables/constraints -->
## Mini quiz

1. Quale permesso serve, oltre a `APPLY TAG`, per attaccare un governed tag?
2. Nomina le due capacità del data quality monitoring.
3. Come si chiamava prima il data profiling?
4. Quali constraint Delta sono applicati?
5. Cosa deve fare un account admin prima che tu possa usare l'impact analysis?

<div class="callout tip" markdown="1">
Le risposte nella slide dopo. Prima prova.
</div>

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions, https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/tables/constraints, https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis -->
## Risposte del quiz

1. `ASSIGN` sul governed tag.
2. Anomaly detection e data profiling.
3. Lakehouse Monitoring.
4. `NOT NULL` e `CHECK`.
5. Attivare Impact Analysis dalla pagina Previews della console account (è Beta).

Note: La domanda 5 dipende dal tempo: se la funzione cambia etichetta, dillo.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Cartografo della Fiducia
- Sai distinguere i tag semplici dai governed tag e dire chi li può assegnare.
- Sai proteggere ogni colonna taggata con una sola policy ABAC.
- Sai certificare una tabella, attivare il monitoring e tracciare chi tocca una modifica.
- Sai collocare ogni controllo sulla mappa dell'Academy.
- Prossimo: il lab, la pagina di teoria, poi il capstone.
</div>
