# CAF diagrams

CAF-style Azure architecture diagrams as Markdown pages and SVG images, viewed on GitHub. Microsoft's official icons are embedded byte-for-byte, never re-compressed.

- [How the diagrams are made](docs/approach.md)
- [Icon conversion inventory](docs/icon-conversion.md)
- [Azure unit prices used for the hosting quotes](docs/azure-retail-prices-2026-12-16.csv): Azure Retail Prices API (https://prices.azure.com/api/retail/prices), retail pay-as-you-go USD, fetched 2026-12-16. Estimates; check the Azure Pricing Calculator.

## Diagrams

- [Hub-and-spoke network with ExpressRoute to on-premises](diagrams/hub-spoke-expressroute/README.md) (prototype)
- [Project Hallonia as a self-hosted home lab](diagrams/hallonia-home-lab/README.md) (prototype)
- [MC Doggo Mod: home-lab operation](diagrams/mc-doggo-home-lab/README.md) (prototype)

Build and check a diagram (Python 3.11+, standard library only):

```
python tools/build_diagram.py diagrams/hub-spoke-expressroute/diagram.toml
python tools/check_diagram.py diagrams/*/diagram.svg
```

**Public repository.** No personal data, local paths, employer or client details, or secrets. License: none yet, chosen once the contents are known. The icons are Microsoft's, used under the Azure icon terms, and will never be covered by this repository's license.
