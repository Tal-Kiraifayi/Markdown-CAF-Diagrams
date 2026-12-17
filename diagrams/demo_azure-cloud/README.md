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

# Demo: Azure cloud estate (template)

<!-- TITLE AND STATUS: replace the title with your estate's name. Keep the version and date line; keep "generated" until a person has checked the page against the environment. -->
Version 0.1 (demo), 2026-12-16. A made-up hub-and-spoke estate: replace it with yours. Generated pages say so until a person checks them.

<!-- HOW TO EDIT: open this file with Azure Copilot (or any assistant), paste docs/adoption/starter-prompt.md and your inventory, and ask for "tier 1". Keep every heading level, table shape and comment. One heading per boundary; one table row per resource. -->

## Tenant: Example tenant <img src="../../icons/entra/Microsoft%20Entra%20ID%20color%20icon.svg" width="24" alt="Microsoft Entra ID">

<!-- BOUNDARY ORDER (Azure template): tenant > subscription > resource group > virtual network > subnet. Use ## to ##### in that order and never skip one that exists. For a home or on-premises setup, start from diagrams/demo_home-lab instead. -->

### Subscription: Connectivity <img src="../../icons/azure-v25/10002-icon-service-Subscriptions.svg" width="24" alt="Subscription">

#### Resource group: rg-connectivity <img src="../../icons/azure-v25/10007-icon-service-Resource-Groups.svg" width="24" alt="Resource group">

<!-- RESOURCE TABLE: Icon | Name | Type | Notes. The icon is an <img> to a file in docs/adoption/icon-index.csv, path from this folder (../../icons/...), spaces as %20. No icon fits: leave the cell empty. -->

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/azure-v25/10079-icon-service-ExpressRoute-Circuits.svg" width="32" alt="ExpressRoute circuit"> | erc-primary | ExpressRoute circuit | 1 Gbps, private peering to the on-premises network |

##### Virtual network: vnet-hub (10.0.0.0/16) <img src="../../icons/azure-v25/10061-icon-service-Virtual-Networks.svg" width="24" alt="Virtual network">

| Icon | Name | Type | Subnet |
|---|---|---|---|
| <img src="../../icons/azure-v25/10063-icon-service-Virtual-Network-Gateways.svg" width="32" alt="Virtual network gateway"> | vgw-er-hub | ExpressRoute gateway | GatewaySubnet (10.0.0.0/27) |
| <img src="../../icons/azure-v25/10084-icon-service-Firewalls.svg" width="32" alt="Azure Firewall"> | afw-hub | Azure Firewall, Standard | AzureFirewallSubnet (10.0.1.0/26) |
| <img src="../../icons/azure-v25/02422-icon-service-Bastions.svg" width="32" alt="Azure Bastion"> | bas-hub | Azure Bastion | AzureBastionSubnet (10.0.2.0/26) |

<!-- SUBNETS: a column (as above) when a virtual network has a few single-resource subnets; a ##### heading per subnet when a subnet holds several resources. -->

### Subscription: Landing zone (corp) <img src="../../icons/azure-v25/10002-icon-service-Subscriptions.svg" width="24" alt="Subscription">

#### Resource group: rg-prod <img src="../../icons/azure-v25/10007-icon-service-Resource-Groups.svg" width="24" alt="Resource group">

##### Virtual network: vnet-spoke-prod (10.1.0.0/16), subnet snet-workload (10.1.0.0/24) <img src="../../icons/azure-v25/10061-icon-service-Virtual-Networks.svg" width="24" alt="Virtual network">

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/azure-v25/10067-icon-service-Network-Security-Groups.svg" width="32" alt="Network security group"> | nsg-workload-prod | Network security group | On snet-workload |
| <img src="../../icons/azure-v25/10021-icon-service-Virtual-Machine.svg" width="32" alt="Virtual machine"> | vm-prod-01 | Virtual machine | |
| <img src="../../icons/azure-v25/10021-icon-service-Virtual-Machine.svg" width="32" alt="Virtual machine"> | vm-prod-02 | Virtual machine | |

#### Resource group: rg-management <img src="../../icons/azure-v25/10007-icon-service-Resource-Groups.svg" width="24" alt="Resource group">

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/azure-v25/00009-icon-service-Log-Analytics-Workspaces.svg" width="32" alt="Log Analytics workspace"> | log-platform | Log Analytics workspace | Diagnostics from the gateway and the firewall |

## Connections

<!-- MERMAID: one flowchart LR. A subgraph per network boundary, ids without spaces, labels in quotes, an arrow with a quoted label for each one-way flow, a dotted arrow for diagnostics. Mermaid shows no icons; the tables above carry them. Number the labels to match Flows. -->

```mermaid
flowchart LR
  onprem["On-premises network"]
  erc["erc-primary<br>ExpressRoute circuit"]
  subgraph hub["vnet-hub 10.0.0.0/16"]
    gw["vgw-er-hub<br>gateway"]
    fw["afw-hub<br>Azure Firewall"]
    bas["bas-hub<br>Azure Bastion"]
  end
  subgraph spoke["vnet-spoke-prod 10.1.0.0/16"]
    vm1["vm-prod-01"]
    vm2["vm-prod-02"]
  end
  log[("log-platform<br>Log Analytics")]
  onprem -->|"1 private peering"| erc
  erc -->|"2 connection"| gw
  gw -->|"3 route table"| fw
  fw -->|"4 peering"| vm1
  fw -->|"4 peering"| vm2
  bas -->|"5 RDP/SSH"| vm1
  gw -.->|"6 diagnostics"| log
  fw -.->|"6 diagnostics"| log
```

## Flows

<!-- FLOWS: one numbered step per flow label above, in the order traffic moves. Say what is inferred rather than read from the inventory. -->

1. The on-premises network reaches Azure over the ExpressRoute circuit's private peering.
2. The circuit connects to the ExpressRoute gateway in the hub's GatewaySubnet.
3. A route table on the GatewaySubnet sends spoke traffic to Azure Firewall (inferred from the route table).
4. The firewall forwards allowed traffic to the spoke over virtual network peering. A network security group filters the workload subnet.
5. Administrators reach the virtual machines through Azure Bastion, over private addresses only.
6. The gateway and the firewall send diagnostics to the Log Analytics workspace.

## Legend

<!-- LEGEND: say in words what each line and box means; never rely on colour alone. -->

| Shape | Meaning |
|---|---|
| Solid arrow with a number | Network traffic, one way, in the arrow's direction; the number is the step under Flows |
| Dotted arrow | Diagnostic data |
| Labelled box | A virtual network; its address range is in the label |

## References and credits

<!-- CREDIT AND LINKS: keep the icon terms line. Link the Microsoft Learn page your estate follows. No prices unless published Azure retail prices with a link and the date fetched. -->

- Pattern: [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke) and [What is an Azure landing zone?](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/), Microsoft Learn.
- Diagram guidance: [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams), Azure Well-Architected Framework.
- Icons: Microsoft's, used under Microsoft's terms ([Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/)), and not covered by this repository's license. The full Learn-style picture of this estate is [diagrams/hub-spoke-expressroute](../../diagrams/hub-spoke-expressroute/README.md).
