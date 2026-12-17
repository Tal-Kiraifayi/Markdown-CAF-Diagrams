# MC Doggo Mod: outside the home, different computer

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Server Self Hoster | Outside the home, different computer.** One of five hosting cases; all five are compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [On the player's PC or laptop](../mc-doggo-player-pc/README.md) · [At home, separate computer](../mc-doggo-server-at-home/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md) · [CSP/community bulk host](../mc-doggo-cloud-bulk-host/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![MC Doggo Mod: outside the home, different computer. The owner's desktop at home is used for development only: Claude Code sessions and the Codex app build and review through a public GitHub repository and call the AI model APIs. The test servers run on the owner's own hardware in a leased rack at a colocation facility, inside a game-server VLAN behind the colo edge firewall, reached from the home lab over a site-to-site VPN that carries admin and manual-test traffic; they fetch builds from main over outbound HTTPS. A rented dedicated server at a hosting provider runs the public game server: players connect from the internet on the game port only, behind the provider's DDoS filtering, and the owner administers it over its own VPN. The release workflow publishes the Paper and NeoForge JARs to GitHub Releases. Network values are placeholders.](diagram.svg)

## Flows

1. The owner sets direction through the Claude Code sessions on the desktop, which is used for development only.
2. Codex builds and pushes a branch, then opens a pull request.
3. Actions CI runs on the pull request.
4. The TPM/ORC session reviews and comments "reviewed OK &lt;head SHA&gt;".
5. Codex merges only on green CI plus that comment.
6. The test servers on the owner's hardware in the colocation facility fetch the build from main (outbound HTTPS).
7. Manual tests run from the game client at home to the colo test servers, inside the site-to-site VPN.
8. The release workflow publishes the JARs; the rented public server installs the release and players download the JAR.
9. Players join the rented public game server: only the game port is open inbound. The owner administers it over its own VPN.

## Network and firewall

Placeholders stand for real values, which are never written here: `<home LAN>`, `<game VLAN>`, `<colo subnet>`, `<game port>`, `<vpn port>` and similar. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Desktop (home LAN) | AI APIs, GitHub | HTTPS, TCP 443 | Outbound | Development | Home edge firewall |
| Home edge router | Colo edge firewall | Site-to-site VPN, UDP `<vpn port>` | Both ways, inside the tunnel | Admin and manual tests | Both edges: the VPN only, from `<home public IP>` |
| Game client (home LAN) | Colo test servers (game VLAN) | Minecraft, TCP `<game port>` (default 25565), inside the VPN | Home to colo | Manual tests | Colo edge firewall; inter-VLAN rule |
| Colo test servers | GitHub, main | HTTPS, TCP 443 | Outbound | Fetch the build | Colo edge firewall |
| Players (internet) | Rented dedicated server | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play | Provider edge firewall and DDoS filtering |
| Owner (home) | Rented dedicated server | VPN, UDP `<vpn port>` | Inbound | Admin, deploys | Provider firewall; no admin port open to the internet |
| Internet | Colo network `<colo subnet>` | Anything else | Inbound | None | Colo edge firewall (default deny) |
| Rented dedicated server | GitHub Releases | HTTPS, TCP 443 | Outbound | Install the release | Provider firewall |

Recommended settings:

- Default deny inbound on every edge (home, colo, provider).
- Admin only over a VPN; no SSH, RDP or management port open to the internet.
- The test servers in a game-server VLAN behind the colo edge firewall; only the site-to-site VPN reaches them.
- The public server forwards only the game port, behind the provider's DDoS filtering.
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

DDoS options differ by provider type; spike [#3](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/3) compares them.

## Cost

A colocation or provider quote, which this page does not estimate. Spike [#3](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/3) builds the cost models (rack space, power, bandwidth, hardware amortisation, rental). This case suits community hosts who want their own hardware or a fixed monthly rental.

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work flow, one way |
| Dashed black line with an arrowhead | Model API calls |
| Dotted line with an arrowhead | Game or secret traffic (dotted) |
| Thick blue line | VPN tunnel (thick blue) |
| Black circle with a white number | Step, described on the page |
| Box with a dashed grey border | Physical site (dashed grey) |
| Box with a long-dashed grey border | Internet and SaaS (long dashes) |
| Box with a solid grey border | Host or hosted service (solid grey) |
| Box with a short-dashed light blue border | Network or VLAN (light blue dashes) |
| Narrow box with a red border and light red fill | Firewall on a boundary (red fill) |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner | What the box is (building: a site; desktop tower: a machine; globe: internet; others: the Azure service) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub, the AI APIs and any DDoS proxy are shown with generic icons.
