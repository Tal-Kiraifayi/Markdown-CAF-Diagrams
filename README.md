# CAF diagrams

CAF-style Azure architecture diagrams as Markdown pages and SVG images, viewed on GitHub. Microsoft's official icons are embedded byte-for-byte, never re-compressed.

- [How the diagrams are made](docs/approach.md)
- [Icon conversion inventory](docs/icon-conversion.md)
- [Hosting paths: the five cases compared](docs/hosting-paths.md)
- [Player self-host setup (draft)](docs/player-self-host.md)
- [Cloud lab runbook](docs/lab-runbook.md)
- [Azure unit prices used for the hosting quotes](docs/azure-retail-prices-2026-12-16.csv): Azure Retail Prices API (https://prices.azure.com/api/retail/prices), retail pay-as-you-go USD, fetched 2026-12-16. Estimates; check the Azure Pricing Calculator.

## Diagrams

- [Hub-and-spoke network with ExpressRoute to on-premises](diagrams/hub-spoke-expressroute/README.md) (prototype)

Minecraft hosting cases for Project Hallonia and MC Doggo Mod, one diagram per case, compared in [docs/hosting-paths.md](docs/hosting-paths.md) (prototypes):

- On the player's PC or laptop: [Project Hallonia](diagrams/hallonia-player-pc/README.md), [MC Doggo Mod](diagrams/mc-doggo-player-pc/README.md)
- At home, separate computer: [Project Hallonia](diagrams/hallonia-server-at-home/README.md), [MC Doggo Mod](diagrams/mc-doggo-server-at-home/README.md)
- Outside the home, different computer: [Project Hallonia](diagrams/hallonia-server-outside-home/README.md), [MC Doggo Mod](diagrams/mc-doggo-server-outside-home/README.md)
- Cloud lab (experimenter): [Project Hallonia](diagrams/hallonia-cloud-lab/README.md), [MC Doggo Mod](diagrams/mc-doggo-cloud-lab/README.md)
- CSP/community bulk host: [Project Hallonia](diagrams/hallonia-cloud-bulk-host/README.md), [MC Doggo Mod](diagrams/mc-doggo-cloud-bulk-host/README.md)

Build and check a diagram (Python 3.11+, standard library only):

```
python tools/build_diagram.py diagrams/hub-spoke-expressroute/diagram.toml
python tools/check_diagram.py diagrams/*/diagram.svg
```

**Public repository.** No personal data, local paths, employer or client details, or secrets. License: none yet, chosen once the contents are known. The icons are Microsoft's, used under the Azure icon terms, and will never be covered by this repository's license.
