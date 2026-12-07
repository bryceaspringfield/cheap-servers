# Cheap server hardware

Rank used and refurbished eBay US hardware priced at $100 or less with delivery by default.

![eBay listings ranked by estimated resale value minus total cost, with hardware and price filters](docs/images/ranked-listings.png)

[Open the listings](https://bryceaspringfield.github.io/cheap-servers/)

## Features

- Rank listings by total price, cost per CPU or GPU benchmark point, cost per unit of RAM or storage, or CPU performance per watt.
- Filter by total price, specifications, form factor, listing type, and seller feedback.
- Compare Qwen resale estimates with listing prices. The suggested bid ceiling deducts delivery from the estimate when both values are available.

## Run locally

The build uses `curl_cffi`, locally configured eBay credentials, and the shared `backoff` module. Valuation uses the shared `qwen_farm` module.

```bash
mkdir -p 20_listings/output
bash run_all.sh
python3 -m http.server --bind 127.0.0.1 --directory docs
```

## Layout

| Path | Contents |
| --- | --- |
| `00_common/` | Hardware specification parsing |
| `10_benchmarks/` | PassMark lookup tables |
| `20_listings/` | eBay queries and listing collection |
| `40_value/` | Resale estimates |
| `30_site/`, `docs/` | Site builder, publisher, and browser interface |

## Data sources

- eBay US Browse API supplies listings and delivery quotes.
- PassMark supplies CPU and GPU benchmark scores.

## License

- [PolyForm Noncommercial 1.0.0](LICENSE.md): people, nonprofits, schools, public research, and government bodies may use, copy, change, and share it; commercial use is not allowed.
- Credit is appreciated but not required.
- The license covers this repository's code. Data gathered from other sites stays with its sources.
