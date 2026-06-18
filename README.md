# Product Trust Scanner

Consumer product ingredient scanner and safer-alternative ranker.

This repo turns the product-quality / chemical-checker / natural-store idea into a safe software prototype. It does not diagnose health conditions or claim medical safety. It helps users compare ingredient labels, identify common caution flags, and rank alternatives based on transparent rules.

## Quick Start

```bash
PYTHONPATH=src python3 -m product_trust.cli scan examples/product.json examples/alternatives.json
```

JSON output:

```bash
PYTHONPATH=src python3 -m product_trust.cli scan examples/product.json examples/alternatives.json --format json
```

Run tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Output

- product trust score
- ingredient caution flags
- preference mismatches
- label clarity notes
- ranked alternatives
- non-medical review disclaimer

## Portfolio Signal

This repo supports:

- consumer AI product research
- ingredient label analysis
- product recommendation systems
- trust and safety UX
- natural/organic store intelligence
- Python CLI tooling

