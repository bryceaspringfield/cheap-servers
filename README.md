# Cheap server hardware

This project lists used and refurbished computers and other hardware from eBay US. The site ranks listings by price, cost per unit of CPU or GPU performance, RAM, storage, and CPU performance per watt.

## Repository layout

| Stage | Main code | Outputs |
| --- | --- | --- |
| `00_common/` | `code/specs.py` extracts hardware specifications and condition flags from listing text and normalizes CPU and GPU names for benchmark matching. | Parsed specifications for the site builder. |
| `10_benchmarks/` | `code/passmark.py` downloads PassMark CPU and GPU records and builds lookup tables. | `output/passmark.json` with scores and available core counts, single-thread scores, and thermal design power. |
| `20_listings/` | `code/ebay_browse.py` searches the eBay Browse API using `input/queries.tsv`, deduplicates listings, and looks up missing delivery charges. | `output/listings.json` and `output/ship_cache.json`. |
| `30_site/` | `code/build.py` filters listings, joins specifications, PassMark scores, and saved valuations, and flags eBay Live sellers. `code/publish.sh` publishes the site. | `docs/data.json` for the tracked `docs/index.html`, and a browser test screenshot from `code/test_page.py`. |
| `40_value/` | `code/qwen_value.py` asks Qwen to estimate resale values for listings accepted by the site builder and saves estimates by listing ID. | `output/values.json`. |

The default price limit is $100 for eBay US listings, including delivery to ZIP code 02139 when eBay provides the charge. Set `MAX_TOTAL` and `EBAY_ZIP` to change those defaults.

The page flags unknown delivery charges. When both a Qwen estimate and a delivery charge are available, the page subtracts the charge from the estimate to suggest a bid ceiling.

## Run

- From the repository root, run `mkdir -p 20_listings/output` on a fresh checkout, then run `bash run_all.sh`. The script fetches benchmarks and listings, builds the site data, attempts the valuation step, and rebuilds the site data.
- The collectors use `curl_cffi`. The eBay collector needs a local eBay application ID, a certificate ID, and the shared `backoff` module. The valuation step uses the shared `qwen_farm` module.
- After the build, run `python3 -m http.server --bind 127.0.0.1 --directory docs` and open `http://127.0.0.1:8000/`. The page loads `data.json` over HTTP.
- The Slurm scripts use `/home/baspring/projects/independent/cheap_servers`. `30_site/code/refresh.sbatch` schedules another refresh in two hours, runs `run_all.sh`, and calls the publisher. `40_value/code/value.sbatch` refreshes valuations, rebuilds site data, and publishes.
- `30_site/code/publish.sh` pushes the contents of `docs/` to `gh-pages` and compares the live and local capture timestamps. `30_site/code/test_page.sbatch` runs the separate Playwright test with Chromium. [Published site](https://bryceaspringfield.github.io/cheap-servers/).

## Data sources

- Listings and delivery quotes come from the eBay US Browse API. Search terms and categories are in `20_listings/input/queries.tsv`. The site builder reads local specification overrides and its eBay Live seller filter from `fixed_specs.tsv` and `live_sellers.tsv` in the same folder. [eBay Browse API search](https://api.ebay.com/buy/browse/v1/item_summary/search).
- Benchmark scores come from the PassMark CPU and GPU feeds. Qwen uses listing text, condition, and asking price to estimate resale values. [PassMark CPU benchmarks](https://www.cpubenchmark.net/), [PassMark GPU benchmarks](https://www.videocardbenchmark.net/).
