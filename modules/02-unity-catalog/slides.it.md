<!-- slide title | eyebrow: 02 - Fondamenta -->
# Chi può toccare le <span class="accent">sacre pergamene</span>?

Unity Catalog e governance: chi vede cosa, da dove arriva un dato e come scrivere tutto come codice.

Note: Circa 55 minuti. Solo dati sintetici. Il lab fa il deploy di schema, volume e grant con un bundle, poi protegge una colonna con una mask in SQL. Frase da ripetere: Unity Catalog è il livello di governance integrato in Databricks.

<!-- slide dark | eyebrow: Prologo - Canto 3 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_III -->
<p class="canto-verse">vuolsi così colà dove si puote<br>ciò che si vuole, e più non dimandare</p>

<small>Dante, Inferno III, vv. 95-96</small>

**Rifacimento:** Qui si parte da zero, e chi ne chiede<br>riceve un GRANT; con REVOKE si ritira.<br>Con SHOW GRANTS si sa ciò che si concede.

<small>*In breve: Qui si domanda, a differenza del verso: l’accesso parte da zero, si dà con GRANT, si toglie con REVOKE, si legge con SHOW GRANTS.*</small>

Prima materia: Unity Catalog e governance.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## La missione di Sara

<p class="mission">DataDevilAngel è cresciuta. Gli analisti tengono copie private della tabella degli ordini "per sicurezza", nessuno sa chi può leggere le email dei clienti e un auditor chiede da dove arriva il fatturato del mese. Sara deve sistemare tutto prima di venerdì.</p>

<div class="joke" markdown="1">
Gigi, lo script antichissimo, non ha mai sentito parlare di minimo privilegio. E nemmeno di venerdì.
</div>

Note: Racconta una storia. La documentazione descrive Unity Catalog come il livello di governance unificato per dati e AI integrato in Databricks. Chiedi: oggi come rispondereste all'auditor?

<!-- slide light | eyebrow: 02 - Modello | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## Ogni palla di impasto ha un indirizzo

`catalog.schema.oggetto` è l'indirizzo di tutto.

<div class="flow" markdown="1">
<span class="step">Metastore</span><span class="arrow">→</span><span class="step">Catalog</span><span class="arrow">→</span><span class="step">Schema</span><span class="arrow">→</span><span class="step gold">Tabella · View · Volume · Funzione · Modello</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🗂️ Catalog
Contenitore di primo livello.
</div>
<div class="card" markdown="1">
#### 📁 Schema
Raggruppa tabelle, view, volume, funzioni, modelli.
</div>
<div class="card" markdown="1">
#### 🔑 Livello metastore
Storage credential, external location, connection, share.
</div>
</div>

Note: La documentazione elenca tabelle, view, metric view, volumi, funzioni, modelli e servizi nel namespace a tre livelli. L'overview ha un'immagine della gerarchia ma non l'elenco in testo; la reference dei privilegi lo dà in testo. Non dire "un metastore per regione": le pagine lette non lo dicono.

<!-- slide light | eyebrow: 03 - Modello | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/, https://docs.databricks.com/aws/en/tables/managed, https://docs.databricks.com/aws/en/tables/external -->
## Managed o external?

| | Managed | External |
|---|---|---|
| Chi gestisce i file | Unity Catalog | Tu, nello storage cloud |
| `DROP TABLE` | File cancellati dopo il periodo di recupero | Via i metadati, i file restano |
| Consiglio della doc | Default e raccomandato | Per formati particolari o lettori esterni |

- Le tabelle managed sono recuperabili per 7 giorni dopo il drop per default (`UNDROP TABLE`).
- Per una tabella external serve una `LOCATION` dentro una external location registrata.

Note: Citazioni dalla doc: le tabelle managed sono "il tipo di tabella predefinito e raccomandato"; per le external, Unity Catalog non cancella i file sottostanti. La configurazione del periodo di recupero (ALTER CATALOG ... RETAIN DROPPED) è in Public Preview: citala solo come "esiste, guarda la doc".

<!-- slide light | eyebrow: 04 - Modello | src: https://docs.databricks.com/aws/en/volumes/ -->
## Volume: file governati

Le tabelle sono per le righe. I **volume** sono per i file: immagini, audio, video, PDF, librerie.

```text
/Volumes/<catalog>/<schema>/<volume>/<path>/<file-name>
```

- Volume managed: lo storage lo gestisce Unity Catalog, recupero di 7 giorni per default alla cancellazione.
- Volume external: registrato su un path esistente; i dati restano quando elimini il volume.
- I file di un volume non si possono registrare come tabella.

Note: La doc consiglia i volume managed come scelta predefinita per i carichi Databricks; gli external servono per governare storage esistente o file condivisi con sistemi esterni. Serve uno SQL warehouse o un cluster con Databricks Runtime 13.3 LTS o superiore.

<!-- slide light | eyebrow: 05 - Accessi | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ -->
## Si parte da zero (niente fette gratis)

<div class="flow" markdown="1">
<span class="step">USE CATALOG</span><span class="arrow">→</span><span class="step">USE SCHEMA</span><span class="arrow">→</span><span class="step gold">SELECT</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🚪 Zero di default
I nuovi utenti non hanno accesso ai dati del metastore.
</div>
<div class="card" markdown="1">
#### 👑 Owner
Ogni oggetto ha un owner con tutti i privilegi su di esso.
</div>
<div class="card" markdown="1">
#### ⬇️ Ereditarietà
I grant su catalog o schema scendono sugli oggetti presenti e futuri.
</div>
</div>

<div class="callout tip" markdown="1">
`USE CATALOG` da solo non mostra niente: permette solo di raggiungere ciò che c'è dentro.
</div>

Note: Dettagli: la pagina dei privilegi dice che USE CATALOG serve per interagire con qualsiasi oggetto di un catalog; SELECT e MODIFY richiedono USE CATALOG e USE SCHEMA (MODIFY richiede anche SELECT). L'ereditarietà è nella reference dei privilegi.

<!-- slide light | eyebrow: 06 - Accessi | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges -->
## GRANT, REVOKE, SHOW GRANTS

```sql
GRANT USE CATALOG ON CATALOG main TO `finance-team`;
GRANT USE SCHEMA  ON SCHEMA  main.default TO `finance-team`;
GRANT CREATE TABLE ON SCHEMA main.default TO `finance-team`;

REVOKE CREATE TABLE ON SCHEMA main.default FROM `finance-team`;

SHOW GRANTS ON SCHEMA main.default;
```

- Principal: utenti, service principal, gruppi. I nomi con caratteri speciali vogliono i backtick.
- Volume: `READ VOLUME` e `WRITE VOLUME`. Tabelle: `SELECT`, `MODIFY`.

Note: Le prime quattro istruzioni sono gli esempi della doc. Tutti gli esempi della doc danno i permessi a un gruppo. Il consiglio "gruppi, non persone" è una nostra abitudine, non una regola documentata: dillo.

<!-- slide light | eyebrow: 07 - Accessi | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ -->
## Ownership

```sql
DESCRIBE TABLE EXTENDED main.sales.orders;   -- mostra l'owner
ALTER TABLE main.sales.orders OWNER TO `accounting`;
```

- Chi può dare permessi: l'owner, l'owner del catalog o dello schema che lo contiene, chi ha `MANAGE`, un metastore admin.
- `MANAGE` permette di gestire i privilegi, trasferire l'ownership, rinominare ed eliminare.
- Materialized view e streaming table create da una pipeline: cambia l'utente run-as della pipeline.

Note: Gli esempi di ownership vengono dalla doc. Consiglio pratico nostro: assegna gli oggetti condivisi a un gruppo, così chi lascia il team non lascia oggetti orfani.

<!-- slide dark | eyebrow: 08 - Controllo fine | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply -->
## Row filter e column mask

Stessa tabella, viste diverse.

- **Row filter:** una funzione SQL che restituisce true o false per riga. Uno per tabella.
- **Column mask:** una funzione SQL che restituisce il valore vero o uno mascherato. Una per colonna.
- Le imposta il table owner (oppure chi ha `MANAGE` più `SELECT`).

```sql
ALTER TABLE sales SET ROW FILTER us_filter ON (region);
ALTER TABLE users ALTER COLUMN ssn SET MASK ssn_mask;
```

Note: Le istruzioni sono gli esempi della doc. Limiti da citare: niente filter o mask sulle view; il compute richiede uno SQL warehouse o standard access mode su DBR 12.2 LTS o superiore (dedicated access mode: 15.4 LTS o superiore). Per l'elenco completo vedi la pagina.

<!-- slide light | eyebrow: 09 - Controllo fine | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply -->
## Una mask in tre righe

```sql
CREATE FUNCTION email_mask(email STRING)
RETURN CASE WHEN is_account_group_member('pii_readers')
            THEN email ELSE '***@***' END;

ALTER TABLE customers ALTER COLUMN email SET MASK email_mask;
```

<div class="callout warn" markdown="1">
Prima si toglie, poi si elimina: esegui `ALTER TABLE ... DROP MASK` **prima** di `DROP FUNCTION`, altrimenti la tabella può diventare inaccessibile (lo avverte la doc).
</div>

Note: L'esempio della doc usa is_account_group_member in questa forma CASE (il loro gruppo è HumanResourceDept e il valore è un SSN finto). La nostra email_mask è lo stesso schema. Le UDF Python vanno incapsulate in una UDF SQL.

<!-- slide light | eyebrow: 10 - Controllo fine | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/, https://docs.databricks.com/aws/en/database-objects/tags -->
## Tag e il passo dopo: ABAC

```sql
ALTER TABLE customers ALTER COLUMN email SET TAGS ('pii' = 'email');
```

- I tag sono etichette chiave-valore. I **governed tag** sono a livello account, con i valori ammessi decisi da una tag policy.
- Doc: per mascherare in modo coerente su molte tabelle, usa le **policy ABAC** sui governed tag invece delle mask per tabella.
- Parti di ABAC sono Beta (attributi di identità e di contesto, policy DENY). Controlla la pagina prima di promettere.

Note: Limiti dei tag: 50 per oggetto, 256 caratteri per chiave o valore (non impararli a memoria, rimanda alla doc). Per taggare serve essere owner oppure APPLY TAG più USE SCHEMA e USE CATALOG. L'esempio della doc per colonna è ALTER TABLE ... ALTER COLUMN ... SET TAGS.

<!-- slide light | eyebrow: 11 - Lineage | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage -->
## Lineage: gratis, automatico, a livello di colonna

- Catturato in automatico per le query eseguite su Databricks, fino alla colonna.
- Dove guardare: Catalog Explorer, apri la tabella, scheda **Lineage**, lineage graph.
- Serve almeno `BROWSE` sul catalog padre.
- Via codice: `system.access.table_lineage` e `system.access.column_lineage`.

Limiti: niente prima del 1 settembre 2024; gli oggetti rinominati perdono il lineage; con le UDF c'è solo il lineage a livello di tabella.

Note: È la risposta all'auditor dell'hook. Retention: il lineage in Catalog Explorer resta per sempre per i dati catturati dopo il 1 settembre 2024; le system table tengono 395 giorni per default.

<!-- slide dark | eyebrow: 12 - Pratica | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Governance come codice

```yaml
resources:
  schemas:
    lab:
      catalog_name: ${var.catalog}
      name: ${var.schema_name}
      grants:
        - principal: ${var.reader_group}
          privileges: [USE_SCHEMA, SELECT]
  volumes:
    landing:
      catalog_name: ${var.catalog}
      schema_name: ${resources.schemas.lab.name}
      name: landing
      volume_type: MANAGED
```

Note: Doc: i grant stanno dentro ogni risorsa (un mapping grants al livello più alto non è supportato). L'owner dello schema è sempre l'utente che fa il deploy. La doc dice che i volume non hanno il prefisso in development mode; non dice cosa succede ai nomi degli schemi, quindi il lab imposta il nome dello schema per target con una variabile. Le grafie dei privilegi (USE_SCHEMA) vengono dal JSON schema della CLI; la doc elenca solo valori d'esempio, quindi controlla.

<!-- slide dark | eyebrow: 13 - Guardalo accadere | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply -->
## Guardalo accadere

<div class="flow" markdown="1">
<span class="step">validate</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step">SHOW GRANTS</span><span class="arrow">→</span><span class="step gold">SET MASK</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev --profile <your-profile>

*Validation OK!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
SELECT email FROM customers;

*\*\*\*@\*\*\**  (non sei in pii_readers)
</div>
{: .fragment }

Note: I passi completi con output atteso sono in lab/README.md. Gli output qui sono attesi dalla doc, non copiati da un'esecuzione. Free Edition: la doc non dice se CLI, bundle, mask e grant funzionano; prova e riferisci.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply, https://docs.databricks.com/aws/en/tables/external -->
## Dove Sara si è scottata

- **`SELECT` senza `USE SCHEMA`.** L'utente non riesce comunque a leggere.
- **Eliminare prima la funzione.** Prima la mask, poi la funzione.
- **Drop di una tabella external.** Via i metadati, i file restano.
- **Grant a persone, non a gruppi.** Ogni riorganizzazione diventa una pulizia.
- **Mask su una view.** Non supportato: mask e filter sono per le tabelle.
- **Tipi della mask.** Il parametro della funzione deve combaciare col tipo della colonna.

<div class="joke" markdown="1">
Lezione imparata: una mask che non riesci a togliere è solo una benda molto costosa.
</div>

Note: Ogni punto è un comportamento documentato, tranne il consiglio sui gruppi (nostra abitudine). Sul tipo: con ANSI mode spento i valori non convertibili diventano NULL in silenzio. La doc non consiglia un'impostazione: avverte solo del NULL silenzioso.

<!-- slide dark | eyebrow: 15 - Riepilogo | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## Riepilogo

- `catalog.schema.oggetto`; i file stanno nei volume.
- Managed per default; external quando serve.
- Si parte da zero accessi: prima `USE`, poi il privilegio; owner e `MANAGE` delegano.
- Mask e filter proteggono righe e colonne; ABAC le fa scalare.
- Il lineage è automatico. Schemi, volume e grant stanno in un bundle.

Note: Prossimo modulo: 03 (Delta). Chiedi a ognuno quale delle sue tabelle dovrebbe avere una mask.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/tables/external, https://docs.databricks.com/aws/en/volumes/ -->
## Mini quiz

1. Quali tre privilegi servono per leggere una tabella?
2. Elimini una tabella external. Che fine fanno i file?
3. Qual è il formato del path di un file in un volume?
4. In che ordine togli una mask e la sua funzione?

Note: Risposte. 1) USE CATALOG, USE SCHEMA, SELECT. 2) Restano nello storage cloud. 3) /Volumes/<catalog>/<schema>/<volume>/<path>/<file-name>. 4) Prima DROP MASK sulla tabella, poi DROP FUNCTION.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Guardiano della Governance
- Sai spiegare il modello metastore, catalog, schema, tabella e volume.
- Sai dare accessi con il minimo privilegio e leggere chi possiede cosa.
- Sai definire schema, volume e grant come risorse di un bundle.
- Sai proteggere una colonna con una mask e seguire il lineage.
- Dopo: il lab, la teoria, poi il modulo 03 (Delta).
</div>
