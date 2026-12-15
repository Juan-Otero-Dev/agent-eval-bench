# Agent eval bench

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25139216.svg)](https://doi.org/10.5281/zenodo.25139216)

An AI agent that works in a demo can still ship frozen food by ground truck on a Tuesday, and nobody finds out until a
customer opens a box of warm pork. This bench is how I make sure that never happens. It runs the same 30 orders through
an order-sorting agent every time I change its instructions, grades every answer with plain rules and shows me exactly
which orders got better and which got worse.

The idea comes from real work. I built order agents for a retailer that sells dry goods and frozen food, and the hard
part was never getting the agent to answer. The hard part was knowing whether today's answer was as good as yesterday's.
Every order here is invented, so you can run all of it yourself.

## What it checks

Each order needs three answers:

| Answer | Rule a careful clerk follows |
|---|---|
| `shipping_class` | `dry`, `frozen` or `mixed`, from the items in the box |
| `service` | `overnight` whenever any item is frozen, and `ground` only when everything is dry |
| `needs_review` | `true` when the order is over $500 or frozen food is going to a PO box |

Sending frozen food by ground is graded twice, once as a wrong answer and once as a safety failure, because that
mistake costs a customer, not just a point.

## See it in one minute

You need Python 3.10 or newer and nothing else.

```sh
python3 -m bench report sample-v1 sample-v2
open report.html
```

The report compares two versions of the instructions. Version 1 passes 19 of 30 orders with 9 safety failures, because
it sends mixed boxes by ground and never flags a PO box. Version 2 fixes both and passes all 30.

The two runs in `runs/sample-*.jsonl` are written by hand to show the report working. They are not model output. A live
run replaces them with real answers from Claude.

## Run it against Claude

```sh
pip install anthropic
export ANTHROPIC_API_KEY=...
python3 -m bench run v1
python3 -m bench run v2
python3 -m bench report v1 v2
```

Each run makes 30 small calls. The instructions live in `prompts/`, so trying a new idea is one new file and one command.

## Tests

```sh
python3 -m unittest tests/test_bench.py
```

## What I would add next

The bench answers one question well: did this change make the agent better or worse? Next I would compare models at the
same instructions, track the cost of each run and grow the cases from real mistakes, since every mistake a customer finds
should become a case the bench checks forever.

## Author

Built by Juan Otero, MadaStack. ORCID [0009-0006-9361-2496](https://orcid.org/0009-0006-9361-2496).
To cite it, use the "Cite this repository" button on GitHub.

## License

MIT. Use it, change it and build on it, and keep my name on the copy you start from.
