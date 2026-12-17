# Adopt this for your own Azure (or home lab)

A starting point, not a supported product: no support is offered, and you're responsible for what you publish, your own setup, security and costs. The kit assumes the plainest setup: a copy of this repository, and an AI assistant such as Azure Copilot that has no attached storage. Everything passes back and forth as text you paste, and the assistant never makes images.

## The idea

You fork or clone this repository, so the icons and tools are already in your copy. The assistant writes only text, and only text that points at those existing files:

| Tier | What the assistant writes | What renders it | Tools needed |
|---|---|---|---|
| 1, Markdown only (start here) | A `README.md` copied from a demo template: one heading per boundary, one table row per resource with its icon, a Mermaid flowchart for the connections | GitHub, as it stands | None |
| 2, Learn-style picture | A `diagram.toml` text file and its `README.md` | The [Build diagrams workflow](../../.github/workflows/build-diagrams.yml) (or `python tools/build_diagram.py`) makes `diagram.svg` with the icons embedded | GitHub Actions, or Python 3.11+ |

Demo templates, copy one: [demo_azure-cloud](../../diagrams/demo_azure-cloud/README.md) (tenant, subscription, resource group, virtual network, subnet) and [demo_home-lab](../../diagrams/demo_home-lab/README.md) (internet, home network, router, VLAN or DMZ, machines). Each carries the style rules as an HTML comment at the top, from [style-rules.md](style-rules.md), so an assistant that reads the file gets them.

## Steps

1. **Fork or clone** this repository.
2. **Get your inventory** (Azure). Options, in order:
   1. Ask Azure Copilot to run [inventory-detail.kql](inventory-detail.kql): paste the query and ask it to open it in Azure Resource Graph Explorer. Copilot writes Resource Graph queries and its **Run** button opens them in Resource Graph Explorer ([Microsoft Learn](https://learn.microsoft.com/azure/copilot/get-information-resource-graph)). Whether it accepts a pasted query unchanged is untested (hypothesis).
   2. Run it yourself in the portal: **Resource Graph Explorer**, paste the query, **Run query**, then **Download as CSV** (limit 55,000 rows; [Microsoft Learn](https://learn.microsoft.com/azure/governance/resource-graph/first-query-portal#download-query-results-as-a-csv-file)). Pick one subscription in the scope selector first.
   3. Or from a shell with the Azure CLI (`az extension add --name resource-graph` once):

      ```
      az graph query -q "$(cat docs/adoption/inventory-detail.kql)" --subscriptions <one-subscription> --first 1000 --query data -o json > inventory.json
      ```

      then convert to CSV, for example with `jq -r '(.[0]|keys_unsorted) as $k | ($k|@csv), (.[]|[.[$k[]]]|@csv)' inventory.json > inventory.csv`.

   For a home lab, write a plain list of the devices and how they connect instead.
3. **Redact before you paste.** The query returns names and address ranges only: no resource IDs, IP addresses, keys or tags. Names can still say too much (a customer, a project, a person). Replace any such name with a placeholder, consistently, in the CSV before it leaves your machine. If the result will go into a public repository, treat it as public.
4. **Paste** [starter-prompt.md](starter-prompt.md) (the box), then your request (`tier 1` or `tier 2`, and `home lab` if it is one), then for tier 1 the demo template's text, then the inventory.
5. **Save the answer.** It comes back as code blocks only: Markdown, text or CSV, the only file types Azure Copilot has been seen to offer for download (owner's testing, 2026-12-16; not documented, see below).
   - Tier 1: save the markdown block as `diagrams/<name>/README.md`.
   - Tier 2: save the first text block as `diagrams/<name>/diagram.toml`. If you downloaded it as `diagram.toml.txt`, rename it, or build it as it is: `build_diagram.py` reads any file name and writes `diagram.svg` beside it. The workflow only picks up files named `diagram.toml`.
   - `notes.txt` lists what the assistant inferred or left out. Read it.
6. **Commit and check.** In GitHub's web editor: **Add file**, **Create new file**, name it `diagrams/<name>/README.md` (or `diagram.toml`), paste, commit to a new branch. On a branch other than `main`, the workflow builds `diagram.svg`, runs the checks and commits the SVG back; on a pull request or `main` it uploads the SVG as an artifact. Locally:

   ```
   python tools/build_diagram.py diagrams/<name>/diagram.toml
   python tools/style_block.py
   python tools/check_diagram.py diagrams/*/diagram.svg
   python tools/check_icon_refs.py
   ```

   `style_block.py` (without `--check`) adds the style-rules block if the page lacks it.

## What the checks catch

| Check | Fails when |
|---|---|
| `build_diagram.py` | An `[icons]` path isn't in `icons/manifest.csv`, a node uses an undeclared icon key, or a line ends at an id that is neither a node nor a box. Nothing is written. |
| `check_icon_refs.py` | A page's `<img>` points at an icon file not in `icons/manifest.csv`: a made-up icon name in a tier 1 page. |
| `check_diagram.py` | A built SVG isn't well-formed, links anything external, or embeds an icon whose bytes differ from the manifest. |
| `style_block.py --check` | A page's style-rules block differs from [style-rules.md](style-rules.md), or a stray `-->` ends a comment early. |
| `build_icon_index.py --check` | The icon index or the starter prompt's copy of it is out of date. |

Why the assistant must never write the SVG: an SVG shown on a GitHub page is loaded through an image tag, and an SVG loaded that way can't fetch other files. Tested on this branch on 2026-12-16: an SVG with `<image href="../../icons/...">` showed its text but no icon, while the same icon file referenced directly from Markdown showed. The build step embeds the icon bytes instead ([How the diagrams are made](../approach.md)).

## Big estates: chunking

The starter prompt is about 11,700 characters, which leaves room for roughly 700 inventory rows under a 100,000-character prompt (estimate: about 120 characters a row). Above that, or when one picture would hold more than about 25 resources:

1. **Summary pass.** Run [inventory-summary.kql](inventory-summary.kql) (counts by subscription, resource group, region and type; no resource names) and ask the assistant to propose the chunks: one per landing zone or subscription, plus one for the connectivity hub.
2. **Detail pass.** Run the detail query once per chunk (scope selector or `--subscriptions`), label each paste `PART n of m: <chunk name>`, and ask for one page per part. Each answer lists links to other parts (peerings, connections, private endpoints) in `notes.txt`.
3. **Overview.** Paste the summary CSV plus every part's `notes.txt` and ask for one tier 1 page that shows the parts as boxes and the cross-part links. Link each box to its part's page.

Start a new conversation per part: Azure Copilot conversations can't continue beyond 24 hours ([Microsoft Learn](https://learn.microsoft.com/azure/copilot/capabilities#current-limitations)).

## Size

Measured on 2026-12-16 (Python `len`, characters):

| Text | Characters |
|---|---|
| Starter prompt (the text in the box) | 11,686 |
| Sample inventory ([sample-inventory.csv](sample-inventory.csv), 22 rows) | 2,660 |
| Prompt + `tier 2` + sample inventory | 14,353 |

## Limits: what Microsoft documents (checked 2026-12-16)

| Question | Finding | Mark |
|---|---|---|
| Azure Copilot prompt character limit | No figure found on Microsoft Learn (searched Azure Copilot capabilities, current limitations and FAQ pages). The kit designs for 100,000 characters, the owner's working figure. | Not found |
| Azure Copilot file output types | Not documented for chat. The Deployment Agent lets you download generated Terraform or Bicep files ([Microsoft Learn](https://learn.microsoft.com/azure/copilot/deployment-agent)). Markdown, text and CSV downloads come from the owner's testing. | Not found (owner tested md, txt, csv) |
| Documented Azure Copilot limits | 24-hour conversations; actions on more than 10 resources happen outside Copilot; some lists show the top five items only ([Microsoft Learn](https://learn.microsoft.com/azure/copilot/capabilities#current-limitations)). | Verified |
| Can Azure Copilot query your resources? | It writes Azure Resource Graph queries over the resources the signed-in person can see, and **Run** opens them in Resource Graph Explorer ([Microsoft Learn](https://learn.microsoft.com/azure/copilot/get-information-resource-graph)). | Verified |
| Can Azure Copilot read a public GitHub URL in the prompt? | Not documented for Azure Copilot (web grounding is documented for Microsoft 365 Copilot and Copilot Studio, not Azure Copilot). Paste the prompt, the template and the index as text. | Not found |
| Resource Graph limits that shaped the query | At most three `join` or `union` per query; at most three `mv-expand`, 128 rows each by default ([Microsoft Learn](https://learn.microsoft.com/azure/governance/resource-graph/concepts/query-language)). The detail query uses two `union` and two `mv-expand`, so a virtual network with over 128 subnets or peerings is cut short. | Verified |

## Adding an icon

The index only lists icons already in `icons/`. To add one: download Microsoft's icon set from [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/), copy the SVG into `icons/` unchanged (never optimised), add a row to `icons/manifest.csv` with its source path and SHA-256, then run `python tools/build_icon_index.py`.

## Worked example

[diagrams/worked-example-hub-spoke](../../diagrams/worked-example-hub-spoke/README.md): the [sample inventory](sample-inventory.csv) (the hub-and-spoke estate of [hub-spoke-expressroute](../../diagrams/hub-spoke-expressroute/README.md), as the detail query would return it) round-tripped through the starter prompt on 2026-12-16. The assistant was a fresh AI session that saw only the prompt, the inventory and, for tier 1, the demo template; it was not Azure Copilot (no Azure Copilot run is recorded).

| Output | File | Edits by hand |
|---|---|---|
| Tier 2 `diagram.toml` | [diagram.toml](../../diagrams/worked-example-hub-spoke/diagram.toml) | None. Committed alone; the workflow built and committed `diagram.svg` |
| Tier 2 page | [README.md](../../diagrams/worked-example-hub-spoke/README.md) | One legend row corrected (it called the resource group border solid; it is dashed). Style-rules block added by `style_block.py` |
| Tier 1 page | [markdown-only.md](../../diagrams/worked-example-hub-spoke/markdown-only.md) | One template comment repaired (see below) |
| Icons used, notes | `icons-used.csv`, `notes.txt`, `markdown-only.*` | None |

What the round trip found, and what changed:

1. The first tier 2 build failed: the assistant joined two virtual network boxes with a peering line, and the builder only accepted node ids. The builder now accepts box ids (the line meets the middle of that side) and reports a bad id in one line instead of a traceback; the prompt says so.
2. A demo template comment contained a Mermaid arrow, which ended the HTML comment early. Fixed in both templates; `style_block.py --check` now fails on an unbalanced comment.
3. The prompt now says the template's resources are examples to replace, to leave out a boundary the inventory doesn't name, the look of each box kind, the exact credit and reference links, and that a missing style-rules block is added by the tool.
