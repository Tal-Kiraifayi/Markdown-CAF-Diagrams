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

# MC Doggo Mod: at home, pro enthusiast

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Server Self Hoster | At home, pro enthusiast.** One of five public hosting cases, compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, basic home network](../mc-doggo-server-at-home-basic/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

For people who run their own home network hardware. A separate server machine in its own VLAN or DMZ, only the game port forwarded, the server blocked from the LAN, and admin from the LAN or over WireGuard. For a plain home network, see the [basic case](../mc-doggo-server-at-home-basic/README.md).

![MC Doggo Mod: at home, pro enthusiast. The owner's Windows 11 desktop in the home LAN does development: Claude Code sessions and the Codex app build and review through a public GitHub repository and call the AI model APIs, and the game client runs there for manual tests. A separate server machine, Linux or Windows with Java 25, sits in a game-server VLAN or DMZ and runs the Doggo server; it fetches builds from main over outbound HTTPS. The edge router forwards only the game port, only to the server machine; the VLAN may not open connections into the home LAN, and admin from outside the home is over WireGuard only. The server is backed up off the machine. Optional paid services (dynamic DNS, a VPN or tunnel if CGNAT blocks forwarding, off-site backup) are shown as separate boxes, with no prices. The release workflow publishes the Paper and NeoForge JARs to GitHub Releases. Network values are placeholders.](diagram.svg)

## Flows

1. The owner sets direction through the Claude Code sessions on the desktop, which does development and runs the game client.
2. Codex builds and pushes a branch, then opens a pull request.
3. Actions CI runs on the pull request.
4. The TPM/ORC session reviews and comments "reviewed OK &lt;head SHA&gt;".
5. Codex merges only on green CI plus that comment.
6. The server machine, in its own VLAN or DMZ, fetches the build from main over outbound HTTPS and runs the Doggo server.
7. Manual tests run from the game client on the desktop to the server machine, LAN to VLAN.
8. Players on the internet join on the home's public address; the router forwards only the game port, only to the server machine.

Also shown, unnumbered: the WireGuard admin path from outside the home, the backup copy off the machine, and the optional paid services.

## Network and firewall

Placeholders stand for real values: `<home LAN>`, `<game VLAN>`, `<game port>`, `<vpn port>`. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Desktop (home LAN) | AI APIs, GitHub | HTTPS, TCP 443 | Outbound | Development, reviews | Edge firewall (outbound rule) |
| Server machine (game VLAN) | GitHub, main and Releases | HTTPS, TCP 443 | Outbound, started from inside | Fetch the build | Edge firewall; nothing inbound opened for it |
| Game client (home LAN) | Server machine (game VLAN) | Minecraft, TCP `<game port>` (default 25565) | LAN to VLAN | Manual tests | Inter-VLAN rule on the router; host firewall |
| Server machine (game VLAN) | Home LAN | Any | VLAN to LAN | None | Inter-VLAN rule (deny) |
| Players (internet) | Home public address, forwarded to the server machine | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play | Edge router: port forward to the server machine only |
| Owner, away from home | Edge router | WireGuard, UDP `<vpn port>` | Inbound | Admin from outside | Edge router's WireGuard server; nothing else forwarded |
| Server machine (game VLAN) | Off-site backup target | HTTPS or the backup tool's port | Outbound | Backup off the machine | Edge firewall (outbound rule) |
| Internet | Home LAN or game VLAN | Anything else | Inbound | None | Edge firewall (default deny) |

Key settings:

- Default deny inbound at the edge; forward only the game port, only to the server machine.
- Server machine in its own VLAN or DMZ: the LAN may reach it, it may not open connections into the LAN.
- Admin from the LAN or over WireGuard; never forward SSH or RDP.
- A DHCP reservation or static address for the server machine; an outbound allowlist and edge logging where practical.

## Cost and sizing

**Free: you own the hardware.** Optional paid services, named here with no prices: dynamic DNS (if the home's public address changes), a VPN or tunnel service (if CGNAT blocks port forwarding), and off-site backup.

| Load | RAM, minimum | RAM, recommended | Status |
|---|---|---|---|
| One server (Paper or NeoForge) | 8 GB | 12–16 GB | Estimate |
| Both servers on one machine | 16 GB | 24–32 GB | Estimate |

- Paper's own figure is a heap of 6–10 GB ([PaperMC](https://docs.papermc.io/paper/aikars-flags)): Verified. NeoForge publishes no figure ([NeoForge server docs](https://docs.neoforged.net/user/docs/server/)).
- 4–6 or more CPU cores with strong single-thread speed, and an SSD (Estimate).
- A mini PC that tops out at 16 GB fits one server, not both.
- Home upload speed, not download, limits how many outside players can join. CGNAT blocks port forwarding. Dynamic DNS is likely needed. Back up off the machine.

## Questions to work through for your setup

Take these to a search engine or an AI assistant along with the details of your own setup.

- Does my ISP use CGNAT (is the router's internet-side address in 100.64.0.0/10, [RFC 6598](https://www.rfc-editor.org/rfc/rfc6598))?
- Does my router or firewall support VLANs or a DMZ, with rules between them?
- Will WireGuard run on the router or on a separate box ([WireGuard quick start](https://www.wireguard.com/quickstart/))?
- One server or both on this machine, and how much RAM and upload speed do I have?
- Does my public address change, so I need dynamic DNS?
- Where does the backup go, off this machine and ideally off site?

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work flow, one way |
| Dashed black line with an arrowhead | Model API calls |
| Dotted line with an arrowhead | Game or secret traffic |
| Black circle with a white number | Step, on the page |
| Box with a dashed grey border | Home (dashed grey) |
| Box with a long-dashed grey border | Internet and SaaS |
| Box with a solid grey border | Machine or service |
| Box with a short-dashed light blue border | Network or VLAN |
| Narrow box with a red border and light red fill | Firewall (red fill) |
| Thick blue line | WireGuard tunnel |
| Box with a light grey fill and no border | Optional services (grey fill) |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner or beside a label | What the box or item is |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used.

## Microsoft Learn references

No Microsoft reference architecture covers hosting at home or on a player's own computer; the diagram rules still apply.

- [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams), Azure Well-Architected Framework: the diagram rules these pages follow.
- [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/).
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) and their terms.
