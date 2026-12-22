# Ripasso di teoria: sicurezza e costi

Costi e sicurezza condividono un'idea: decidere prima chi può creare cosa, mettere un'etichetta e conservare le ricevute. Ogni affermazione ha il link alla pagina ufficiale da cui viene. Verificato il 2026-12-22. Rivista in modo indipendente il 2026-12-22; il lab non è stato eseguito. Qui non ci sono prezzi, tariffe DBU o quote: cercali nella docs e nel tuo contratto.

## Concetti chiave

- **Strumenti di costo.** La docs elenca: pagina Cost di Governance Hub (Beta), system table, tag, serverless usage policy (Preview), rate limit serverless (Beta, "non impongono un tetto rigido"), budget, usage dashboard, compute policy. [Cost management tools](https://docs.databricks.com/aws/en/admin/usage/)
- **Serverless vs classic.** Serverless è gestito da Databricks ed è disponibile di default nella maggior parte dei workspace. Per job e pipeline la docs lo consiglia per la maggior parte dei carichi automatici; il jobs compute classic è per job non SQL che richiedono impostazioni assenti in serverless; all-purpose per job automatici: "Generally avoid". [Serverless](https://docs.databricks.com/aws/en/compute/serverless/) · [Scelta del compute](https://docs.databricks.com/aws/en/compute/choose-compute) · [Limitazioni](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Compute policy.** Permettono ai workspace admin di controllare chi può creare compute e con quali configurazioni. Le policy classic coprono all-purpose e jobs compute; le serverless compute policy sono in Private Preview. I non admin devono ricevere una policy; "Max compute resources per user" non termina proattivamente le risorse. [Compute policies](https://docs.databricks.com/aws/en/admin/compute-policies/) · [Crea e gestisci](https://docs.databricks.com/aws/en/admin/clusters/policies)
- **Regole di policy.** Tipi: `fixed` (con `hidden` opzionale), `forbidden`, `allowlist`, `blocklist`, `regex`, `range`, `unlimited`; `defaultValue` per i tipi limitanti; le regole sui tag usano `custom_tags.<nome-tag>`. [Policy reference](https://docs.databricks.com/aws/en/admin/clusters/policy-definition)
- **Policy come risorsa di bundle.** `cluster_policies` (CLI 1.14.0+, solo direct deployment engine) con `definition`, `name`, `max_clusters_per_user`, `permissions` (`CAN_USE`), `policy_family_id` e altro. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Tag.** Tag di default e custom; i custom si propagano all'uso; caratteri ammessi: lettere, numeri e `+ - = . , _ : @`; le compute policy li impongono sul compute classic. [Tag](https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags)
- **Serverless usage policy** (Public Preview). Tag applicati all'uso serverless degli utenti assegnati; si propagano a `custom_tags` in `system.billing.usage`; non taggano il compute classic. [Usage policy](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
- **Budget.** Monitorano l'uso; li creano gli account admin; fino a quattro soglie mensili con email; ignorano crediti e sconti; "Block usage" solo per budget Unity Gateway. [Budget](https://docs.databricks.com/aws/en/admin/account-settings/budgets)
- **Tabelle di billing.** `system.billing.usage` ha `custom_tags`, `usage_quantity`, `usage_metadata` (id di job, pipeline, warehouse, cluster), `identity_metadata`, `record_type`. In genere disponibile entro 12 ore. Le correzioni aggiungono righe RETRACTION e RESTATEMENT. [Tabella billing](https://docs.databricks.com/aws/en/admin/system-tables/billing) · [System tables](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Secret.** Workspace secret scope o secret in Unity Catalog. I permessi sono per scope; i nomi degli scope sono visibili a tutti nel workspace; la redaction è un tentativo, non una prevenzione completa. [Secrets](https://docs.databricks.com/aws/en/security/secrets/) · [Workspace scopes](https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes)
- **Service principal e run_as.** Un service principal è un'identità per l'automazione. `run_as` separa l'identità di deploy da quella di esecuzione. [Service principals](https://docs.databricks.com/aws/en/admin/users-groups/service-principals) · [Run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as)
- **Permessi nei bundle.** Livello alto `CAN_VIEW`, `CAN_MANAGE`, `CAN_RUN`; il livello risorsa prevale su quello alto. [Permessi](https://docs.databricks.com/aws/en/dev-tools/bundles/permissions)

## Buone pratiche

- **Una policy per team.** Dai a ogni team un gruppo e una policy; rendi il tag di costo una regola della policy, così non si dimentica. [Tag](https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags)
- **Serverless per i job automatici, salvo limitazioni documentate che lo impediscono.** Leggi la pagina delle limitazioni prima di spostare. [Scelta del compute](https://docs.databricks.com/aws/en/compute/choose-compute)
- **Tagga tutto ciò che spende.** Compute classic: custom tag. Serverless: usage policy (Preview). [Usage policy](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
- **Interroga le ricevute, non tirare a indovinare.** Usa `SUM(usage_quantity)` con `HAVING SUM(usage_quantity) != 0` così le righe di correzione si annullano. [Tabella billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- **Prod come service principal.** La docs lo definisce il modo più sicuro per i workflow di produzione e dice che impostare identità di esecuzione per staging e produzione è best practice. [Run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as)
- **Le credenziali stanno nei secret, mai nello YAML o nei notebook.** E usa OAuth invece dei personal access token, come raccomanda la docs. [Autenticazione](https://docs.databricks.com/aws/en/security/auth/)
- **Minimo privilegio (consiglio nostro, non citazione della docs).** Assegna ai gruppi, limita i grant al catalog e allo schema che servono al job. Gli esempi della docs assegnano a gruppi. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)

## Trappole

- Un budget non è un tetto; nemmeno i rate limit serverless lo sono. [Budget](https://docs.databricks.com/aws/en/admin/account-settings/budgets) · [Cost tools](https://docs.databricks.com/aws/en/admin/usage/)
- Sommare `usage_quantity` senza il filtro sugli zeri conta le correzioni due volte. [Tabella billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- Le modifiche a una usage policy valgono solo per l'uso che parte dopo l'aggiornamento, e gli asset esistenti non vengono assegnati in automatico. [Usage policy](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
- Un custom tag con la chiave di un tag di default prende il prefisso `x_`; un tag in conflitto aggiunto da una policy fa fallire cluster o pool. [Tag](https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags)
- I permessi sui secret sono per scope, e i valori restituiti da REST API e CLI non sono oscurati. [Secrets](https://docs.databricks.com/aws/en/security/secrets/)
- I secret in Spark config o variabili d'ambiente (Public Preview) non sono oscurati negli stdout e stderr del driver. [Secret nella Spark config](https://docs.databricks.com/aws/en/security/secrets/secrets-spark-conf-env-var)
- Il `run_as` di primo livello e dei target non accetta gruppi (il `run_as` del singolo job può accettare `group_name`); per eseguire come service principal serve il ruolo Service Principal User, e il ruolo manager non lo eredita. [Run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as) · [Service principals](https://docs.databricks.com/aws/en/admin/users-groups/service-principals)
- Free Edition: la docs non cita policy, budget, usage policy, system table, service principal o secret, e non c'è account console (UNVERIFIED per questo lab). [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 domande, risposte in fondo)

1. Quale tipo di carico la docs sconsiglia di far girare su all-purpose compute?
2. Cita due cose che una regola di compute policy può fare a un attributo.
3. Hai sommato `usage_quantity` e dopo una correzione il totale sembra raddoppiato. Cosa hai dimenticato?
4. A quale tipo di compute una serverless usage policy NON applica i tag?
5. Cita due limiti della redaction dei secret.

**Risposte.**
1. I job automatici: "Generally avoid". [Scelta del compute](https://docs.databricks.com/aws/en/compute/choose-compute)
2. Due tra: fissare un valore, vietarlo, ammettere o bloccare una lista, usare una regex, limitare un intervallo, lasciarlo illimitato. [Policy reference](https://docs.databricks.com/aws/en/admin/clusters/policy-definition)
3. Il filtro `HAVING SUM(usage_quantity) != 0`: le righe retraction e restatement vanno compensate. [Tabella billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
4. Al compute classic. [Usage policy](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
5. Due tra: si oscurano solo valori letterali, è un tentativo e non una garanzia, i valori da REST API e CLI non sono oscurati, chi ha accesso può comunque aggirarla. [Workspace scopes](https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes) · [Secrets](https://docs.databricks.com/aws/en/security/secrets/)

## Fonti ufficiali

- https://docs.databricks.com/aws/en/admin/usage/
- https://docs.databricks.com/aws/en/admin/usage/budget-policies
- https://docs.databricks.com/aws/en/admin/account-settings/budgets
- https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags
- https://docs.databricks.com/aws/en/admin/account-settings/usage
- https://docs.databricks.com/aws/en/admin/compute-policies/
- https://docs.databricks.com/aws/en/admin/clusters/policies
- https://docs.databricks.com/aws/en/admin/clusters/policy-definition
- https://docs.databricks.com/aws/en/admin/system-tables/
- https://docs.databricks.com/aws/en/admin/system-tables/billing
- https://docs.databricks.com/aws/en/compute/serverless/
- https://docs.databricks.com/aws/en/compute/choose-compute
- https://docs.databricks.com/aws/en/security/
- https://docs.databricks.com/aws/en/security/secrets/
- https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes
- https://docs.databricks.com/aws/en/admin/users-groups/service-principals
- https://docs.databricks.com/aws/en/dev-tools/bundles/run-as
- https://docs.databricks.com/aws/en/dev-tools/bundles/permissions
- https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/
