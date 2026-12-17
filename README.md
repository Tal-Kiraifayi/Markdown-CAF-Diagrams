# CAF diagrams

CAF-style Azure architecture diagrams as Markdown pages and SVG images, viewed on GitHub. Microsoft's official icons are embedded byte-for-byte, never re-compressed.

A starting point, not a how-to: no support is offered, and you're responsible for your own setup, security and costs. It's generic by design: use it with your own research or an AI assistant to fit your situation.

- [How the diagrams are made](docs/approach.md)
- [Icon conversion inventory](docs/icon-conversion.md)
- [Hosting paths: the five cases compared](docs/hosting-paths.md)
- [Player self-host notes](docs/player-self-host.md)
- [Cloud lab runbook](docs/lab-runbook.md)
- [Azure unit prices used in the cloud lab case](docs/azure-retail-prices-2026-12-16.csv): Azure Retail Prices API, region eastus, retail pay-as-you-go USD, fetched 2026-12-16. Estimates; check the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/).

## Diagrams

- [Hub-and-spoke network with ExpressRoute to on-premises](diagrams/hub-spoke-expressroute/README.md) (prototype)

Minecraft hosting cases for Project Hallonia and MC Doggo Mod, one diagram per case, compared in [docs/hosting-paths.md](docs/hosting-paths.md) (prototypes):

- On the player's PC or laptop: [Project Hallonia](diagrams/hallonia-player-pc/README.md), [MC Doggo Mod](diagrams/mc-doggo-player-pc/README.md)
- At home, basic home network: [Project Hallonia](diagrams/hallonia-server-at-home-basic/README.md), [MC Doggo Mod](diagrams/mc-doggo-server-at-home-basic/README.md)
- At home, pro enthusiast: [Project Hallonia](diagrams/hallonia-server-at-home-pro/README.md), [MC Doggo Mod](diagrams/mc-doggo-server-at-home-pro/README.md)
- Outside the home, different computer: [Project Hallonia](diagrams/hallonia-server-outside-home/README.md), [MC Doggo Mod](diagrams/mc-doggo-server-outside-home/README.md)
- Cloud lab (experimenter): [Project Hallonia](diagrams/hallonia-cloud-lab/README.md), [MC Doggo Mod](diagrams/mc-doggo-cloud-lab/README.md)

## Adopt this for your own Azure

Fork it, and use an AI assistant such as Azure Copilot to describe your own estate in the same style. It's a starting point: no support is offered, and what you publish is yours to check.

- **Markdown only:** copy a demo template, [Azure cloud](diagrams/demo_azure-cloud/README.md) or [home lab](diagrams/demo_home-lab/README.md), and have the assistant rewrite it from your inventory. GitHub renders it; no tools needed.
- **Full Learn-style diagram:** the assistant writes a `diagram.toml`; the [Build diagrams workflow](.github/workflows/build-diagrams.yml) turns it into `diagram.svg` when you commit it.
- The assistant only writes text and never makes SVG or icons. Start from the [adoption kit](docs/adoption/README.md): the [starter prompt](docs/adoption/starter-prompt.md), a Resource Graph [inventory query](docs/adoption/inventory-detail.kql), chunking for big estates, and a [worked example](diagrams/worked-example-hub-spoke/README.md).

Build and check a diagram (Python 3.11+, standard library only):

```
python tools/build_diagram.py diagrams/hub-spoke-expressroute/diagram.toml
python tools/check_diagram.py diagrams/*/diagram.svg
python tools/check_icon_refs.py
python tools/style_block.py --check
```

**Public repository.** No personal data, local paths, employer or client details, or secrets. License: none yet, chosen once the contents are known. The icons are Microsoft's, used under the Azure icon terms, and will never be covered by this repository's license.
