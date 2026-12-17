# Icon conversion inventory

Status: inventory done 2026-12-16. No decision needed yet: see [Recommendation](#recommendation).

Owner's rule: diagrams use SVG icons only. Anything in Microsoft's downloads that isn't already SVG gets converted to SVG.

This page covers which icons aren't SVG, which of them already have an official SVG version, the ways to convert the rest, and how to automate and check the work. The per-master list is [`inventory/m365-visio-masters.csv`](../inventory/m365-visio-masters.csv).

Marks: **Verified** = checked against the files or the vendor page. **Hypothesis** = reasoned, not tested here.

## Summary

| Question | Answer | Mark |
|---|---|---|
| Which downloads aren't SVG? | Only the Microsoft 365 **Visio stencils**: 20 `.vssx` files holding 1,044 masters. The 4 `.vstx` templates are page templates, not icon sets. Every PNG in the downloads has an SVG file of the same name. The PDFs, the `.docx` and the `.pptx` are terms, FAQs and a brand guide (see [Other files](#other-files-checked)) | Verified |
| How many masters are icons? | 954 icons and 90 helpers. The helpers are 58 colour palettes, 10 layout shapes, 10 example diagrams, 6 connectors or lines, 3 backgrounds and 3 clip-path pattern masters | Verified |
| How are they drawn? | All 1,044 use Visio geometry only. 1,012 are groups and 32 are single shapes. There are **no embedded images** (no EMF, PNG or SVG parts) and no gradients. Row types used: `RelMoveTo`, `RelLineTo`, `RelCubBezTo`, `MoveTo`, `LineTo`, `Ellipse`, `EllipticalArcTo`. No `NURBSTo`, `ArcTo` or `PolylineTo` | Verified |
| How many icon masters already have an SVG twin? | **All 954.** Each master was rendered and matched by pixels against every SVG in its colour family (see [Method](#how-the-twins-were-matched)). 912 are a pixel match. 36 are thin-line icons that score lower only because of resampling. 3 are Teams Purple "Building Multiple" masters whose names are shuffled between shades, checked by eye. 3 ("Panel Left Header") use a custom fill pattern the prototype can't draw, but their pattern masters match the twin at IoU 0.998 | Verified |
| How many truly need conversion? | **None of the icons.** The 90 helpers aren't icons: the diagram script draws its own containers, lines and palettes (see [approach](approach.md)) | Verified |
| Are the M365 symbols Microsoft's Fluent glyphs? | Yes. The M365 "Building" SVG has the same path coordinates as Fluent's `ic_fluent_building_48_filled.svg`, split into two colours. 154 of the 159 distinct M365 icon names exist as Fluent asset folders | Verified (one icon by path; names for the rest) |

The name-only match found 112 exact pairs and was too crude. Matching by pixels showed why: the stencils carry naming errors. 15 masters have a wrong name or shade, for example:

- msftblue "Ribbon" is Receipt (dark).
- teamspurple "Checkmark Circle" ×3 are Clipboard Task List.
- "Mail Alert-dark purple" is Mail Attach.
- "-dark pu" is Building Multiple (dark purple).

The CSV keeps both matches side by side (`name_match_twin`, `svg_twin`) and gives the reason in `notes`.

The SVG set also has 12 files with no master: identical copies (`Data Trending (1)`, `(2)`, three `Building People_Teams_*`) and Teams Purple "Chart Multiple", which has no purple master.

## The owner's focus list

| Need | Already in an SVG set | Gap |
|---|---|---|
| CAF and landing zone | Azure V25: Landing Zone, Mission Landing Zone, Management Groups, Subscriptions, Resource Groups | None found |
| Networking and appliances | Azure V25: Firewalls, Firewall Manager, Firewall Policy, WAF Policies, Virtual Networks, Virtual Network Gateways, Local Network Gateways, Connections, Route Tables, Route Filters, Virtual Router, Virtual WAN Hub, VNet Appliance, NAT, Bastions, Private Link, Private Endpoints, DNS Zones, DNS Private Resolver, DDoS Protection Plans, Load Balancers, Application Gateways, Front Door, Traffic Manager, Network Foundation Hub, Network Security Hub | A *generic* (non-Azure) firewall or router appliance |
| ExpressRoute and hybrid | Azure V25: ExpressRoute Circuits, ExpressRoute Direct, ExpressRoute Traffic Collector, On-Premises Data Gateways, Azure Arc, Arc Machines, Hybrid Connectivity Hub, Azure Stack HCI, SCVMM Management Servers, Modular Data Center | None found |
| Generic on-premises | M365 SVG set (three shades each, two colour families): Building, Building Multiple, Building Cloud, Building People, Desktop Tower, Laptop, Database, Cloud Database, Globe, Lock Shield, Shield Error, Key, Certificate. Azure V25 general: Server Farm | **Server**, **router**, **firewall appliance**, **datacenter**: none of the downloaded sets has a generic one |

None of the focus icons is stuck in a non-SVG format. The real gap is the four generic on-premises symbols, which no Microsoft download has in any format. The Visio stencils don't have them either.

## Where to get SVGs instead

The owner asked for official SVG sources for every icon master with no SVG twin. That set is empty: all 954 have one. The search below covers the focus-list gaps instead, and whether a newer edition exists. Only pages and repository listings were read; no zip was downloaded.

| Source | Official? | Terms | Covers | Notes |
|---|---|---|---|---|
| Microsoft 365 architecture icons and templates page, https://learn.microsoft.com/microsoft-365/solutions/architecture-icons-templates | Yes | Use in architectural diagrams, training materials or documentation; copy, distribute and display only for that use | Everything in the inventory: the SVG zip is our twin set | The page's canonical address is now under `previous-versions` (archived). Its two links resolve to `2024-microsoft-365-content-icons.zip` (712,812 bytes) and `2024-microsoft-365-content-VisioTemplates.zip` (5,454,095 bytes), both last modified 2025-02-06. These are the same sizes as the copies inventoried. **No newer edition exists** (Verified, from HTTP headers) |
| Fluent UI System Icons, https://github.com/microsoft/fluentui-system-icons | Yes (Microsoft's GitHub organisation) | **MIT** licence (repository licence, Verified) | 154 of 159 M365 icon names. For the gaps: **Server**, Server Multiple, Server Surface, **Router**, Building Factory, Building Government, Globe Shield, Hard Drive. No firewall or datacenter glyph | Fluent glyphs are one colour (filled, regular) or a gradient "color" style. To look like the M365 two-tone symbols they'd have to be recoloured, which changes Microsoft's art even though MIT allows it. Covers 2 of the 4 gaps (server, router) |
| Microsoft cloud architecture models, https://learn.microsoft.com/microsoft-365/solutions/cloud-architecture-models | Yes | Not stated on the page | Networking and hybrid posters (August 2020) that likely show on-premises servers, routers and firewalls | PDF and `.vsdx` only, so anything from them would need conversion. Archived page. Coverage is a Hypothesis: the posters weren't opened |
| Microsoft 365 productivity illustrations, https://learn.microsoft.com/microsoft-365/solutions/productivity-illustrations | Yes | Not stated | No icon sets: posters as PDF and `.vsdx` | Archived page |
| Entra architecture icons, https://learn.microsoft.com/entra/architecture/architecture-icons | Yes | Same wording as the M365 terms; don't crop, flip, rotate or distort | 7 colour and 7 black-and-white SVGs (October 2023 package, the latest on the page) | Already downloaded |
| Azure architecture icons, https://learn.microsoft.com/azure/architecture/icons/ | Yes | Same wording; "use the icons as they would appear within Azure" | V25 (latest on the page, November 2026 update) | Already downloaded. The page states there are no plans to offer Visio stencils |
| Dynamics 365, Power Platform and Fabric icon pages (linked from the Azure page) | Yes | Same family of terms | Product icons, all SVG | Already downloaded. No generic infrastructure symbols |

The `svg_source` column in the CSV says, for each master, where its SVG comes from: the M365 SVG set for all 954 icons, and "not needed" for the 90 helpers.

## Other files checked

| File | What it is | Icons not in the SVG sets? |
|---|---|---|
| Azure `Azure_Icons_FAQ.pdf`, `Microsoft_Terms_of_Use.pdf` | FAQ and terms; 1 page each, no embedded images | No |
| Dynamics 365 `Dynamics 365_Icons_FAQ.pdf`, `CELA_Licenses_Public_Use_Icons.pdf` | FAQ and terms; 1 page each, no embedded images | No |
| Power Platform `Power_Platform_Icons_FAQ.pdf`, `CELA_Licenses_Public_Use_Icons.pdf` | FAQ and terms; 1 page each, no embedded images | No |
| Entra `Microsoft Terms of Use.docx` | Terms and do's and don'ts; no media | No |
| Entra `Microsoft Entra Branding Playbook - Visual Identity.pptx` | 4-slide brand guide. Slide 4 lists 9 product icons as PNGs, plus 4 white-only SVG glyphs drawn over coloured circles. The slide layouts carry 4 EMFs and a family-mark SVG (branding art) | Two products named on slide 4 have no file in the SVG sets: **Permissions Management** and **External ID** ("Coming soon"). Neither is in the focus list. Which picture belongs to which name is a Hypothesis from the slide layout |
| M365 `.vstx` poster templates (3) and drawing template (1) | Page templates. Poster templates hold EMF, PNG and BMP media (page art and previews) | Not icons, so not in scope |

## How the twins were matched

1. **Read each stencil as a zip** (data only): the master list, each master's ShapeSheet, its relationships (for image parts) and the colour theme from the file name.
2. **Name match** (`name_match_*` columns): strip colour and shade words and known typos ("Mulitple", "Organizaton"), then compare word sets against the SVG files of the same colour family and shade. Confidence: *high* = same words, *medium* = one name contains the other.
3. **Pixel match** (`svg_twin`, `pixel_iou`, `pixel_colour_diff`): render each master with the prototype converter. Render every SVG of its colour family (all shades) the same way in headless Edge, crop both to their art, scale to 64 px, and compare the alpha masks (IoU) and the colours on the overlap (mean difference, 0 to 255). The best score wins. When two SVG files are identical art, the named one wins.
4. **Spot check by eye and by path data.** Building, Desktop Tower and Arrow Down convert to the same path coordinates as their twins, offset by the SVG's 4 px padding. The 0.91 to 0.94 IoU of thin-line icons such as Arrow Down comes from resampling thin shapes, not from different geometry.

Pixel results across the 951 renderable icon masters: median IoU 0.988, minimum 0.907, colour difference under 5 for all of them.

## Conversion options

The SVG twins make conversion unnecessary for this download. These options are for anything a future source offers only in Visio or EMF form.

| Option | Fidelity | Effort | Needs | Keeps Microsoft's art unaltered? |
|---|---|---|---|---|
| **Visio desktop, Save As SVG through COM**: open the stencil, drop each master on a page, `Shape.Export("name.svg")` (documented to support `.svg`: https://learn.microsoft.com/office/vba/api/visio.shape.export) | Highest: Microsoft's own renderer, including fill patterns and text | Low: about 30 lines of PowerShell | Visio desktop and its licence. This PC doesn't have it; the owner's corporate laptop does. Running personal-project tooling on a corporate device is the owner's call | Redrawn by Microsoft's exporter. Same art, but not the downloaded bytes |
| **LibreOffice Draw (libvisio), headless**: `soffice --headless --convert-to svg file.vssx`. Official source: https://www.libreoffice.org/download/ and libvisio: https://wiki.documentfoundation.org/DLP/Libraries/libvisio | Hypothesis: good for plain geometry. Not tested (not installed here). Two unknowns: whether a stencil opens with one master per page, and the SVG export writes only the first page, so multi-page output needs a macro or a split step | Medium | LibreOffice (MPL 2.0, free). Installs on GitHub's Ubuntu runners with `apt` | Redrawn by a third-party renderer |
| **Our own converter from ShapeSheet geometry**: `tools/visio_master_to_svg.py`, prototyped here | Measured on all 954 icon masters: 951 render, median IoU 0.988 against Microsoft's SVGs, colours exact. Path coordinates match the twins exactly in the spot checks. Doesn't do custom fill patterns (3 masters), NURBS, gradients, text or unevaluated theme formulas | Done for these stencils. Each new feature is more bespoke code to maintain | Python only; runs anywhere, including CI | Redrawn by our code. Visually equal here, but it's our output, not Microsoft's file |
| **EMF images** (none in the stencils; only in templates and the Entra deck): Inkscape `inkscape in.emf --export-type=svg` (https://inkscape.org/release/), or LibreOffice `soffice --headless --convert-to svg in.emf` | EMF records map to SVG paths; text and some raster records may come out as embedded bitmaps | Low | Inkscape (GPL) or LibreOffice | Redrawn |

Fit against the project's rule that icons are embedded byte-for-byte (see [approach](approach.md)): only an official SVG file keeps Microsoft's art unaltered. Every conversion option produces new bytes.

## Recommendation

1. **Use the SVG twins: no conversion.** All 954 icon masters have one in the official M365 SVG download. This keeps the byte-for-byte rule and needs nothing installed.
2. **For the focus-list gaps** (generic server, router, firewall, datacenter): it's the owner's decision. The options are a Fluent glyph (MIT, official; server and router only, one colour), the closest Azure product icon (for example Server Farm, VNet Appliance, Modular Data Center), or a labelled plain shape. Recolouring Fluent glyphs to the M365 two-tone look would alter Microsoft's art.
3. **Fallback, if a future source is Visio-only:** LibreOffice headless. It's stock software that runs in CI. Check its output with the render-compare below before trusting it. If its fidelity falls short, use Visio's own export through COM on a machine with Visio. Keep `tools/visio_master_to_svg.py` as the **test oracle and inventory tool**, not as the production converter. A bespoke converter is the last resort, and it already exists only because the prototype was asked for.

## Automation

| Step | Now (local) | Later (GitHub Actions) |
|---|---|---|
| Inventory | `python -I tools/inventory_visio_masters.py <visio dir> <svg dir> inventory/m365-visio-masters.csv [pixel results]` | Same, on `ubuntu-latest`. Python only, no Visio |
| Pixel match | `python -I tools/build_compare_page.py <csv> <visio dir> <svg dir> compare.html`, then headless Edge or Chrome: `--headless --virtual-time-budget=600000 --dump-dom compare.html > results.txt`. All 957 masters take about 15 s | Same with the Chrome that ships on GitHub's Ubuntu runners |
| Icons used by diagrams | Copied byte-for-byte from the official SVG files. A manifest lists each file's source name, download edition and SHA-256 | A check job recomputes the SHA-256 of each source file and of the bytes decoded from each `data:` URI in every diagram, and fails on any difference |
| Render check | Render each diagram and each embedded icon headless and compare with the source SVG rendered alone (the same IoU and colour metric). Fail under IoU 0.98 or colour difference 5 | Same job. Upload the rendered PNGs as build artifacts for review |
| Conversion (only if ever needed) | LibreOffice headless, then the render check against the prototype's output | LibreOffice installs in the runner. Visio can't run in GitHub-hosted runners, so the COM route stays local |

Where the downloads live: the tools take folder paths as arguments. The Microsoft zips aren't committed. Whether to commit the icon SVGs the diagrams use, under the Microsoft terms, is a separate decision.

## Standards alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Icon source and usage | Microsoft icon terms (Azure, M365, Entra pages); Well-Architected diagram guidance (official icons, not altered) | Adopt | Use official SVGs as published |
| Visio file reading | Open Packaging Conventions; Visio 2013+ VSDX/VSSX XML schema (ShapeSheet cells and Geometry rows) | Adopt | Read as data, per the published schema |
| Conversion route | Vendor export (Visio `Shape.Export`), stock tool (LibreOffice/libvisio) | Adopt as fallback order | Stock and supported before bespoke |
| Own converter | None (bespoke) | Deviate, limited to test oracle | Needed to measure twins by pixels without Visio. Not used to produce diagram icons. Revisit if LibreOffice proves adequate |
| Integrity check | SHA-256 manifest (NIST FIPS 180-4) | Adopt | Proves byte-for-byte embedding |
| Visual check | Image-comparison test (render and compare, IoU on masks) | Adapt | Thresholds set for icon art at 64 px |

## Columns in `inventory/m365-visio-masters.csv`

`stencil`, `master`, `master_id`; `colour_theme` (msftblue, teamspurple, productcolors, basic); `role` (icon or helper) and `helper_kind`; `drawing` (Visio geometry only, grouped Visio geometry, or embedded image with its type); `shapes`, `groups`, `geometry_rows`, `gradient_fill`; `shade_by_name`, `base_name`; `name_match_twin`, `name_match_score`, `name_match_confidence`; `svg_twin` (path inside the M365 SVG download, decided by pixels); `pixel_iou`, `pixel_colour_diff`, `twin_confidence`; `svg_source`; `notes` (stencil naming errors and pattern masters).

## Decision: generic on-prem symbols (owner, 2026-12-16)

Chosen on a card: "Fluent + Building + label (Recommended)".

- **Server and Router:** Microsoft's Fluent UI System Icons (microsoft/fluentui-system-icons, MIT licence), used unchanged in their single colour.
- **Datacenter:** the Microsoft 365 Building icon.
- **Firewall appliance:** a plain box with a text label, because no Microsoft icon set has one.

Every icon stays an official Microsoft file, byte-for-byte. Downloading the two Fluent files is the next step; record their source and SHA-256 in `icons/manifest.csv`.
