# Cloud self-host: Cloud lab (experimenter): runbook

The Cloud lab is the experimenter option in the Cloud self-host path. It is the smallest workable Minecraft (Paper) server on Azure, meant for a subscription with a monthly credit (for example a Visual Studio subscription): deploy it, capture evidence that it ran, and remove it a few days later, leaving nothing that bills.

| Part | File |
|---|---|
| Infrastructure (Bicep, subscription scope) | [`infra/lab/main.bicep`](../infra/lab/main.bicep), [`infra/lab/lab.bicep`](../infra/lab/lab.bicep), [`infra/lab/cloud-init.yaml`](../infra/lab/cloud-init.yaml) |
| Parameters example | [`infra/lab/main.example.bicepparam`](../infra/lab/main.example.bicepparam) |
| Deploy: what-if, deploy, smoke check, summary | [`.github/workflows/lab-deploy.yml`](../.github/workflows/lab-deploy.yml) ("Cloud lab: deploy") |
| Teardown and verify-gone | [`.github/workflows/lab-teardown.yml`](../.github/workflows/lab-teardown.yml) ("Cloud lab: teardown") |
| Next-day zero-cost check | [`.github/workflows/lab-cost-check.yml`](../.github/workflows/lab-cost-check.yml) ("Cloud lab: cost check") |

## What gets deployed

One resource group tagged `lab=caf-diagrams-experimenter`, `owner=<alias>`, `expires-on=<yyyy-MM-dd>`, holding:

- One Ubuntu 24.04 LTS VM on a burstable B-series size (default `Standard_B2ms`, 2 vCPU, 8 GiB; Paper recommends a 6-10 GB heap), password login disabled, SSH public key only.
- One OS disk, Standard SSD (E4, 30 GiB), deleted with the VM.
- A Standard static public IPv4, a NIC, a /24 virtual network.
- An NSG allowing only TCP 25565 from anywhere and TCP 22 from one CIDR.
- Cloud-init that installs Java (`openjdk-25-jre-headless`) and a pinned Paper build, checks the jar's SHA-256 against Paper's download API, and runs it as a systemd service. Paper starts only if the deployer accepts the Minecraft EULA in the deploy form.
- A daily auto-shutdown (default 23:00 UTC; the VM is deallocated).
- A monthly consumption budget on the resource group with alerts at 50 % and 90 % actual and 100 % forecast, to one e-mail address.

Every resource carries the three tags except the OS disk, which Azure creates from the image without tags. Teardown, verify and the cost check therefore also look for the resource group name prefix `rg-caf-lab-` and the `caf-lab` name prefix.

## One-time setup (subscription owner)

Done once per subscription, in the Azure portal or with the Azure CLI, by someone who can create app registrations and role assignments. Placeholders: `<sub-id>`, `<tenant-id>`, `<app-id>`.

1. **App registration.** Microsoft Entra ID > App registrations > New registration, name `github-caf-lab`, single tenant, no redirect URI. No client secret or certificate: GitHub authenticates with OIDC workload identity federation.
2. **Federated credentials,** on that app (Certificates & secrets > Federated credentials > Add > GitHub Actions deploying Azure resources). Add two:

   | Name | Organization / repository | Entity | Value | Subject it produces |
   |---|---|---|---|---|
   | `caf-lab-deploy` | `Tal-Kiraifayi` / `Markdown-CAF-Diagrams` | Environment | `lab` | `repo:Tal-Kiraifayi/Markdown-CAF-Diagrams:environment:lab` |
   | `caf-lab-cleanup` | `Tal-Kiraifayi` / `Markdown-CAF-Diagrams` | Environment | `lab-cleanup` | `repo:Tal-Kiraifayi/Markdown-CAF-Diagrams:environment:lab-cleanup` |

   Audience stays `api://AzureADTokenExchange`.
3. **Role assignment.** Subscriptions > the credit subscription > Access control (IAM) > Add role assignment > **Contributor** > the app's service principal. Scope: the subscription.
   ```
   az role assignment create --assignee <app-id> --role Contributor --scope /subscriptions/<sub-id>
   ```
   Why the subscription and not a resource group: the deployment creates the resource group itself and teardown deletes it, and both are operations on the subscription (`Microsoft.Resources/subscriptions/resourceGroups/write` and `/delete`). A role scoped to the resource group cannot create it, and is deleted along with it. The subscription-scope deployment record (`Microsoft.Resources/deployments`), the Resource Graph query, the activity log and the Cost Management query are subscription-level too. Contributor cannot grant access to anyone (no `Microsoft.Authorization/*/write`), which bounds the blast radius.
   Tighter option, not tested: a custom role assigned at the subscription with `Microsoft.Resources/subscriptions/resourceGroups/*`, `Microsoft.Resources/deployments/*`, `Microsoft.Compute/*`, `Microsoft.Network/*`, `Microsoft.DevTestLab/schedules/*`, `Microsoft.Consumption/budgets/*`, `Microsoft.CostManagement/query/action`, `Microsoft.KeyVault/locations/deletedVaults/purge/action`, `Microsoft.Insights/eventtypes/values/read` and `*/read`. Use it if the subscription holds anything besides the lab.
4. **Resource providers.** Contributor at the subscription registers them on first use. If a deploy fails with `MissingSubscriptionRegistration`, register `Microsoft.Compute`, `Microsoft.Network`, `Microsoft.DevTestLab`, `Microsoft.Consumption` and `Microsoft.CostManagement` under Subscriptions > Resource providers.
5. **GitHub environments** (repository Settings > Environments):
   - `lab`: **required reviewer** = the subscription owner; deployment branches = `main` only. The deploy job waits for that approval.
   - `lab-cleanup`: deployment branches = `main` only, no reviewer. Used by teardown, verify and the cost check. It has no reviewer so the scheduled teardown runs unattended; a reviewer here would hold each scheduled run until someone approved it, and an expired lab would keep billing. Risk: the cleanup credential has the same Contributor role; the workflow files on `main`, protected by pull-request review, bound what it does.
6. **GitHub variables** (Settings > Secrets and variables > Actions > Variables; repository variables, not secrets, since none of these is a secret):

   | Variable | Value |
   |---|---|
   | `AZURE_CLIENT_ID` | the app registration's Application (client) ID |
   | `AZURE_TENANT_ID` | the tenant ID |
   | `AZURE_SUBSCRIPTION_ID` | the credit subscription's ID |
   | `LAB_SSH_PUBLIC_KEY` | your OpenSSH public key (`ssh-ed25519 AAAA...`) |
   | `LAB_BUDGET_AMOUNT` | optional, default 10 (billing currency per month) |

   Put the last two on the `lab` environment instead if you prefer them out of the repository-wide list.

   **Repository secret** (Settings > Secrets and variables > Actions > Secrets): `LAB_BUDGET_EMAIL`, the address for budget alerts. It is a secret, not a variable, because variables print unmasked and this repository's Actions logs are public. No step echoes it; the deploy job passes it only into the deployment parameters file.

## Run order

1. **Deploy.** Actions > "Cloud lab: deploy" > Run workflow. Fill in owner (an alias), days to live (1 to 14, default 3), your SSH CIDR (`<your-ip>/32`), and accept the EULA. Approve the `lab` environment when asked. The job runs what-if, deploys, waits up to 15 minutes for TCP 25565 to answer, and writes a summary with the what-if changes, the resource list and a cost-per-day estimate.
2. **Use it.** Connect a Minecraft client to the public IP in the summary. SSH: `ssh labadmin@<ip>`. Logs: `journalctl -u paper`, `/var/log/cloud-init-output.log`.
3. **Teardown.** Either let the daily schedule (06:17 UTC) delete it the day after `expires-on`, or run "Cloud lab: teardown" by hand with the resource group name. The job deletes the resource group and waits, deletes the subscription-scope deployment records, then runs **verify**. If the delete itself fails, verify is skipped and the run is red; fix the cause and rerun.
4. **Cost check.** "Cloud lab: cost check" runs daily at 13:41 UTC. It skips while a lab exists and on the day after a teardown (that day still has lab cost). The first run that counts is on the second day after teardown: it checks that the first full day without the lab cost 0.

## Verify checks (all must pass)

| Check | How |
|---|---|
| The resource group is gone | `az group exists` |
| No resource carries the lab tag, or sits in a deleted lab group | Resource Graph, `Resources` table (retries up to 10 minutes: the index lags deletes) |
| No orphaned public IP, disk, snapshot or NIC with the tag or a `caf-lab` name | Resource Graph |
| No lab resource group left in Resource Graph | Resource Graph, `ResourceContainers` table |
| No subscription-scope deployment record left | `az deployment sub list` |
| Soft-deleted Key Vaults with the lab tag | Listed only (the lab creates none). Purged only when the manual run sets `purge_soft_deleted_key_vaults`, which is irreversible. |

**Delete guard.** Teardown only ever deletes a resource group that both carries `lab=caf-diagrams-experimenter` and is named `rg-caf-lab-*`. The select job filters on both, a named group failing either is refused, and the teardown job re-reads the tag from Azure right before each delete and refuses on a mismatch. Verify deletes nothing except, behind its input flag, soft-deleted Key Vaults carrying the lab tag. Because `lab-cleanup` has no reviewer, this guard is the control.

Labs that are not expired are excluded from the checks, so a scheduled run does not fail because another lab is still running.

## Cost per day

Azure's published retail pay-as-you-go prices, USD, region East US (eastus), SKUs as listed, from the Azure Retail Prices API on 2026-12-16 ([unit prices](azure-retail-prices-2026-12-16.csv)); the deploy summary repeats this with live prices at deploy time. Estimate: figures vary by region, currency and offer. Current prices: [Linux virtual machines](https://azure.microsoft.com/pricing/details/virtual-machines/linux/), [managed disks](https://azure.microsoft.com/pricing/details/managed-disks/), [IP addresses](https://azure.microsoft.com/pricing/details/ip-addresses/), and the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/).

| Item | Running 24 h | Deallocated by auto-shutdown |
|---|---|---|
| VM `Standard_B2ms` Linux (about 0.083/h) | about 2.00 | 0 |
| Standard static public IPv4 (about 0.005/h) | about 0.12 | about 0.12 |
| Standard SSD E6 64 GiB (about 4.80/month) | about 0.16 | about 0.16 |
| **Total** | **about 2.28/day** | **about 0.28/day** |

A three-day lab running around the clock costs about 7 in credit, well inside a typical monthly credit. Bandwidth out to players is extra and small at lab scale. The budget alert (default 10/month) catches a lab that was forgotten.

## Cost data lag

Cost Management data arrives 8 to 24 hours after usage, sometimes later. So:

- The cost check looks at yesterday (UTC) at 13:41 UTC, when yesterday ended over 13 hours ago.
- A day with no lab resources has no lab usage to post, so yesterday = 0 is the expected result. The risk of the lag is a false green: an orphaned resource whose usage for yesterday has not posted yet. The next day's run covers it, so keep two consecutive green runs as the evidence.
- Late-posted charges for the teardown day land on the teardown day, not on the day checked.
- Whether Cost Management and budgets cover your offer type: hypothesis that Visual Studio subscriptions are covered; confirm on the first run (an error from the query, or no budget under Cost Management > Budgets, means they are not).

## Evidence to keep

For each cycle, record in the issue or pull request:

- The deploy run link, with its summary (what-if, resource list, smoke check time, cost estimate).
- A screenshot of a Minecraft client connected to the server, or the smoke check line.
- The teardown run link with verify green (its summary table).
- Links to the two cost-check runs that compared a full day after teardown, both green.
- A screenshot of Cost Management > Cost analysis, filtered on tag `lab`, for the lab's days.

## If verify or the cost check fails

1. **Read the summary table**: it names each item left.
2. **Resource group still exists:** check Activity log on it for a failed delete; a lock (`Microsoft.Authorization/locks`) or a resource with its own delete protection blocks deletion. Remove the cause and rerun teardown with the resource group name.
3. **Tagged or orphaned resources outside the group** (for example a snapshot someone made into another group): confirm it belongs to the lab, delete it in the portal or with `az resource delete --ids <id>`, then run "Cloud lab: teardown" by hand with the resource group name and `verify_only` set: it skips the delete and reruns verify.
4. **Deployment record left:** `az deployment sub delete --name <name>`.
5. **Resource Graph lag:** if the only failures are items in a group `az group exists` reports gone, wait 30 minutes and rerun with `verify_only`.
6. **Cost above 0 yesterday:** open Cost analysis for yesterday grouped by resource, find what billed, delete it, and expect the check to pass two days later. Treat a recurring cause as a problem record and fix the template or the teardown so it cannot recur.
