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

# MC Doggo Mod: outside the home, different computer

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Server Self Hoster | Outside the home, different computer.** One of five public hosting cases, compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, basic home network](../mc-doggo-server-at-home-basic/README.md) · [At home, pro enthusiast](../mc-doggo-server-at-home-pro/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

For community hosts: the servers run away from home, on your own hardware in a colocation facility (colo), on a rented dedicated server, or on a VPS. Admin over WireGuard with admin ports closed to the internet; the provider's edge firewall and DDoS filtering in front; only the game port open.

![MC Doggo Mod: outside the home, different computer. The owner's desktop at home is used for development only: Claude Code sessions and the Codex app build and review through a public GitHub repository and call the AI model APIs. The test servers run on the owner's own hardware in a leased rack at a colocation facility, inside a game-server VLAN behind the colo edge firewall, reached from the home lab over a WireGuard site-to-site tunnel that carries admin and manual-test traffic; they fetch builds from main over outbound HTTPS. A rented dedicated server or VPS at a hosting provider runs the public game server on a static public IP: players connect from the internet on the game port only, through the provider's DDoS filtering, and the owner administers it over WireGuard. Fee boundaries are marked: at the colo the owner's hardware is free and the facility charges for space, power and network; the rented server or VPS is on the provider's price list. The release workflow publishes the Paper and NeoForge JARs to GitHub Releases. Network values are placeholders.](diagram.svg)

## Flows

1. The owner sets direction through the Claude Code sessions on the desktop, which is used for development only.
2. Codex builds and pushes a branch, then opens a pull request.
3. Actions CI runs on the pull request.
4. The TPM/ORC session reviews and comments "reviewed OK &lt;head SHA&gt;".
5. Codex merges only on green CI plus that comment.
6. The test servers on the owner's hardware in the colocation facility fetch the build from main (outbound HTTPS).
7. Manual tests run from the game client at home to the colo test servers, inside the WireGuard tunnel.
8. The release workflow publishes the JARs; the rented public server installs the release and players download the JAR.
9. Players join the rented public game server: only the game port is open inbound. The owner administers it over WireGuard.

## Network and firewall

Placeholders stand for real values: `<home LAN>`, `<game VLAN>`, `<colo subnet>`, `<game port>`, `<vpn port>`. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Desktop (home LAN) | AI APIs, GitHub | HTTPS, TCP 443 | Outbound | Development | Home edge firewall |
| Home edge router | Colo edge firewall | WireGuard site-to-site, UDP `<vpn port>` | Both ways, inside the tunnel | Admin and manual tests | Both edges: WireGuard only, from `<home public IP>` |
| Game client (home LAN) | Colo test servers (game VLAN) | Minecraft, TCP `<game port>` (default 25565), inside the WireGuard tunnel | Home to colo | Manual tests | Colo edge firewall; inter-VLAN rule |
| Colo test servers | GitHub, main | HTTPS, TCP 443 | Outbound | Fetch the build | Colo edge firewall |
| Players (internet) | Rented dedicated server or VPS | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play | Provider edge firewall and DDoS filtering |
| Owner (home) | Rented dedicated server or VPS | WireGuard, UDP `<vpn port>` | Inbound | Admin, deploys | Provider firewall; no admin port open to the internet |
| Internet | Colo network `<colo subnet>` | Anything else | Inbound | None | Colo edge firewall (default deny) |
| Rented dedicated server or VPS | GitHub Releases | HTTPS, TCP 443 | Outbound | Install the release | Provider firewall |

Key settings:

- Default deny inbound on every edge (home, colo, provider).
- Admin only over WireGuard; no SSH, RDP or management port open to the internet.
- Only the game port open on the public server, behind the provider's DDoS filtering, on a static public IP.
- An outbound allowlist where practical; logging at each edge.

## Shared responsibility

Who owns each layer under each model ("Owner" is the person running the servers).

| Layer | Colocation (owner's hardware in a leased rack) | Rented dedicated server | Rented VM (VPS) |
|---|---|---|---|
| Facility (building, cooling, physical security) | Provider | Provider | Provider |
| Power and network to the rack or port | Provider | Provider | Provider |
| Hardware (servers, disks, firewall appliance) | Owner | Provider | Provider |
| Virtualisation | Not used, or owner | Not used | Provider |
| Operating system and patches | Owner | Owner (provider supplies the image) | Owner |
| Application (Paper, NeoForge, the plugin or mod) | Owner | Owner | Owner |
| Data (worlds, backups) | Owner | Owner | Owner |
| Edge firewall rules | Owner | Owner, with the provider's filtering in front | Owner (provider firewall or the OS) |
| DDoS protection | Whatever the colo's upstream offers (ask) | Usually the provider's network filtering | Usually the provider's network filtering |

## Cost

**Colo: your hardware is free; you pay the facility's fees from its own quote. Rented dedicated server or VPS: see the provider's published price list.**

- DDoS filtering depends on the provider: ask what is included and where it sits.
- A provider snapshot doesn't replace your own off-site backup.
- Test upgrades on a copy before the live server.

## Questions to work through for your setup

Take these to a search engine or an AI assistant along with the details of your own setup.

- Do I own hardware worth colocating, or is renting a dedicated server or VPS simpler?
- What does the colo's quote cover (rack space, power, bandwidth, remote hands)?
- What DDoS filtering does the provider include, and at which point?
- Where does my off-site backup live, outside the provider?
- How will I test an upgrade on a copy before the live server?
- Who holds the WireGuard keys, and how are they rotated?

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work flow, one way |
| Dashed black line with an arrowhead | Model API calls |
| Dotted line with an arrowhead | Game or secret traffic (dotted) |
| Thick blue line | WireGuard tunnel (thick blue) |
| Black circle with a white number | Step, described on the page |
| Box with a dashed grey border | Physical site (dashed grey) |
| Box with a long-dashed grey border | Internet and SaaS (long dashes) |
| Box with a solid grey border | Host or hosted service (solid grey) |
| Box with a short-dashed light blue border | Network or VLAN (light blue dashes) |
| Narrow box with a red border and light red fill | Firewall on a boundary (red fill) |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner or beside a label | What the box or item is |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used.

## Microsoft Learn references

No Microsoft reference architecture covers hosting at home or on a player's own computer; the diagram rules still apply.

- [Architecture design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams), Azure Well-Architected Framework: the diagram rules these pages follow.
- [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/).
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) and their terms.
