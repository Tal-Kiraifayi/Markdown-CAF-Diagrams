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

# MC Doggo Mod: at home, basic home network

Version 0.2 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Server Self Hoster | At home, basic home network.** One of five public hosting cases, compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, pro enthusiast](../mc-doggo-server-at-home-pro/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

For anyone whose home internet is the box or two the internet provider (ISP) supplied. Two computers on the same home network: you play on one, the other runs the server. No changes to the home network beyond, at most, one setting on the router.

![MC Doggo Mod: at home, basic home network. Two computers on the same home network, behind the router the ISP supplied, set up as it comes: the player's PC runs Minecraft, and a second computer, left on, runs a Paper or NeoForge server with Java 25 and the MC Doggo plugin or mod from GitHub Releases. The player joins on the server computer's home address. Friends outside the house can join only if the router forwards one port to the server computer.](diagram.svg)

## What you need

- A second computer that can stay on while people play.
- Both computers on your home network (Wi-Fi or cable), with the ISP's router as it came.
- Java 25 on the server computer ([Adoptium](https://adoptium.net/) is one free source).

## Steps

1. **Install.** On the server computer, download the MC Doggo release from the project's GitHub Releases page, and set up Paper ([guide](https://docs.papermc.io/paper/getting-started)) or NeoForge ([guide](https://docs.neoforged.net/user/docs/server/)) with the plugin or mod added.
2. **Start the server** and leave that computer on, not asleep, while people play.
3. **Join** from Minecraft on your own PC: Multiplayer, add a server, and use the server computer's home address (shown in its network settings). Your router's app or settings page can usually reserve that address so it never changes.
4. **Friends outside the house (optional):** the router needs one port forward, TCP 25565 (Minecraft's default), to the server computer. Search your ISP's or router's help pages for "port forwarding". Forward nothing else.

## Cost and sizing

**Free: you own the hardware.**

| Load | RAM, minimum | RAM, recommended | Status |
|---|---|---|---|
| One server (Paper or NeoForge) | 8 GB | 12–16 GB | Estimate |
| Both servers on one machine | 16 GB | 24–32 GB | Estimate |

- Paper's own figure is a heap of 6–10 GB ([PaperMC](https://docs.papermc.io/paper/aikars-flags)): Verified. NeoForge publishes no figure ([NeoForge server docs](https://docs.neoforged.net/user/docs/server/)).
- 4–6 or more CPU cores with strong single-thread speed, and an SSD (Estimate).
- A mini PC that tops out at 16 GB fits one server, not both.
- Back up the world folder to another drive or computer from time to time.

## Questions to work through for your setup

Take these to a search engine or an AI assistant along with the details of your own setup.

- Is there a spare computer that can stay on, and how much memory (RAM) does it have?
- How do I find the server computer's home address, and keep it from changing on my router?
- Do friends outside my house need to join? If so, how does my router do port forwarding?
- Does my ISP use something called CGNAT? (If so, a port forward can't work.)
- Where will I keep a backup copy of the world?

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Download, one way |
| Dotted line with an arrowhead | Game connection |
| Black circle with a white number | Step, on the page |
| Box with a dashed grey border | Home (dashed grey) |
| Box with a long-dashed grey border | Internet (long dashes) |
| Box with a solid grey border | Computer or service |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner or beside a label | What the box or item is |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used.

## Microsoft Learn references

No Microsoft reference architecture covers hosting at home or on a player's own computer; the diagram rules still apply.

- [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams), Azure Well-Architected Framework: the diagram rules these pages follow.
- [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/).
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) and their terms.
