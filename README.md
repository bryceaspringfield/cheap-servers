# Cheap server hardware

A page of used, refurbished, and odd computers on eBay US at $100 or less with delivery, ranked by cost for each unit of CPU, GPU, RAM, storage, and power efficiency.

| Stage | Code | Output |
|---|---|---|
| `10_benchmarks` | `passmark.py`: every CPU and GPU in PassMark's data feed, with score, cores, single-thread score, and TDP | `output/passmark.json` |
| `20_listings` | `ebay_browse.py`: the eBay Browse API, one search a row of `input/queries.tsv`, price filtered to `MAX_TOTAL` (100) at delivery ZIP `EBAY_ZIP` (02139) | `output/listings.json` |
| `30_site` | `build.py`: reads each title with `00_common/code/specs.py` (CPU, GPU, RAM, storage, form factor, brand, parts-only and BIOS-lock flags) and joins PassMark | `docs/data.json`; `docs/index.html` is the page |

The eBay key is read from `~/.config/ebay_keys` (App ID on line 1, Cert ID on line 2). `run_all.sh` runs the three stages; `30_site/code/refresh.sbatch` runs them every 2 hours (about 2,400 of the API's 5,000 daily calls) and pushes `docs/`.
