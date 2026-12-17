# MC Doggo Mod: Cloud Self-Host, CSP/community bulk host on Azure

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Cloud Self-Host | CSP/community bulk host.** One of five hosting cases; all five are compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, separate computer](../mc-doggo-server-at-home/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![MC Doggo Mod: Cloud Self-Host, CSP/community bulk host on Azure. A hub-and-spoke design for a CSP reseller or community host running many game servers for customers. The shared hub subscription holds Azure Firewall (DNAT for each server's game port, and egress rules), one Bastion host for admin, Key Vault with a private endpoint, and Log Analytics; a DDoS Network Protection plan covers the public IPs. Spoke subscriptions, one per customer or group, hold the game server VMs or scale sets behind NSGs, peered to the hub. GitHub Actions deploys to each spoke through OIDC workload identity federation. Players connect through the firewall, optionally behind a third-party game DDoS proxy. Network values are placeholders.](diagram.svg)

## Flows

1. The operator administers every server through one Bastion host in the hub, signing in with Entra ID. No VM has a public admin port.
2. Each spoke's deploy workflow gets its token from Entra ID through OIDC workload identity federation.
3. It deploys to the servers in that spoke through Azure Resource Manager.
4. Players connect to the firewall's public IPs on each server's game port, directly or through an optional game DDoS proxy.
5. Azure Firewall DNATs each game port to its server in a spoke; the spoke NSGs allow only the game port from the firewall.
6. The hub's Log Analytics workspace collects firewall, Bastion and NSG logs; Key Vault serves secrets through a private endpoint. The DDoS Network Protection plan covers the hub's public IPs.

## Network and firewall

Placeholders stand for real values, which are never written here: `<home LAN>`, `<game VLAN>`, `<colo subnet>`, `<game port>`, `<vpn port>` and similar. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Customers' players (directly or through a game DDoS proxy) | Azure Firewall public IPs | Minecraft, TCP `<game port>` (default 25565) per server | Inbound | Play | Firewall DNAT rule per server |
| Azure Firewall (hub) | Game server VMs (spokes) | Minecraft, TCP `<game port>` (default 25565) | Hub to spoke, over peering | Play | Spoke NSG: the game port from the firewall only |
| Operator | Azure Bastion (hub) | HTTPS, TCP 443 | Inbound | Admin, Entra ID sign-in | Bastion; no public admin port on any VM |
| Azure Bastion | Game server VMs | SSH over private IPs | Hub to spoke | Admin | Spoke NSG: SSH from the Bastion subnet only |
| GitHub Actions | Entra ID, Azure Resource Manager | HTTPS, TCP 443 | GitHub to Azure | OIDC deploy per spoke | Federated credential per spoke |
| Game server VMs | Internet | As allowed | Outbound through the firewall | Updates, builds | Firewall egress rules |
| Game server VMs | Key Vault | HTTPS, TCP 443 | Private endpoint | Secrets | Private endpoint; public access off |

Recommended settings:

- Every inbound path goes through the hub firewall; spokes have no public IPs.
- Admin only through Bastion with Entra ID sign-in.
- Spoke NSGs allow only the game port from the firewall and SSH from the Bastion subnet.
- Egress through the firewall with an allowlist; all logs to the hub's Log Analytics workspace.
- DDoS Network Protection once 15 or more public IPs need protection (below that, DDoS IP Protection per IP is cheaper).

## Shared hub cost, and where it pays off

Prices: Azure Retail Prices API (https://prices.azure.com/api/retail/prices), region eastus, retail pay-as-you-go USD, fetched 2026-12-16; unit prices in [docs/azure-retail-prices-2026-12-16.csv](../../docs/azure-retail-prices-2026-12-16.csv). **Estimates**, not quotes: taxes, discounts, credits and price changes are not included. Check your own numbers in the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/). Assumptions: 730 hours a month for 24/7, 120 hours of play a month (4 hours a day), 50 GB of egress a month (inside the free first 100 GB).

| Shared hub part | Monthly (730 h) | Per server at 10 | Per server at 50 | Per server at 200 | Note |
|---|---|---|---|---|---|
| Azure Firewall Basic (DNAT and egress rules) | $288.35 | $28.84 | $5.77 | $1.44 | up to 250 Mbps for everything behind it |
| Azure Firewall Standard (above 250 Mbps) | $912.50 | $91.25 | $18.25 | $4.56 | up to 30 Gbps |
| DDoS Network Protection plan (up to 100 public IPs) | $2,943.55 | $294.35 | $58.87 | $14.72 | each IP above 100: $29.44 |
| Azure Bastion Basic (one host, fixed 2 instances) | $138.70 | $13.87 | $2.77 | $0.69 | per Bastion host, not per VM |
| Azure Bastion Standard (2 instances; +$0.14/h per extra instance) | $211.70 | $21.17 | $4.23 | $1.06 | per Bastion host, not per VM |
| Log Analytics (1 GB a server a month; first 5 GB free) | varies | $1.15 | $2.07 | $2.24 | ingestion $2.30/GB |

Two example hubs, per month: the **full hub** (Firewall Basic, Bastion Basic, DDoS Network Protection) is about $3,370.60, which is $337 a server at 10 servers, $67 at 50 and $17 at 200. The **lean hub** (DDoS IP Protection on the firewall's one IP instead of the plan) is about $626.05: $62.61, $12.52 and $3.13 a server. Add each server's own VM and disk ([cloud lab quotes](../mc-doggo-cloud-lab/README.md)).

### Break-even points

| Enterprise part vs the per-VM alternative | Monthly cost | Break-even (servers or IPs) |
|---|---|---|
| DDoS Network Protection plan vs DDoS IP Protection on each public IP | $2,943.55 vs $199.00 per IP | 14.8, so from 15 protected IPs (Microsoft Learn also says 15) |
| Bastion Basic vs just-in-time access (Defender for Servers Plan 2 on every VM) | $138.70 vs $14.60 per VM | 9.5, so from 10 VMs |
| Bastion Basic vs SSH with a key, allowed only from the admin's IP by an NSG rule | $138.70 vs $0.00 | Never on cost; Bastion buys no public admin port, and central access and logs |
| Azure Firewall Basic with DNAT on shared IPs vs a public IP on every VM | $288.35 vs $3.65 per VM | 79 VMs on IP savings alone, but the 250 Mbps ceiling usually comes first; it earns its place on central rules and logs, not on cost |
| Standard Load Balancer with inbound NAT vs a public IP on every VM | $18.25 for 5 rules, then $7.30 per rule vs $3.65 per VM | Never on cost (each extra rule costs more than an IP); use it for one shared address |
| Private endpoints vs service endpoints for Key Vault and storage | $7.30 per endpoint vs $0.00 | Never on cost; private endpoints remove the public path |

### How Bastion is billed

Azure Bastion is billed per Bastion host per hour, not per VM it reaches: one host in the hub serves every peered VM ([Bastion SKUs](https://learn.microsoft.com/azure/bastion/bastion-sku-comparison), [cost optimization](https://learn.microsoft.com/azure/bastion/cost-optimization)). Against just-in-time access, which needs Defender for Servers Plan 2 on every VM ([JIT](https://learn.microsoft.com/azure/defender-for-cloud/enable-just-in-time-access)), Bastion Basic is cheaper from about **10 VMs**. The Developer SKU is free but connects to one VM at a time, so it suits a lab, not a bulk host.

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work or control flow |
| Dashed black line with an arrowhead | Token exchange (dashed) |
| Dotted line with an arrowhead | Network traffic (dotted) |
| Thick grey line | VNet peering (thick grey) |
| Black circle with a white number | Step, described on the page |
| Box with a long-dashed grey border | Internet and SaaS |
| Box with a solid grey border | Hosted service (solid grey) |
| Box with a solid blue border | Azure tenant (solid blue) |
| Box with a thin blue border | Subscription (thin blue) |
| Box with a short-dashed light blue border | VNet (light blue dashes) |
| Narrow box with a red border and light red fill | Firewall or NSG (red fill) |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner | What the box is (building: a site; desktop tower: a machine; globe: internet; others: the Azure service) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons, embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub, the AI APIs and any DDoS proxy are shown with generic icons.
