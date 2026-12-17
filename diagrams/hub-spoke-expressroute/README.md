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

# Hub-and-spoke network with ExpressRoute to on-premises

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

![Hub-and-spoke network: an on-premises datacenter connects over an ExpressRoute circuit to a gateway in the hub virtual network; Azure Firewall in the hub forwards traffic to two peered spoke virtual networks; Azure Bastion gives administrative access; diagnostics go to a Log Analytics workspace.](diagram.svg)

## Flows

1. Users and systems in the corporate datacenter reach Azure over the ExpressRoute circuit's private peering, through the connectivity provider.
2. The circuit connects to the ExpressRoute virtual network gateway in the hub's GatewaySubnet. Routes are exchanged with BGP.
3. A route table on the GatewaySubnet sends traffic for the spoke address ranges to Azure Firewall.
4. Azure Firewall inspects the traffic and forwards what is allowed to the spokes over virtual network peering. Spoke-to-spoke traffic also routes through the firewall. Network security groups filter traffic at each workload subnet.
5. Administrators reach the virtual machines with RDP or SSH through Azure Bastion, over private IP addresses only.
6. The gateway and the firewall send diagnostic logs and metrics to a Log Analytics workspace (Azure Monitor).

## Legend

| Shape | Meaning |
|---|---|
| Black dotted line with an arrowhead | Network traffic, one way, in the arrow's direction |
| Grey dotted line with an arrowhead | Diagnostic data |
| Black circle with a white number | Step, described under Flows |
| Box with a solid blue border | Azure region |
| Box with a dashed blue border | Virtual network or subnet; the name is written in the box |
| Box with a dashed grey border | On-premises network |
| Virtual network icon on a box corner | That box is a virtual network |
| Shield icon on a subnet's corner | A network security group is attached to that subnet |

## Icons

Microsoft Azure icons (V25) and a Microsoft 365 icon (the on-premises building), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license.

Layout and style after the Azure Architecture Center [hub-spoke network topology](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke) reference diagram.

## Microsoft Learn references

- [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke), Azure Architecture Center: the reference architecture this diagram follows.
- [What is an Azure landing zone?](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/), Cloud Adoption Framework: where a workload like this sits in a governed Azure estate.
- [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams), Azure Well-Architected Framework: the diagram rules these pages follow.
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) and their terms.
