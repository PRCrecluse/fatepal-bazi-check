# FatePal Four Pillars Checker

[中文說明](README.md) · [FatePal reference](https://fatepal.ai/learn/bazi-basics/hour-pillar) · [Download v1.0.0](https://github.com/PRCrecluse/fatepal-bazi-check/archive/refs/tags/v1.0.0.zip)

Check Four Pillars (BaZi) transcriptions in Python 3.9+. A valid sexagenary pair can still conflict with the year-to-month or day-to-hour rule. The checker reports the expected pair while retaining the original entry.

## Reproduce the example

Run the following in a fresh directory. After cloning, these commands work offline.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/PRCrecluse/fatepal-bazi-check.git
cd fatepal-bazi-check
python3 -m fatepal_bazi_check 甲子 丙寅 丙申 戊子
python3 -m unittest discover -s tests
python3 -m fatepal_bazi_check --json -- '甲辰戊寅甲午甲子'
```

The last command intentionally exits with status 1. The year stem 甲 gives 丙寅 as the expected month. The input has 戊寅, so `year_month` fails even though all four pairs are individually valid. The validator also handles delimited columns. Preserve adjacent commas when an input is missing.

Use [48 synthetic cases](https://github.com/PRCrecluse/fatepal-devkit/tree/main/dataset) to test an importer. To audit a day boundary after checking the text, [compare two civil-time settings](https://prcrecluse.github.io/fatepal/#case=FPX-001&lang=en). The checker cannot reconstruct a birth date or choose an astrological convention.

## Reuse

The [MIT license](LICENSE) applies to this tool. Cite the [software version](CITATION.cff) and the exact input used for a comparison. Keep real birth records and personal exports out of public issues.
