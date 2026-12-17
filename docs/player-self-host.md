# Player self-host: the server on the computer you play on

Notes for the player case. Diagrams: [Project Hallonia](../diagrams/hallonia-player-pc/README.md), [MC Doggo Mod](../diagrams/mc-doggo-player-pc/README.md). All cases: [hosting-paths.md](hosting-paths.md). A starting point, not a how-to: no support is offered, and you're responsible for your own setup, security and costs.

Status labels: **Verified** (checked against the source named), **Estimate** (worked out, not measured).

## Will the computer cope?

| What runs | Memory (RAM) | Status and source |
|---|---|---|
| Minecraft alone, minimum | 8 GB (12 GB with integrated graphics) | Verified: [Minecraft system requirements](https://www.minecraft.net/en-us/store/minecraft-java-bedrock-edition-pc) |
| Minecraft alone, recommended | 16 GB | Verified: same page |
| Paper server | heap of 6–10 GB | Verified: [PaperMC](https://docs.papermc.io/paper/aikars-flags) |
| NeoForge server | no published figure | Verified that none exists: [NeoForge server docs](https://docs.neoforged.net/user/docs/server/) |
| Playing plus one server | about 22–26 GB, so a 32 GB computer | Estimate |

Paper needs Java 25 ([PaperMC getting started](https://docs.papermc.io/paper/getting-started)).

## Let the game port through the computer's firewall

Minecraft servers use TCP 25565 by default. One line per system, with the vendor's guide:

- **Windows 11:** allow Java on private networks when Windows asks, or add an inbound rule ([Microsoft: firewall and network protection](https://support.microsoft.com/windows/firewall-and-network-protection-in-the-windows-security-app-ec0844f7-aebd-0583-67fe-601ecf5d774f)).
- **macOS:** allow incoming connections for the Java runtime ([Apple: change Firewall settings](https://support.apple.com/guide/mac-help/mh11783)).
- **Ubuntu:** allow 25565/tcp in ufw ([Ubuntu firewall docs](https://ubuntu.com/server/docs/how-to/security/firewalls/)).
- **Fedora, RHEL and other firewalld systems:** add port 25565/tcp ([firewall-cmd](https://firewalld.org/documentation/man-pages/firewall-cmd.html)).

## Friends outside the house

- The home router needs one **port forward**: TCP 25565 to this computer only. Steps differ by router: search your router's or ISP's help pages for "port forwarding". Turn it off when you're not hosting.
- If the router's internet-side address is in 100.64.0.0/10, the ISP uses carrier-grade NAT ([RFC 6598](https://www.rfc-editor.org/rfc/rfc6598)) and no port forward can reach you: ask the ISP, or pick another hosting case.
- Inside the home, join on the computer's home address (or `localhost` on the computer itself), not the public address.
