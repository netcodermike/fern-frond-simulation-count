# Fern Frond Simulation Count

Summarize a finite synthetic branching pattern by tier, taper cutoff, and counted tips.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Specify `initial_length_mm`, `minimum_length_mm`, and `maximum_depth`. Tier zero holds the
initial frond. Each of up to four `children` rules supplies a positive `copies` count and a
taper `ratio` smaller than one. A child is kept when its length meets or exceeds the minimum.
Lengths and ratios can use six decimal places. The maximum depth is at most 24.

Each frond with no retained child is counted once as a tip. The report separates fronds stopped by
the taper cutoff from those that could have branched beyond the depth limit. Length comparisons use
exact fractions. Equal child lengths share one count in memory. This is an abstract branching
recurrence with synthetic rules.
