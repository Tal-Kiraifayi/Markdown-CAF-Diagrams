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
