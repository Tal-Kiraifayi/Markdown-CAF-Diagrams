<!-- CAF STYLE RULES (generated from docs/adoption/style-rules.md by tools/style_block.py; edit the source, not this copy)
This page is a template: copy it, keep these comments, edit the visible parts.
An AI assistant editing this file follows these rules.

LOOK: Microsoft Learn's Azure Architecture Center diagrams (the published Visio files).
  Segoe UI text. Azure region: solid blue border. Virtual network and subnet: blue dashed boxes.
  On-premises: grey dashed box. Traffic: dotted black one-way arrows. Diagnostics: dotted grey.
  Steps: numbered black circles. Every icon has its label underneath.
BOUNDARIES, outer to inner. Azure: tenant or management group > subscription > resource group >
  virtual network > subnet. Home or on-premises: internet > home or site network > router or
  firewall > VLAN or DMZ > machine. Put each resource in the innermost boundary it belongs to.
ICONS: use only the files listed in docs/adoption/icon-index.csv (built from icons/manifest.csv).
  Never invent an icon name or path: the build and the check fail on one.
  In Markdown: <img src="../../icons/SET/FILE.svg" width="32" alt="NAME">, spaces written %20.
  Never stretch or recolour an icon. If none fits, leave the icon cell empty and say so.
SVG: never write SVG by hand. A full diagram is diagram.toml; tools/build_diagram.py or the
  Build diagrams workflow turns it into diagram.svg and embeds the icons.
FLOWS: number the steps 1, 2, 3 in the order traffic or work moves; the Flows list uses the same numbers.
LEGEND: explain every line style and border in words. Never rely on colour alone.
CREDIT: say the icons are Microsoft's, used under Microsoft's terms
  (https://learn.microsoft.com/azure/architecture/icons/) and not covered by this repository's
  license. Link the Microsoft Learn page the diagram follows.
PRICES: none, except published Azure retail prices, with a link to the source and the date fetched.
PRIVACY: this repository is public. Use placeholder names (vnet-hub, vm-app-01). No subscription,
  tenant or resource IDs, IP addresses, keys, people's names, or employer or customer names.
STATUS: every page has a version and a date. A page an assistant generated says so until a person checks it.
END CAF STYLE RULES -->

# MC Doggo Mod: Cloud Self-Host, cloud lab (experimenter) on Azure

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Cloud Self-Host | Cloud lab (experimenter).** One of five public hosting cases, compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, basic home network](../mc-doggo-server-at-home-basic/README.md) · [At home, pro enthusiast](../mc-doggo-server-at-home-pro/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

For someone learning the pattern, or taking a small worked example to extend into their own demo. The concept: the smallest workable game server on Azure, deployed from GitHub without a stored secret, kept cheap by shutting down, and built to be torn down.

The pattern in one line each:

- **One resource group** holds everything, so deleting it removes every billable part.
- **One burstable B-series Linux VM** (B2ms for one server, B4ms for both), a Standard SSD and a static public IP.
- **An NSG** allows only the game port from anywhere and SSH from one address; no hub, firewall or Bastion.
- **GitHub Actions with OIDC** ([workload identity federation](https://docs.github.com/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-azure)): no secret stored in GitHub.
- **Cost controls:** [auto-shutdown](https://learn.microsoft.com/azure/virtual-machines/auto-shutdown-vm) every night and a [budget alert](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets).
- **DDoS:** Azure's free infrastructure protection covers the public IP ([overview](https://learn.microsoft.com/azure/ddos-protection/ddos-protection-overview)).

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

Placeholders stand for real values: `<owner IP>`, `<game port>`. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Owner's desktop | GitHub | HTTPS, TCP 443 | Outbound | Push and merge | Home edge firewall |
| GitHub Actions | Entra ID, Azure Resource Manager | HTTPS, TCP 443 | GitHub to Azure | OIDC token exchange and deploy, no stored secret | Federated credential scoped to the repository environment |
| Players (directly or through a game DDoS proxy) | Static public IP, then the VM | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play | NSG: allow the game port |
| Owner's desktop | The VM | SSH, TCP 22 (default) | Inbound | Admin | NSG rule from `<owner IP>` only, or just-in-time access |
| The VM | Key Vault | HTTPS, TCP 443 | Outbound | Secrets, by managed identity | Key Vault access policy or RBAC |
| Internet | The VM | Anything else | Inbound | None | NSG default deny |

Key settings: SSH with a key and password login off; auto-shutdown and a budget alert; delete the resource group when the experiment ends.

## Hands-on: the lab tooling

The [lab runbook](../../docs/lab-runbook.md) holds the Bicep templates and the deploy, teardown, verify-gone and next-day cost-check workflows (issue [#1](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/1)). Its default VM is `Standard_B2ms` (2 vCPU, 8 GiB), which fits Paper's recommended heap. Extend it for your own demo: another region, size or IaC tool.

## Cost (Azure published prices)

Azure's published retail pay-as-you-go prices, USD, region East US (eastus), from the Azure Retail Prices API on 2026-12-16 ([unit prices](../../docs/azure-retail-prices-2026-12-16.csv)). **Estimates**: no taxes, discounts or credits; prices change. Assumptions: 730 hours a month for 24/7, 120 hours of play a month, 50 GB of egress a month (inside the free first 100 GB).

Current prices: [Linux virtual machines](https://azure.microsoft.com/pricing/details/virtual-machines/linux/), [managed disks](https://azure.microsoft.com/pricing/details/managed-disks/), [IP addresses](https://azure.microsoft.com/pricing/details/ip-addresses/), [bandwidth](https://azure.microsoft.com/pricing/details/bandwidth/), [DDoS Protection](https://azure.microsoft.com/pricing/details/ddos-protection/), [Load Balancer](https://azure.microsoft.com/pricing/details/load-balancer/), [Azure Firewall](https://azure.microsoft.com/pricing/details/azure-firewall/), [Private Link](https://azure.microsoft.com/pricing/details/private-link/), and the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/).

Per day and per month, B2ms with an E6 Standard SSD (64 GiB) and a Standard static public IPv4:

| Case | Compute (B2ms) | Disk (E6) | Public IP | **Total** |
|---|---|---|---|---|
| A day running 24 hours | $2.00 | $0.16 | $0.12 | **$2.28** |
| A day with 4 hours of play, deallocated otherwise | $0.33 | $0.16 | $0.12 | **$0.61** |
| A weekend lab: 3 days at 4 hours, then deleted | $1.00 | $0.48 | $0.36 | **$1.84** |
| A month at 4 hours a day | $9.98 | $4.80 | $3.65 | **$18.43** |
| A month left running 24/7 | $60.74 | $4.80 | $3.65 | **$69.19** |
| A month deallocated, never deleted | $0.00 | $4.80 | $3.65 | **$8.45** |

Deallocated, the VM's compute isn't billed; the disk and the static IP still are. Deleting the resource group stops everything.

Kept running as a hobby server (one shared disk; snapshots add about $1.00 a month):

| Option | VM size | Disk | 24/7 a month | Play hours only (120 h) |
|---|---|---|---|---|
| Either server (Paper or NeoForge) | B2ms (2 vCPU, 8 GiB) | E6 64 GiB | **$69.19** | **$18.43** |
| Both servers together | B4ms (4 vCPU, 16 GiB) | E10 128 GiB | **$134.43** | **$33.17** |

Add-ons, per month:

| Add-on | Monthly | When it fits |
|---|---|---|
| Azure DDoS infrastructure protection | $0.00 | Always on; enough for a hobby server |
| Azure DDoS IP Protection, per public IP | $199.00 | Only if the server is attacked and must stay up; more than the VM itself |
| Standard Load Balancer with inbound NAT | $18.25 | A shared address; first 5 rules |
| Azure Firewall Basic with DNAT | $288.35 + $0.065/GB | Central rules and logs; 250 Mbps ceiling |
| Private endpoints for Key Vault and storage (two) | $14.60 | Removes the public path; service endpoints are free |
| Egress above the first 100 GB | $0.087 per GB | Not in the totals |

## Questions to work through for your setup

Take these to a search engine or an AI assistant along with the details of your own setup.

- Which subscription and monthly credit will I use, and does Cost Management cover that offer?
- Which region, and what do B2ms and an E6 disk cost there today (Pricing Calculator)?
- Play hours only (auto-shutdown and start on demand) or 24/7?
- Will I tear it down after the demo, and how will I prove nothing still bills?
- Who may SSH in, from which address, and with which key?
- How do I extend it for my own demo: another region, VM size, or Terraform instead of Bicep?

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
| Small icon on a box corner or beside a label | What the box or item is |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used.

## Microsoft Learn references

- [Run a Linux VM on Azure](https://learn.microsoft.com/azure/architecture/reference-architectures/n-tier/linux-vm), Azure Architecture Center: the closest reference architecture (one Linux VM, managed through Azure Bastion).
- [What is an Azure landing zone?](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/), Cloud Adoption Framework: where a workload like this sits in a governed Azure estate.
- [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams), Azure Well-Architected Framework: the diagram rules these pages follow.
- [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/).
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) and their terms.
