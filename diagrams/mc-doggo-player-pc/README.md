# MC Doggo Mod: on the player's PC or laptop

Version 0.2 (prototype), 2026-12-16. Built from [diagram.toml](diagram.toml) by [tools/build_diagram.py](../../tools/build_diagram.py); do not edit `diagram.svg` by hand.

**Minecraft Player Self Hoster | On the player's PC or laptop.** One of five public hosting cases, compared in [docs/hosting-paths.md](../../docs/hosting-paths.md). Other cases for MC Doggo Mod: [At home, basic home network](../mc-doggo-server-at-home-basic/README.md) · [At home, pro enthusiast](../mc-doggo-server-at-home-pro/README.md) · [Outside the home, different computer](../mc-doggo-server-outside-home/README.md) · [Cloud lab (experimenter)](../mc-doggo-cloud-lab/README.md).

MC Doggo Mod assigns 25 breeds and three roles (Companion, Service, Working) to vanilla wolves in Minecraft: Java Edition, as a Paper plugin and a NeoForge mod on one shared Java core and breed catalog.

You run the server on the same computer you play on. It costs nothing extra; it uses your computer's memory and processor.

![MC Doggo Mod: on the player's PC or laptop. The player downloads the MC Doggo plugin (Paper) or mod (NeoForge) from GitHub Releases, starts a Paper or NeoForge server with Java 25 on the same Windows, macOS or Linux machine they play on, and joins it from Minecraft on localhost. Friends outside the house can join only if the home router forwards one port to this machine; the page links to how.](diagram.svg)

## Steps

1. **Install.** Install Java 25 ([Adoptium](https://adoptium.net/) is one free source) and download the MC Doggo release from the project's GitHub Releases page: the plugin for Paper, or the mod for NeoForge.
2. **Start the server.** Follow [Paper's getting-started guide](https://docs.papermc.io/paper/getting-started) or [NeoForge's server guide](https://docs.neoforged.net/user/docs/server/), put the plugin or mod where the guide says, and start it. If your computer asks whether Java may use the network, allow it on private (home) networks only.
3. **Join.** In Minecraft, open Multiplayer, add a server with the address `localhost`, and join. Others in your home join with this computer's home address.

Friends outside the house: they need one port forward on your home router; see [friends outside the house](../../docs/player-self-host.md#friends-outside-the-house).

## Will my computer cope?

| What runs | Memory (RAM) | Status |
|---|---|---|
| Minecraft alone | 8 GB minimum (12 GB with integrated graphics), 16 GB recommended | Verified ([Minecraft system requirements](https://www.minecraft.net/en-us/store/minecraft-java-bedrock-edition-pc)) |
| A Paper server | 6–10 GB for the server itself | Verified ([PaperMC](https://docs.papermc.io/paper/aikars-flags)) |
| Playing plus one server | about 22–26 GB in all, so a 32 GB computer | Estimate |

Only a gaming-class computer fits this case. If yours has less, the [at-home basic case](../mc-doggo-server-at-home-basic/README.md) puts the server on a second computer.

## Questions to work through for your setup

Take these to a search engine or an AI assistant along with the details of your own setup.

- How much memory (RAM) does my computer have, and how much is free while I play?
- Do I want Paper (the plugin) or NeoForge (the mod)?
- Is Java 25 installed, and how do I check which Java version runs?
- Will friends outside my house join, or only people at home?
- Will my computer stay on, and not go to sleep, while friends play?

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
