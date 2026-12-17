# MC Doggo Mod: Cloud Self-Host, cloud lab (experimenter) on Azure

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Cloud Self-Host | Cloud lab (experimenter).** One of five hosting cases; all five are compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, separate computer](../mc-doggo-server-at-home/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md) · [CSP/community bulk host](../mc-doggo-cloud-bulk-host/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![MC Doggo Mod: Cloud Self-Host, cloud lab (experimenter) on Azure. A build-try-tear-down lab on one pay-as-you-go or CSP subscription: one resource group holds one Linux B-series VM (B2ms for one Paper or NeoForge server, B4ms for both) with a Standard SSD managed disk, a static public IP covered by Azure's free DDoS infrastructure protection, and an NSG that allows only the game port inbound and SSH from the owner's IP. GitHub Actions deploys through OIDC workload identity federation, so no secret is stored. Key Vault holds the VM's secrets, snapshots go to a storage account, a Function app starts the VM on demand and auto-shutdown stops it, and a budget alert watches cost. There is no hub, firewall or Bastion. Deleting the resource group stops all charges. Network values are placeholders.](diagram.svg)

## Flows

1. The owner pushes and merges on GitHub from the desktop at home.
2. The deploy workflow exchanges a GitHub OIDC token with Entra ID (workload identity federation), so no secret is stored in GitHub.
3. It deploys to the VM through Azure Resource Manager.
4. Players connect to the static public IP on the game port, directly or through an optional third-party game DDoS proxy. The NSG allows only the game port in.
5. The owner administers the VM over SSH with a key, allowed only from the owner's IP by an NSG rule or just-in-time access. There is no Bastion.
6. A Function app (or a Logic App, or the portal) starts the VM for a play session; the auto-shutdown schedule stops it. Deallocated, compute isn't billed; the disk and the IP still are.
7. The VM reads its secrets from Key Vault with its managed identity, and disk snapshots go to a storage account. A budget alert in Cost Management warns before the month's limit.

## Network and firewall

Placeholders stand for real values, which are never written here: `<home LAN>`, `<game VLAN>`, `<colo subnet>`, `<game port>`, `<vpn port>` and similar. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Owner's desktop | GitHub | HTTPS, TCP 443 | Outbound | Push and merge | Home edge firewall |
| GitHub Actions | Entra ID, Azure Resource Manager | HTTPS, TCP 443 | GitHub to Azure | OIDC token exchange and deploy, no stored secret | Federated credential scoped to the repository environment |
| Players (directly or through a game DDoS proxy) | Static public IP, then the VM | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play | NSG: allow the game port |
| Owner's desktop | The VM | SSH, TCP 22 (default) | Inbound | Admin | NSG rule from `<owner IP>` only, or just-in-time access |
| The VM | Key Vault | HTTPS, TCP 443 | Outbound | Secrets, by managed identity | Key Vault access policy or RBAC |
| Internet | The VM | Anything else | Inbound | None | NSG default deny |

Recommended settings:

- The NSG allows only the game port from anywhere and SSH from one address; everything else in is denied.
- SSH with a key; password login off.
- No Bastion, firewall or hub: for a lab they cost more than the VM.
- Auto-shutdown every night, and a budget alert on the resource group.
- Delete the whole resource group when the experiment ends.

## Run it, then tear it down

The lab is built to be deployed, used for a few days and removed, leaving nothing that bills. The deploy, teardown, verify-gone and next-day cost check workflows are in the [lab runbook](../../docs/lab-runbook.md) (issue [#1](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/1)). The runbook's default VM is `Standard_B2s` (2 vCPU, 4 GiB, $0.0416 an hour), enough for one Paper server; the figures below use B2ms (8 GiB), which fits Paper's recommended heap.

## Cost per day and per month (B2ms, E6 Standard SSD)

Prices: Azure Retail Prices API (https://prices.azure.com/api/retail/prices), region eastus, retail pay-as-you-go USD, fetched 2026-12-16; unit prices in [docs/azure-retail-prices-2026-12-16.csv](../../docs/azure-retail-prices-2026-12-16.csv). **Estimates**, not quotes: taxes, discounts, credits and price changes are not included. Check your own numbers in the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/). Assumptions: 730 hours a month for 24/7, 120 hours of play a month (4 hours a day), 50 GB of egress a month (inside the free first 100 GB).

| Case | Compute (B2ms) | Disk (E6) | Public IP | **Total** |
|---|---|---|---|---|
| A day running 24 hours | $2.00 | $0.16 | $0.12 | **$2.28** |
| A day with 4 hours of play, deallocated otherwise | $0.33 | $0.16 | $0.12 | **$0.61** |
| A weekend lab: 3 days at 4 hours, then deleted | $1.00 | $0.48 | $0.36 | **$1.84** |
| A month left running 24/7 | $60.74 | $4.80 | $3.65 | **$69.19** |
| A month at 4 hours a day | $9.98 | $4.80 | $3.65 | **$18.43** |
| A month deallocated, never deleted | $0.00 | $4.80 | $3.65 | **$8.45** |

Deallocated, the VM's compute is not billed; the disk and the static IP still are. Deleting the resource group stops everything.

## If you keep it running: hobby server quotes

Either server on a B2ms, or both together on a B4ms, each with (a) one shared disk or (b) an OS disk plus a data disk. The add-ons total includes the recommended snapshots.

| Option | VM size | Disk layout | Disks | Run time | Hours | Compute | Disks | Public IP | Egress (50 GB) | **Monthly total** | **With recommended add-ons** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Either server (Paper or NeoForge) | B2ms (2 vCPU, 8 GiB) | (a) one shared disk | E6 64 GiB (OS and the world) | 24/7 | 730 | $60.74 | $4.80 | $3.65 | $0.00 | **$69.19** | **$70.19** |
| Either server (Paper or NeoForge) | B2ms (2 vCPU, 8 GiB) | (a) one shared disk | E6 64 GiB (OS and the world) | Play hours only | 120 | $9.98 | $4.80 | $3.65 | $0.00 | **$18.43** | **$19.43** |
| Either server (Paper or NeoForge) | B2ms (2 vCPU, 8 GiB) | (b) OS disk + data disk | E6 64 GiB OS + E6 64 GiB data | 24/7 | 730 | $60.74 | $9.60 | $3.65 | $0.00 | **$73.99** | **$74.99** |
| Either server (Paper or NeoForge) | B2ms (2 vCPU, 8 GiB) | (b) OS disk + data disk | E6 64 GiB OS + E6 64 GiB data | Play hours only | 120 | $9.98 | $9.60 | $3.65 | $0.00 | **$23.23** | **$24.23** |
| Both servers together | B4ms (4 vCPU, 16 GiB) | (a) one shared disk | E10 128 GiB (OS and both worlds) | 24/7 | 730 | $121.18 | $9.60 | $3.65 | $0.00 | **$134.43** | **$135.43** |
| Both servers together | B4ms (4 vCPU, 16 GiB) | (a) one shared disk | E10 128 GiB (OS and both worlds) | Play hours only | 120 | $19.92 | $9.60 | $3.65 | $0.00 | **$33.17** | **$34.17** |
| Both servers together | B4ms (4 vCPU, 16 GiB) | (b) OS disk + data disk | E6 64 GiB OS + E10 128 GiB data | 24/7 | 730 | $121.18 | $14.40 | $3.65 | $0.00 | **$139.23** | **$140.23** |
| Both servers together | B4ms (4 vCPU, 16 GiB) | (b) OS disk + data disk | E6 64 GiB OS + E10 128 GiB data | Play hours only | 120 | $19.92 | $14.40 | $3.65 | $0.00 | **$37.97** | **$38.97** |

### Add-ons, DDoS and endpoint exposure

| Add-on | Monthly | Note |
|---|---|---|
| Snapshot backups (about 20 GB of worlds, Standard HDD snapshots) | $1.00 | Recommended; included in the add-ons total |
| Key Vault (a few thousand operations) | under $0.01 | Recommended; included (rounds to $0) |
| Budget alert (Cost Management) | $0.00 | Recommended; included |
| Auto-shutdown schedule | $0.00 | Recommended; it is what makes play-hours-only work |
| DDoS: Azure infrastructure protection (default) | $0.00 | Recommended for a hobby server; always on |
| DDoS: Azure DDoS IP Protection, per public IP | $199.00 | Only if the server is attacked and must stay up; billed 24/7, more than the VM itself |
| Endpoint: the VM's own public IP with an NSG | $0.00 extra | Recommended (the IP is already in the base) |
| Endpoint: Standard Load Balancer with inbound NAT | $18.25 | First 5 rules; extra rules $0.01 an hour each |
| Endpoint: Azure Firewall Basic with DNAT | $288.35 + $0.065/GB | Central rules and logs; 250 Mbps ceiling |
| Key Vault and storage: private endpoints (two) | $14.60 | Plus data processed; service endpoints are free |
| Separate data disk (if you chose layout (a)) | $4.80 (E6) | Optional: easier snapshots and rebuilds |
| Egress above the first 100 GB a month | $0.087 per GB | Not in the totals; 50 GB a month assumed |

DDoS: Azure's infrastructure protection is on for every public IP at no charge and is enough for a hobby server. DDoS IP Protection (about $199.00 a month per IP) costs more than the VM; DDoS Network Protection (about $2,943.55 a month for up to 100 IPs) is for a bulk host. A third-party game DDoS proxy in front of the IP is the usual hobby choice when attacks happen.

Endpoint exposure: the VM's own public IP with an NSG is the cheapest and simplest. A Standard Load Balancer or Azure Firewall Basic adds a shared address and central rules but costs more than the VM. Private endpoints for Key Vault and storage remove the public path for about $7.30 a month each; service endpoints are free and keep traffic on the Azure backbone.

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work or control flow |
| Dashed black line with an arrowhead | Token exchange (dashed) |
| Dotted line with an arrowhead | Network traffic (dotted) |
| Black circle with a white number | Step, described on the page |
| Box with a dashed grey border | Home (dashed grey) |
| Box with a long-dashed grey border | Internet and SaaS |
| Box with a solid grey border | Hosted service (solid grey) |
| Box with a solid blue border | Azure tenant (solid blue) |
| Box with a thin blue border | Subscription (thin blue) |
| Box with a dashed blue border | Resource group (dashed blue) |
| Box with a short-dashed light blue border | VNet or subnet (light blue) |
| Narrow box with a red border and light red fill | Firewall or NSG (red fill) |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner | What the box is (building: a site; desktop tower: a machine; globe: internet; others: the Azure service) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub, the AI APIs and any DDoS proxy are shown with generic icons.
