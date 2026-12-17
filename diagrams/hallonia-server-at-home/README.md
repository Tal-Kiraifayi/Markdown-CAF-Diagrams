# Project Hallonia: at home, separate computer

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Server Self Hoster | At home, separate computer.** One of five hosting cases; all five are compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for Project Hallonia: [On the player's PC or laptop](../hallonia-player-pc/README.md) · [Outside the home, different computer](../hallonia-server-outside-home/README.md) · [Cloud lab (experimenter)](../hallonia-cloud-lab/README.md) · [CSP/community bulk host](../hallonia-cloud-bulk-host/README.md).

Project Hallonia is AI-directed companion bots for Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![Project Hallonia: at home, separate computer. The owner's Windows 11 desktop in the home LAN does development: Claude Code sessions and the Codex app build and review through a public GitHub repository and call the AI model APIs, and the game client runs there for manual tests. A separate server machine, Linux or Windows with Java 25, sits in a game-server VLAN or DMZ and runs the Paper and NeoForge servers, one or both; it fetches builds from main over outbound HTTPS. The edge router forwards only the game port, only to the server machine; the VLAN may not open connections into the home LAN, and admin from outside the home is over a VPN only. The owner reads secrets from Azure Key Vault, owner only. Network values are placeholders.](diagram.svg)

## Flows

1. The owner sets direction through the Claude Code sessions on the desktop, which does development and runs the game client.
2. Builders push branches and open a pull request.
3. Actions CI runs on the pull request.
4. Codex, the second reviewer, reviews the pull request.
5. Branch protection gates the merge to main.
6. The server machine, in its own VLAN or DMZ, fetches the build from main over outbound HTTPS and runs the Paper and NeoForge servers, either one or both together.
7. Manual tests run from the game client on the desktop to the server machine, LAN to VLAN.
8. Players on the internet join on the home's public address; the router forwards only the game port, only to the server machine.

## Network and firewall

Placeholders stand for real values, which are never written here: `<home LAN>`, `<game VLAN>`, `<colo subnet>`, `<game port>`, `<vpn port>` and similar. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Desktop (home LAN): Claude Code sessions | Anthropic API | HTTPS, TCP 443 | Outbound | Model calls | Edge firewall (outbound rule) |
| Desktop (home LAN): sessions and Codex app | GitHub | HTTPS, TCP 443 | Outbound | Push branches, pull requests, reviews | Edge firewall (outbound rule) |
| Owner (home LAN) | Azure Key Vault | HTTPS, TCP 443 | Outbound | Read secrets, owner only | Edge firewall; Entra ID sign-in |
| Server machine (game VLAN) | GitHub, main | HTTPS, TCP 443 | Outbound, started from inside | Fetch the build | Edge firewall; nothing inbound opened for it |
| Game client (home LAN) | Server machine (game VLAN) | Minecraft, TCP `<game port>` (default 25565) | LAN to VLAN | Manual tests | Inter-VLAN rule on the router; host firewall |
| Desktop (home LAN) | Server machine (game VLAN) | SSH, TCP 22, or RDP, TCP 3389 (defaults) | LAN to VLAN | Admin | Inter-VLAN rule: from the LAN only |
| Server machine (game VLAN) | Home LAN | Any | VLAN to LAN | None | Inter-VLAN rule (deny) |
| Players (internet) | Home public address, forwarded to the server machine | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play | Edge router: port forward to the server machine only |
| Owner, away from home | Edge router | VPN, UDP `<vpn port>` | Inbound | Admin from outside | Edge router VPN server; nothing else forwarded |
| Internet | Home LAN or game VLAN | Anything else | Inbound | None | Edge firewall (default deny) |

Recommended settings:

- Default deny inbound at the edge.
- Forward only the game port, and only to the server machine.
- Put the server machine in its own VLAN or DMZ: the LAN may reach it, it may not open connections into the LAN.
- Admin from the LAN, or over the router's VPN from outside; never forward SSH or RDP.
- An outbound allowlist where practical (GitHub, the AI APIs, the game's own services).
- Logging at the edge, kept long enough to look back at an incident.
- A DHCP reservation or static address for the server machine, and dynamic DNS if the home's public address changes (spike [#3](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/3)).

## Cost and sizing

It's free: you own the hardware. (Electricity isn't quoted because local prices vary too much.) Spike [#3](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/3) curates the hardware and any optional paid services, such as dynamic DNS or a VPN. For comparison, the same server on Azure: B2ms (one server) about **$18-69 a month** and B4ms (both servers) about **$33-134 a month**, play hours only to 24/7 (estimates from Azure's published prices, East US, 2026-12-16; current prices: [Linux VM pricing](https://azure.microsoft.com/pricing/details/virtual-machines/linux/) and the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/); see the [cloud lab](../hallonia-cloud-lab/README.md) quotes).

- The machine runs either server or both together.
- Paper recommends a heap of "at least 6-10GB, no matter how few players" ([PaperMC, Aikar's flags](https://docs.papermc.io/paper/aikars-flags)); Paper needs Java 25 ([getting started](https://docs.papermc.io/paper/getting-started)). NeoForge publishes no RAM figure.
- The home's **upload** speed, not download, limits how many players from outside can join.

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
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner | What the box is (building: a site; desktop tower: a machine; globe: internet; others: the Azure service) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub, the AI APIs and any DDoS proxy are shown with generic icons.
