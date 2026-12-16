# How the diagrams are made

Status: approach chosen 2026-12-16. Prototype next.

## Goal

CAF-style Azure architecture diagrams that open in the browser on github.com and look like Microsoft's diagrams on Microsoft Learn. Each diagram is a Markdown page with an SVG image. Microsoft's official icon SVGs are used exactly as downloaded: never optimised, minified or re-compressed.

## Decision

Owner, 2026-12-16, on a choice card: "Script-built SVG (Recommended)".

A small script builds each diagram's SVG from a plain-text description. It embeds Microsoft's icon files byte-for-byte, and draws containers, arrows and numbered steps in the Learn style. Each diagram gets a Markdown page. The rejected options were draw.io editable SVG and both together.

## Why: what the research found (2026-12-16)

| Finding | Mark | Consequence |
|---|---|---|
| GitHub drops inline `<svg>` in Markdown; `![](file.svg)` and `<img src="file.svg">` work | Verified (secondary source) | One SVG file per diagram, referenced from its Markdown page |
| An SVG shown as an image can't load other files | Hypothesis (browser rule for SVG in `<img>`) | Icons must be embedded *inside* the diagram SVG, not linked beside it. Test it in the prototype |
| GitHub's Mermaid can't load custom icon packs (it needs JavaScript) | Verified | Mermaid can't show Microsoft's icons |
| PlantUML (Azure-PlantUML) turns icons into sprites; Python `diagrams` uses PNGs | Verified | Both change the icons; not used |
| draw.io's `.drawio.svg` renders on GitHub, but byte-for-byte icon keeping is unproven | Not verified | Not chosen |
| The Well-Architected Framework diagram guidance: official icons, not stretched or recoloured; labelled icons and containers; one-way arrows; consistent colours and line weights; a legend when lines or borders carry meaning; title, date and version on the diagram; don't rely on colour alone; source in version control | Verified | These are the style rules the script enforces |
| No published colour, font or container spec for the Learn look | Not verified | The look is matched by measuring Microsoft's published diagrams. Editable sources exist in `Azure/Azure-Landing-Zones` (`ALZ Accelerator Drawings.pptx`, MIT) and `Azure/Enterprise-Scale` (two `.pptx` decks) |

## How the icons are embedded

Each icon goes into the diagram as an image whose data is the original file's bytes (a `data:` URI). Base64 is an encoding, not compression: decoding it gives back the identical file, and a check compares SHA-256 hashes. Embedding each icon as an isolated image also stops two icons' internal ids (gradients, clip paths) from clashing, which pasting their markup inline would cause.

## Next

1. Prototype: one diagram, a hub-and-spoke network with ExpressRoute to on-premises, built by the script and viewed on github.com.
2. Measure the Learn look (container colours, borders, fonts, step numbers) from Microsoft's published diagrams and the landing zone decks, and record it as the style sheet the script uses.

## Sources

- Architecture design diagrams, Azure Well-Architected Framework: https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams
- Azure icons and their terms: https://learn.microsoft.com/azure/architecture/icons/
- GitHub diagrams (Mermaid): https://docs.github.com/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams
- Mermaid architecture diagrams: https://mermaid.js.org/syntax/architecture
- Azure Landing Zones repository: https://github.com/Azure/Azure-Landing-Zones
- Sister project, Visio stencils: https://github.com/Tal-Kiraifayi/Visio-Templates-and-Stencils
