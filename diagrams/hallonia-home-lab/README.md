# Project Hallonia as a self-hosted home lab

Version 0.1 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

A cloud is not that different from on-premises in this regard: the same landing zone thinking (boundaries, a host, groups of workloads, identity and secrets kept apart) fits a home lab. This diagram draws Project Hallonia that way, with one Windows 11 desktop as the host.

This is a simplified picture: it shows the main parts and flows, not every session, check or setting.

![Project Hallonia as a home lab: on a Windows 11 host, Claude Code sessions build the project and push to a public GitHub repository, where CI checks, a review bot and Codex review the pull request and branch protection gates the merge to main; the Paper test server is redeployed from main and players on the home network connect to the test servers; the sessions call the Anthropic API; the owner reads secrets from an Azure Key Vault after signing in with Entra ID.](diagram.svg)

## Flows

1. The owner gives direction to the decision desk and the orchestrator.
2. Builders work in their own git worktrees and push branches to the GitHub repository, opening a pull request.
3. Actions CI runs the checks on the pull request: build and unit tests, the NeoForge build and a secret scan.
4. The review bot and Codex, the second reviewer, review the pull request.
5. Branch protection gates the merge to main: the checks must be green and the owner or the decision desk must give the go.
6. The Paper test server is redeployed from main.
7. Players on the home network connect to the test servers. The server tier works with unmodded clients; the client tier needs the mod.

Also shown:

- The Claude Code sessions call the Anthropic API (Claude models).
- The owner signs in with Entra ID and retrieves secrets from Key Vault, which has owner-only data access. Agents never see secret values.
- The game client on the host is used for manual tests against the test servers.

## Legend

| Shape | Meaning |
|---|---|
| Solid black line with an arrowhead | Work flow, one way, in the arrow's direction |
| Dashed black line with an arrowhead | Calls to the model API |
| Dotted black line with an arrowhead | Secret retrieval, by the owner only |
| Black circle with a white number | Step, described under Flows (a step with two arrows has a number on each) |
| Box with a dashed grey border | Home lab (on-premises) |
| Box with a long-dashed grey border | Internet and SaaS |
| Box with a solid grey border | A host machine or a hosted service (the Windows 11 host, the GitHub repository) |
| Grey box without a border | A group of related parts |
| Box with a solid blue border | Azure tenant |
| Box with a thin blue border | Azure subscription |
| Box with a dashed blue border | Resource group |
| Small icon on a box corner | What the box is (building: on-premises; desktop tower: host; globe: internet; code: repository; key: subscription; cube: resource group) |

## Icons

Microsoft Azure icons (V25), Microsoft 365 icons and the Microsoft Entra ID icon, embedded unchanged. Listed with their source paths and SHA-256 hashes in [icons/manifest.csv](../../icons/manifest.csv). The icons are Microsoft's, used under Microsoft's terms for each icon set (for Azure, the [Azure icon terms](https://learn.microsoft.com/azure/architecture/icons/)), and are not covered by this repository's license. No third-party logos are used: GitHub and the Anthropic API are shown with generic icons.

Layout and style follow the [hub-and-spoke diagram](../hub-spoke-expressroute/README.md) in this repository.
