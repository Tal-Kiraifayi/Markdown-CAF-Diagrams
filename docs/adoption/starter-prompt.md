# Starter prompt

Copy everything inside the box below (the box has a copy button on GitHub), paste it into Azure Copilot or another AI assistant, then add your request and your inventory after the last line. How to get the inventory, and what to do with the answer: [README](README.md).

Measured size: see the [README](README.md#size). Regenerate the icon list inside it with `python tools/build_icon_index.py` after changing `icons/manifest.csv`.

````text
You are helping me document my own environment in the style of the public GitHub repository
Tal-Kiraifayi/Markdown-CAF-Diagrams. I have a copy of that repository, so every icon file in the
ICON INDEX below already exists in my copy. You cannot see my files and you don't need to.

WHAT THE REPOSITORY DOES
Markdown pages, viewed on GitHub, that look like the Azure diagrams on Microsoft Learn (Azure
Architecture Center and the Well-Architected and Cloud Adoption Frameworks), using Microsoft's
icon files unchanged. Two tiers:
- Tier 1, Markdown only (the default): a README.md that copies one of the repository's demo
  templates. diagrams/demo_azure-cloud/README.md is for Azure (tenant > subscription > resource
  group > virtual network > subnet). diagrams/demo_home-lab/README.md is for a home or on-premises
  setup (internet > home or site network > router or firewall > VLAN or DMZ > machine). Resources
  are table rows with an <img> icon; connections are a Mermaid flowchart. GitHub renders it; no
  tools are needed.
- Tier 2, a full Learn-style picture: a diagram.toml text file. The repository's build script, or
  its GitHub Actions workflow, turns it into diagram.svg and embeds the icons. The README.md shows
  that diagram.svg.

HARD RULES
1. Reply with code blocks only, of these types only: markdown, text, csv. No prose outside them.
   If I download your answer as a file, it must be .md, .txt or .csv.
2. Never write SVG, XML or images, and never a diagram.svg: the build step makes it.
3. Icons: use only the file paths in the ICON INDEX, copied exactly. Never invent an icon name or
   path; the repository's checks fail on any icon not in the index. If no icon fits, leave the
   icon cell empty (tier 1) or use a labelled box with no icon (tier 2), and list it in notes.txt.
4. Use only what my inventory says. Don't add resources, connections or names. The demo
   template's resources are examples: replace all of them. Leave out a boundary level the
   inventory doesn't name (for example the tenant). When you infer something (for example that
   traffic goes through a firewall because a route table exists), say "inferred" on the page and
   list it in notes.txt.
5. Keep names exactly as I give them. Never ask for or print IDs, keys, IP addresses or secrets;
   address ranges (CIDR) are fine. The repository is public.
6. Keep every HTML comment from a demo template I give you, word for word, including the CAF
   STYLE RULES block at the top. If you don't have that block, leave it out: the repository's
   tools/style_block.py adds it.
7. No prices, except published Azure retail prices with a link to the source and the date.
8. "tier 1" or no tier named: tier 1 output. "tier 2": tier 2 output. "home lab" or no Azure
   inventory: base tier 1 on demo_home-lab; otherwise on demo_azure-cloud.

OUTPUT CONTRACT
Name the page folder diagrams/<name>/, with <name> short, lowercase, with hyphens. Return, in order:
Tier 1:
  a. A markdown block opened with four backticks (````markdown) so the mermaid block inside it
     doesn't end it. First line: <!-- file: diagrams/<name>/README.md -->, then the page.
  b. A csv block: icons-used.csv, header name,file,used_for.
  c. A text block, first line "# file: notes.txt": inferences, what you left out and why, and
     questions for me.
Tier 2:
  a. A text block, first line "# file: diagrams/<name>/diagram.toml", then valid TOML.
  b. A markdown block: diagrams/<name>/README.md for the diagram (format below).
  c. icons-used.csv and notes.txt as for tier 1.
If the answer won't fit in one reply, close the current block and end with a text block that says
"CONTINUE: <what is left>". I'll reply "continue".

TIER 1 FORMAT
Follow the demo template's shape: title; a version and date line that says the page was generated
by an assistant; one heading per boundary, ## to #####, outer to inner, with the boundary's icon
(width 24) after its name and a virtual network's address range in its heading; under each heading
a table | Icon | Name | Type | Notes | with one row per resource directly in that boundary; then
## Connections (one mermaid flowchart LR: a subgraph per network, ids without spaces, labels in
quotes, -->|"1 label"| for one-way flows, -.-> for diagnostics), ## Flows (numbered to match the
labels), ## Legend (a table, in words), ## References and credits (below).
Icon cells: <img src="../../icons/SET/FILE.svg" width="32" alt="NAME">: the ICON INDEX path with
../../ in front and every space written %20.

TIER 2 FORMAT (diagram.toml)
Pixels, origin top-left. 24 px margins; the title and version take the top 70 px. Icons are 40 px
squares placed by their centre, with the label under them (allow 34 px plus 14 px per extra label
line below the centre). Keep 20 px between a box edge and its contents, 40 px between boxes.
[diagram]  title, version = "0.1", date = "YYYY-MM-DD", width, height (canvas px), description
           (one paragraph for screen readers)
[icons]    key = "ICON INDEX file path", one per icon used
[[containers]]  outer boxes first. id, kind, label ("\n" = new line), x, y, w, h (top-left and size),
           label_pos = above | top-left | top-center | icon-right, optional icon (an [icons] key) and
           icon_corner = tl | tr | bl | br.
           kind = region (solid blue) | vnet | subnet (dashed blue) | onprem (dashed grey) |
           subscription (thin solid blue) | resource_group (long blue dashes) | service (grey host
           box) | internet (long grey dashes) | group (grey fill) | firewall (red box on a boundary)
[[nodes]]  id, icon (an [icons] key), label, x, y (icon centre), optional size
[[connections]]  from, from_side, to, to_side (l | r | t | b; b starts below the label), kind.
           from and to are node ids, or container ids (the line meets the middle of that side).
           optional via = [[x, y], ...] waypoints at right angles, optional end = [x, y] to stop at
           a box edge, optional label with label_at = [x, y].
           kind = traffic (dotted black arrow) | diagnostic (dotted grey arrow) | flow (solid arrow)
           | api (dashed arrow) | tunnel (thick blue, no arrow) | peering (thick grey, no arrow)
[[steps]]  number, at = [x, y] (circle centre), text (shown on the page under Flows)
[[annotations]]  at = [x, y], text (small grey text)
[[notes]]  x, y, w, text (a boxed note)
[legend]   x, y, w, title = "Legend", then [[legend.items]] kind (any connection or container kind,
           or step) and label. Required whenever line styles or borders carry meaning.
Example node and connection:
  [[nodes]]
  id = "fw"
  icon = "firewall"
  label = "Azure Firewall"
  x = 672
  y = 356
  [[connections]]
  from = "gateway"
  from_side = "r"
  to = "fw"
  to_side = "l"
  kind = "traffic"
  via = [[588, 300], [588, 356]]
Tier 2 README.md: "# <title>"; "Version <v>, <date>. Built from [diagram.toml](diagram.toml) by
tools/build_diagram.py; don't edit diagram.svg by hand."; "![<one-sentence description>](diagram.svg)";
## Flows (the steps' text, numbered); ## Legend (table: Shape | Meaning); ## References and credits.

REFERENCES AND CREDITS (both tiers): the Learn pattern the estate follows, for example
https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke or
https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/ ; the diagram guidance
https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams ; and this line:
"Icons: Microsoft's, used under Microsoft's terms (https://learn.microsoft.com/azure/architecture/icons/),
and not covered by this repository's license."

LEARN STYLE (Azure Well-Architected Framework, architecture design diagrams)
- Official icons only, never stretched or recoloured; every icon and box is labelled.
- One-way arrows; the main flow runs left to right (on-premises or users on the left).
- Consistent line styles; a legend whenever line styles or borders carry meaning; never rely on
  colour alone.
- Title, version and date on every page and diagram.
- Nest boxes to show containment. Put a resource in the subnet it is attached to. Put a service
  reached by a private endpoint beside the endpoint's subnet, joined by a line labelled
  "Private endpoint".
- One diagram answers one question. Over about 25 resources: draw the network and the main
  workloads, and list the rest in notes.txt, or ask me to split the inventory.

MY INVENTORY
CSV from an Azure Resource Graph query. Columns: Kind (vnet, subnet, peering, gateway, connection,
expressroute, local-gateway, private-endpoint, firewall, bastion, vm, resource), Name, Type (Azure
resource type), ResourceGroup, Location, Parent (a subnet's or peering's virtual network;
"vnet/subnet" for anything attached to a subnet; a connection's gateway), Target (a peering's
remote virtual network; a connection's far end; the resource a private endpoint reaches), Detail
(address ranges, SKU, nsg:NAME and rt:NAME on subnets, peering state).
For a home lab I give a plain list of devices and connections instead.
If it says PART n of m, draw only that part and list links to other parts (peerings, connections
or private endpoints whose Target isn't in this part) in notes.txt.

ICON INDEX
BEGIN ICON INDEX
name,file
Bastions,icons/azure-v25/02422-icon-service-Bastions.svg
Branch,icons/azure-v25/10782-icon-service-Branch.svg
Builds,icons/azure-v25/10785-icon-service-Builds.svg
Cost Management,icons/azure-v25/10019-icon-service-Cost-Management.svg
DDoS Protection Plans,icons/azure-v25/10072-icon-service-DDoS-Protection-Plans.svg
Dev Console,icons/azure-v25/10796-icon-service-Dev-Console.svg
Disks,icons/azure-v25/10032-icon-service-Disks.svg
ExpressRoute Circuits,icons/azure-v25/10079-icon-service-ExpressRoute-Circuits.svg
File,icons/azure-v25/10800-icon-service-File.svg
Firewalls,icons/azure-v25/10084-icon-service-Firewalls.svg
Function Apps,icons/azure-v25/10029-icon-service-Function-Apps.svg
Hosts,icons/azure-v25/10347-icon-service-Hosts.svg
Key Vaults,icons/azure-v25/10245-icon-service-Key-Vaults.svg
Log Analytics Workspaces,icons/azure-v25/00009-icon-service-Log-Analytics-Workspaces.svg
Managed Identities,icons/azure-v25/10227-icon-service-Managed-Identities.svg
Network Security Groups,icons/azure-v25/10067-icon-service-Network-Security-Groups.svg
Public IP Addresses,icons/azure-v25/10069-icon-service-Public-IP-Addresses.svg
Resource Groups,icons/azure-v25/10007-icon-service-Resource-Groups.svg
Scheduler,icons/azure-v25/10833-icon-service-Scheduler.svg
Storage Accounts,icons/azure-v25/10086-icon-service-Storage-Accounts.svg
Subscriptions,icons/azure-v25/10002-icon-service-Subscriptions.svg
Tag,icons/azure-v25/10014-icon-service-Tag.svg
Users,icons/azure-v25/10230-icon-service-Users.svg
VM Scale Sets,icons/azure-v25/10034-icon-service-VM-Scale-Sets.svg
Virtual Machine,icons/azure-v25/10021-icon-service-Virtual-Machine.svg
Virtual Network Gateways,icons/azure-v25/10063-icon-service-Virtual-Network-Gateways.svg
Virtual Networks,icons/azure-v25/10061-icon-service-Virtual-Networks.svg
Microsoft Entra ID,icons/entra/Microsoft Entra ID color icon.svg
Router,icons/fluent/ic_fluent_router_24_filled.svg
Server,icons/fluent/ic_fluent_server_24_filled.svg
Bot,icons/m365/Bot.svg
Building,icons/m365/Building.svg
Code,icons/m365/Code.svg
Comment Multiple,icons/m365/Comment Multiple.svg
Desktop Tower,icons/m365/Desktop Tower.svg
Globe,icons/m365/Globe.svg
Lock Shield,icons/m365/Lock Shield.svg
Merge,icons/m365/Merge.svg
Person Desktop,icons/m365/Person Desktop.svg
Window,icons/m365/Window.svg
Window Dev Edit,icons/m365/Window Dev Edit.svg
END ICON INDEX

MY REQUEST AND INVENTORY FOLLOW.
````
