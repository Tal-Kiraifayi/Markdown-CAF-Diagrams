# MC Doggo Mod: on the player's PC or laptop

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Player Self Hoster | On the player's PC or laptop.** One of five hosting cases; all five are compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [At home, separate computer](../mc-doggo-server-at-home/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md) · [CSP/community bulk host](../mc-doggo-cloud-bulk-host/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![MC Doggo Mod: on the player's PC or laptop. One player's own Windows 11, macOS or Linux machine runs the game client and a Paper or NeoForge server side by side, with Java 25. The player downloads the MC Doggo plugin (Paper) or mod (NeoForge) from GitHub Releases over outbound HTTPS. The client joins on localhost; friends on the home LAN join on the PC's LAN address once the OS firewall allows the game port. Friends on the internet need the home router to forward the game port to this PC only; that cannot work behind carrier-grade NAT, and joining on the public address from inside the home needs NAT loopback. Network values are placeholders.](diagram.svg)

## Flows

1. The player downloads the release JAR and starts a Paper or a NeoForge server on the same PC or laptop that runs the game.
2. The game client joins the local server on localhost.
3. Friends on the home LAN join on the PC's LAN address; the OS firewall must allow the game port in.
4. Friends on the internet join on the home's public address. The router forwards only the game port, only to this PC. Behind CGNAT this cannot work.

## Network and firewall

Placeholders stand for real values, which are never written here: `<home LAN>`, `<game VLAN>`, `<colo subnet>`, `<game port>`, `<vpn port>` and similar. 25565 is Minecraft's default game port.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Game client (same machine) | Local server | TCP `<game port>` on localhost | Inside the machine | The player plays | Nothing to open |
| Friends on the home LAN | The player's machine | Minecraft, TCP `<game port>` (default 25565) | Inside the LAN | Play | OS firewall on the machine: allow the game port in |
| The player's machine | GitHub Releases | HTTPS, TCP 443 | Outbound | Download the release JAR | Home router (outbound) |
| Friends on the internet | Home public address, forwarded to the machine | Minecraft, TCP `<game port>` (default 25565) | Inbound | Play from outside the home | Home router: port forward to this machine only; OS firewall |
| Internet | Home LAN | Anything else | Inbound | None | Home router (default deny) |

Recommended settings:

- Default deny inbound at the home router (the normal setting).
- Forward only the game port, and only to this machine, and only while friends outside the home need it. Give the machine a DHCP reservation so the forward keeps pointing at it.
- Allow the game port in the OS firewall on the private (home) network profile only.
- No admin or remote-desktop port forwarded.
- Turn the forward off when the server is not running.

## Cost: what it takes from the machine

No financial cost beyond the machine the player already has; the cost is the machine's resources. Status labels: **Verified** (from the vendor's page), **Estimate** (worked out, not measured), **Pending** (no figure yet; spike [#2](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/2) will measure it).

| Load | RAM | CPU | Disk | Status |
|---|---|---|---|---|
| Game client alone, minimum | 8 GB with a discrete GPU, 12 GB with integrated graphics | 4 cores (i3-10100 or Ryzen 3 3100); GPU with 2 GB VRAM | 2 GB | Verified (Minecraft store page) |
| Game client alone, recommended | 16 GB | i5-12400, Ryzen 5 5600 or M2 Pro; GPU with 6 GB VRAM | 4 GB | Verified (Minecraft store page) |
| Paper server alone | heap "at least 6-10GB, no matter how few players" | no figure published | no figure published | Verified (PaperMC docs); CPU and disk Pending |
| NeoForge server alone | no figure published | no figure published | no figure published | Pending |
| Paper and NeoForge together | more than Paper alone | | | Pending |
| Playing plus one server | about 22-26 GB in all, so a 32 GB machine | | | Estimate; to be Measured in [#2](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/2) |
| Playing plus both servers | more than 32 GB | | | Estimate; to be Measured in [#2](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/2) |

Both need Java 25 for Paper (PaperMC getting-started page). Only a gaming-class machine fits this case; a laptop that meets only the client minimum does not.

Setup steps for each OS (firewall rule, port forward, NAT loopback workarounds with a hosts file or Pi-hole) are in [docs/player-self-host.md](../../docs/player-self-host.md), a first draft for spike [#2](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/2).

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Download, one way |
| Dotted line with an arrowhead | Game traffic (dotted) |
| Black circle with a white number | Step, on the page |
| Box with a dashed grey border | Home (dashed grey) |
| Box with a long-dashed grey border | Internet (long dashes) |
| Box with a solid grey border | Machine or service |
| Box with a short-dashed light blue border | Network (light blue) |
| Narrow box with a red border and light red fill | Firewall (red fill) |
| Small grey text on a line or border | What crosses there: purpose, protocol and direction |
| Small icon on a box corner | What the box is (building: a site; desktop tower: a machine; globe: internet; others: the Azure service) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub, the AI APIs and any DDoS proxy are shown with generic icons.
