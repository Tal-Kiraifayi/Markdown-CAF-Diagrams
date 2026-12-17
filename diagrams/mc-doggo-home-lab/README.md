# MC Doggo Mod: home-lab operation

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition 26.3. A Paper plugin and a NeoForge mod share one Java core and breed catalog, and each release is published as GitHub release JARs, one per platform. This diagram draws how the mod is built, reviewed, tested and released from a home lab, using the same landing zone thinking as the [Hallonia home lab diagram](../hallonia-home-lab/README.md): boundaries, a host, groups of workloads, and the network edge.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![MC Doggo Mod as a home-lab operation: on a Windows 11 host in the home LAN, the Codex app builds and opens pull requests on a public GitHub repository, a Claude Code TPM/ORC session reviews them, Actions CI runs, and Codex merges on green CI plus the review comment; the test server is deployed from main and a Screen tester session drives the game client; the release workflow publishes a Paper JAR and a NeoForge JAR that players install. Every crossing of the edge firewall is outbound HTTPS; inbound is denied.](diagram.svg)

## Flows

1. The owner sets direction through the TPM/ORC session.
2. Codex builds and pushes a branch to the GitHub repository, then opens a pull request.
3. Actions CI (`ci` workflow) runs on the pull request.
4. The Claude TPM/ORC session reviews the pull request and comments "reviewed OK &lt;head SHA&gt;".
5. Codex merges only on green CI plus that comment.
6. The Doggo test server is deployed from main. It is kept separate from Hallonia's test server until joint compatibility testing.
7. The Screen tester session runs the manual cases on the game client, which connects to the test server.
8. The `release` workflow publishes the Paper JAR and the NeoForge JAR to GitHub Releases, and players install them.

Also shown:

- The Codex app calls the OpenAI API (Codex models); the Claude Code sessions call the Anthropic API (Claude models).
- The scheduled `check-upstream` workflow watches for new Minecraft or NeoForge versions.
- The process records live in a separate private repository.

## Network and firewall

Placeholders stand for real values, which are never written here: `<home LAN>` is the home network's address range.

| From | To | Protocol and port | Direction | Why | Enforced at |
|---|---|---|---|---|---|
| Codex app (home LAN) | OpenAI API | HTTPS, TCP 443 | Outbound | Model calls | Edge firewall (outbound rule) |
| Claude Code sessions (home LAN) | Anthropic API | HTTPS, TCP 443 | Outbound | Model calls | Edge firewall (outbound rule) |
| Codex app, TPM/ORC session | GitHub | HTTPS, TCP 443 | Outbound | Push branches, pull requests, review comments | Edge firewall (outbound rule) |
| Test server deploy (home LAN) | GitHub, main | HTTPS, TCP 443 | Outbound, started from inside | Fetch the build from main | Edge firewall (outbound rule); nothing inbound is opened |
| Players (home LAN) | GitHub Releases | HTTPS, TCP 443 | Outbound | Download the release JAR | Edge firewall (outbound rule) |
| Players, game client (home LAN) | Test server (home LAN) | Minecraft, TCP `<game port>` (default 25565) | Inside the LAN only | Play and manual tests | Host firewall on the test server |
| Internet | Home LAN | Any | Inbound | None: no ports forwarded | Edge firewall (default deny) |

Recommended settings:

- Default deny inbound at the edge.
- Forward only the game port, and only to the game server, if players outside the home ever need to join. In this picture none do, so nothing is forwarded.
- Admin over a VPN only; no admin ports open to the internet.
- Isolate the game server from the rest of the home LAN (a VLAN or DMZ) once it accepts players from outside.
- An outbound allowlist where practical (GitHub and the two AI APIs).
- Logging at the edge.

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work flow, one way, in the arrow's direction |
| Dashed black line with an arrowhead | Calls to a model API |
| Black circle with a white number | Step, described under Flows (a step with two arrows has a number on each) |
| Small grey text on a line | What crosses there: purpose, protocol and direction |
| Box with a dashed grey border | Home lab (on-premises) |
| Box with a long-dashed grey border | Internet and SaaS |
| Box with a solid grey border | A host machine or a hosted service (the Windows 11 host, the GitHub repository, GitHub Releases) |
| Box with a dashed blue border | A network boundary (the home LAN) |
| Narrow box with a red border and light red fill | A firewall on a boundary; the router icon above it names the device |
| Grey box without a border | A group of related parts |
| Small icon on a box corner | What the box is (building: on-premises; desktop tower: host; globe: internet; code: repository; tag: releases) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and two Fluent UI System Icons (server and router; MIT licence), embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub and the AI APIs are shown with generic icons.
