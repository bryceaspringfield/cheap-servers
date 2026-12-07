# Cheap server hardware

This site compares used and refurbished computer hardware listed on eBay US, with a default limit of $100 per listing including delivery to ZIP code 02139. The site ranks listings by price, hardware specifications, benchmark scores, power efficiency, and estimated resale value.

| Stage | Code and outputs |
|---|---|
| `00_common/` | `code/specs.py` parses processor and graphics model names, RAM, and storage from listing text. The benchmark and site builders import its helpers. |
| `10_benchmarks/` | `code/passmark.py` pulls CPU and GPU records, including scores, core counts, single-thread scores, and rated thermal design power where available, and writes `output/passmark.json`. |
| `20_listings/` | `code/ebay_browse.py` searches the eBay Browse API using `input/queries.tsv`, caches delivery quotes in `output/ship_cache.json`, and writes qualifying listings to `output/listings.json`. `MAX_TOTAL` and `EBAY_ZIP` set the price limit and delivery ZIP code. |
| `30_site/` | `code/build.py` parses listings, joins PassMark scores, and applies `20_listings/input/fixed_specs.tsv` and `20_listings/input/live_sellers.tsv`. The builder combines those fields with available resale estimates in `docs/data.json`. The page in `docs/index.html` reads the JSON. |
| `40_value/` | `code/qwen_value.py` estimates the resale value of each eligible listing's full lot, from its price, condition, and description, and saves each estimate and reason in `output/values.json`. |

## Run

From the project root, run `bash run_all.sh` with Python, `curl_cffi`, `backoff`, and the eBay Browse API credentials. The script collects benchmarks and listings, builds the site data, calls the local `qwen_farm` helper for resale estimates, and rebuilds the site data.

A failed valuation step leaves the site build usable with any estimates already saved.

On ORCD, `30_site/code/refresh.sbatch` schedules another run in two hours, calls `run_all.sh`, and invokes `publish.sh`. `40_value/code/value.sbatch` rebuilds the estimates and site data and invokes the same publishing script. `30_site/code/test_page.sbatch` runs the local browser check.

Serve `docs/` over HTTP to view the local build. The publishing script checks `data.json` on the GitHub Pages site. [Cheap server hardware](https://bryceaspringfield.github.io/cheap-servers/)

## Data sources

- Hardware listings and delivery quotes come from the eBay US Browse API. [eBay Browse search](https://api.ebay.com/buy/browse/v1/item_summary/search)
- Benchmark scores and hardware specifications come from PassMark's CPU and GPU feeds. [PassMark CPU benchmarks](https://www.cpubenchmark.net/) · [PassMark GPU benchmarks](https://www.videocardbenchmark.net/)
- The resale values in `40_value/output/values.json` are Qwen estimates from listing text and metadata.
