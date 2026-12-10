"""Turn graded runs into one HTML page a person can read in a minute."""
from html import escape

from bench.grade import grade

STYLE = """
body { font: 16px/1.5 system-ui, sans-serif; max-width: 60rem; margin: 2rem auto; padding: 0 1rem; color: #1a1a1a; }
table { border-collapse: collapse; width: 100%; margin: 1rem 0 2rem; }
th, td { border-bottom: 1px solid #ddd; padding: .4rem .6rem; text-align: left; vertical-align: top; }
.fail { color: #a40000; }
"""


def build_report(cases, runs):
    """cases maps order id to case; runs maps a version name to {order id: answer}."""
    graded = {
        version: {order_id: grade(cases[order_id], answer) for order_id, answer in answers.items()}
        for version, answers in runs.items()
    }
    first, last = list(runs)[0], list(runs)[-1]
    changed = [order_id for order_id in cases if bool(graded[first][order_id]) != bool(graded[last][order_id])]

    summary_rows = "".join(
        f"<tr><th scope='row'>{escape(version)}</th>"
        f"<td>{sum(not problems for problems in results.values())} of {len(results)}</td>"
        f"<td>{sum(any(p.startswith('safety') for p in problems) for problems in results.values())}</td></tr>"
        for version, results in graded.items()
    )
    changed_rows = "".join(
        f"<tr><th scope='row'>{escape(order_id)}</th>"
        f"<td>{', '.join(escape(item['name']) for item in cases[order_id]['order']['items'])}</td>"
        + "".join(
            f"<td class='{'fail' if graded[version][order_id] else ''}'>"
            f"{'<br>'.join(map(escape, graded[version][order_id])) or 'passed'}</td>"
            for version in (first, last)
        )
        + "</tr>"
        for order_id in changed
    )
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Agent eval bench: {escape(first)} vs {escape(last)}</title><style>{STYLE}</style></head>
<body>
<header><h1>Agent eval bench</h1><p>{len(cases)} orders, graded by plain rules.</p></header>
<main>
<section aria-labelledby="summary">
<h2 id="summary">Results by prompt version</h2>
<table><thead><tr><th scope="col">Version</th><th scope="col">Passed</th><th scope="col">Safety failures</th></tr></thead>
<tbody>{summary_rows}</tbody></table>
</section>
<section aria-labelledby="changed">
<h2 id="changed">Orders that changed between {escape(first)} and {escape(last)}</h2>
<table><thead><tr><th scope="col">Order</th><th scope="col">Items</th><th scope="col">{escape(first)}</th><th scope="col">{escape(last)}</th></tr></thead>
<tbody>{changed_rows}</tbody></table>
</section>
</main>
</body>
</html>
"""
