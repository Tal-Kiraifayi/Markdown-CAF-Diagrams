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

# Demo: home lab (template)

<!-- TITLE AND STATUS: replace the title with your setup's name. Keep the version and date line; keep "generated" until a person has checked the page against the real setup. -->
Version 0.1 (demo), 2026-12-16. A made-up home lab: replace it with yours. Generated pages say so until a person checks them.

<!-- HOW TO EDIT: open this file with an AI assistant, paste docs/adoption/starter-prompt.md and a plain list of your devices, and ask for "tier 1, home lab". Keep every heading level, table shape and comment. For an Azure estate, start from diagrams/demo_azure-cloud instead. -->

## Internet <img src="../../icons/m365/Globe.svg" width="24" alt="Internet">

<!-- BOUNDARY ORDER (home lab template): internet > home or site network > router or firewall > VLAN or DMZ > machine. Use ## to ##### in that order; leave out a level the setup doesn't have (most homes have no VLAN). -->

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/m365/Person%20Desktop.svg" width="32" alt="Remote player"> | Friends | Players outside the home | Join on the home's public address, through one port forward |

### Home network <img src="../../icons/m365/Building.svg" width="24" alt="Home">

<!-- RESOURCE TABLE: Icon | Name | Type | Notes. The icon is an <img> to a file in docs/adoption/icon-index.csv, path from this folder (../../icons/...), spaces as %20. No icon fits: leave the cell empty. No real addresses, names or serial numbers: this repository is public. -->

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/fluent/ic_fluent_router_24_filled.svg" width="32" alt="Router"> | home-router | Router supplied by the internet provider | Forwards one port (TCP 25565) to the game server |

#### Main network (trusted)

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/m365/Desktop%20Tower.svg" width="32" alt="Player PC"> | player-pc | Player's PC | Runs Minecraft: Java Edition |

#### DMZ or separate VLAN (optional)

<!-- OPTIONAL BOUNDARY: keep this heading only if the router really puts the server on its own network. Otherwise move the server into the main network table and delete this section. -->

| Icon | Name | Type | Notes |
|---|---|---|---|
| <img src="../../icons/fluent/ic_fluent_server_24_filled.svg" width="32" alt="Server"> | game-server | Server computer, left on | Runs the game server |

## Connections

<!-- MERMAID: one flowchart LR. A subgraph per network boundary, ids without spaces, labels in quotes, an arrow with a quoted label for each one-way flow. Mermaid shows no icons; the tables above carry them. Number the labels to match Flows. -->

```mermaid
flowchart LR
  friends["Friends<br>outside the home"]
  subgraph home["Home network"]
    router["home-router"]
    subgraph main["Main network"]
      pc["player-pc"]
    end
    subgraph dmz["DMZ or VLAN (optional)"]
      server["game-server"]
    end
  end
  pc -->|"1 join on the home address"| server
  friends -->|"2 join on the public address"| router
  router -->|"3 port forward TCP 25565"| server
```

## Flows

<!-- FLOWS: one numbered step per flow label above, in the order traffic moves. -->

1. The player's PC joins the game server on its home network address.
2. Friends outside the home connect to the home's public address.
3. The router forwards that one port to the game server, and nothing else.

## Legend

<!-- LEGEND: say in words what each line and box means; never rely on colour alone. -->

| Shape | Meaning |
|---|---|
| Arrow with a number | Network traffic, one way, in the arrow's direction; the number is the step under Flows |
| Labelled box | A network boundary: the home network, or a part of it |

## References and credits

<!-- CREDIT AND LINKS: keep the icon terms line and the diagram guidance link. No prices unless published retail prices with a link and the date fetched. -->

- Diagram guidance: [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams) and the [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/), Microsoft Learn. A home lab has no Microsoft reference architecture; the diagram rules still apply.
- Worked home cases: [docs/hosting-paths.md](../../docs/hosting-paths.md).
- Icons: Microsoft 365 and Fluent UI System Icons (MIT, see [icons/fluent/SOURCE.md](../../icons/fluent/SOURCE.md)), used unchanged. The Microsoft icons are used under Microsoft's terms ([Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/)) and are not covered by this repository's license.
