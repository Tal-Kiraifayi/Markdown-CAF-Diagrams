# Player self-host: running the server on the machine you play on

Status: **first draft** for spike [#2](https://github.com/Tal-Kiraifayi/Markdown-CAF-Diagrams/issues/2). Status labels: **Verified** (checked against the source named), **Estimate** (worked out or generic, not measured), **Pending**. Figures will be Measured in the spike. Diagrams: [Project Hallonia](../diagrams/hallonia-player-pc/README.md), [MC Doggo Mod](../diagrams/mc-doggo-player-pc/README.md). All five hosting cases: [hosting-paths.md](hosting-paths.md).

## 1. Will the machine cope?

| Load | RAM | CPU | GPU | Disk | Status and source |
|---|---|---|---|---|---|
| Game client, minimum | 8 GB with a discrete GPU, 12 GB with integrated | 4 cores: i3-10100 or Ryzen 3 3100 | 2 GB VRAM | 2 GB | Verified: [Minecraft store page](https://www.minecraft.net/en-us/store/minecraft-java-bedrock-edition-pc) |
| Game client, recommended | 16 GB | i5-12400, Ryzen 5 5600 or M2 Pro | 6 GB VRAM | 4 GB | Verified: same page |
| Paper server | heap "at least 6-10GB, no matter how few players" | not published | none | not published | Verified: [PaperMC, Aikar's flags](https://docs.papermc.io/paper/aikars-flags) |
| NeoForge server | not published | not published | none | not published | Verified that no figure exists: [NeoForge server docs](https://docs.neoforged.net/user/docs/server/) |
| Playing plus one server | about 22-26 GB in all, so a 32 GB machine | | | | Estimate |
| Playing plus both servers | more than that | | | | Estimate; Pending measurement |

Paper needs **Java 25** (Verified: [PaperMC getting started](https://docs.papermc.io/paper/getting-started)).

## 2. The game port

Minecraft: Java Edition servers listen on **TCP 25565** by default (Verified: Mojang's server download page and the NeoForge server docs). Friends on the same home network join on the machine's LAN address; friends outside need the router to forward the port.

## 3. Let the port through the OS firewall

All Verified against the linked documentation; replace 25565 if you changed the port.

- **Windows 11** (PowerShell as administrator; [New-NetFirewallRule](https://learn.microsoft.com/powershell/module/netsecurity/new-netfirewallrule)):
  ```
  New-NetFirewallRule -DisplayName "Minecraft server" -Direction Inbound -Protocol TCP -LocalPort 25565 -Action Allow -Profile Private
  ```
- **macOS**: the built-in firewall allows by application, not by port. In System Settings, Network, Firewall, Options, add the Java runtime that runs the server and set it to allow incoming connections ([Apple: change Firewall settings](https://support.apple.com/guide/mac-help/mh11783)).
- **Ubuntu** (ufw; [Ubuntu Server firewall docs](https://ubuntu.com/server/docs/how-to/security/firewalls/)):
  ```
  sudo ufw allow 25565/tcp
  ```
- **Fedora, RHEL and others with firewalld** ([firewall-cmd man page](https://firewalld.org/documentation/man-pages/firewall-cmd.html)):
  ```
  sudo firewall-cmd --permanent --add-port=25565/tcp
  sudo firewall-cmd --reload
  ```

## 4. Router: reservation and port forward (Estimate: steps differ by router)

1. Give the machine a **DHCP reservation**, so its LAN address never changes.
2. Add a **port forward**: TCP 25565 from the internet to that LAN address only.
3. Find the home's public address (the router's status page) and give it to friends outside.
4. Turn the forward off when you are not hosting.

## 5. CGNAT: when a port forward cannot work

If the router's internet-side (WAN) address is in **100.64.0.0/10**, the ISP uses carrier-grade NAT (Verified: [RFC 6598](https://www.rfc-editor.org/rfc/rfc6598)): the public address is shared with other customers and no forward on your router can reach you. Options: ask the ISP for a public IPv4 address, use IPv6 if every player has it, use a tunnel or VPN service, or pick another hosting case.

## 6. NAT loopback: joining your own server by its public address

From inside the home, connecting to the home's public address only works if the router supports NAT loopback, also called hairpinning (Verified: [RFC 4787](https://www.rfc-editor.org/rfc/rfc4787)). Many home routers do not. Workarounds:

- Join on the **LAN address** (or `localhost` on the hosting machine).
- **Hosts file**: map the server's name to its LAN address on each machine in the home (`C:\Windows\System32\drivers\etc\hosts` on Windows, `/etc/hosts` on macOS and Linux), as a line `<server LAN address> <server name>`.
- **Pi-hole local DNS record**: in Pi-hole v6 the `dns.hosts` setting holds local records in the same form, for every device that uses the Pi-hole (Verified: [Pi-hole FTLDNS configuration](https://docs.pi-hole.net/ftldns/configfile/); the Pi-hole FAQ explains the order in which local records are answered). Friends outside keep using the public name.

## Sources

- Minecraft store page, system requirements: https://www.minecraft.net/en-us/store/minecraft-java-bedrock-edition-pc
- PaperMC: https://docs.papermc.io/paper/getting-started and https://docs.papermc.io/paper/aikars-flags
- NeoForge server docs: https://docs.neoforged.net/user/docs/server/
- RFC 4787 (NAT behaviour, hairpinning) and RFC 6598 (shared address space for CGNAT)
- Pi-hole FTLDNS configuration: https://docs.pi-hole.net/ftldns/configfile/
- Windows, macOS, Ubuntu and firewalld firewall documentation, linked in section 3
