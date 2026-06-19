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

Optional live Kimi/ZenMux buyer guidance:

```bash
export ZENMUX_API_KEY="your_api_key_here"
export ZENMUX_MODEL="moonshotai/kimi-k2.7-code-free"
PYTHONPATH=src python3 -m product_trust.cli scan examples/product.json examples/alternatives.json --llm
```

The API key is read from the environment and should never be committed. Without `--llm`, the repo runs fully offline.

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
- optional Kimi/ZenMux buyer guidance when `--llm` is enabled

## Portfolio Signal

This repo supports:

- consumer AI product research
- ingredient label analysis
- product recommendation systems
- trust and safety UX
- natural/organic store intelligence
- Python CLI tooling
