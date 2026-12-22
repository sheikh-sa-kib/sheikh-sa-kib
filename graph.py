"""Draws assets/graph.svg: contributions per day for the last 31 days."""
import json, os, urllib.request

USER = "sheikh-sa-kib"


def fetch():
    query = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as res:
        weeks = json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]][-31:]


def draw(days):
    top = max(max(c for _, c in days), 4)
    pts = [(70 + i * 1090 / (len(days) - 1), 270 - c * 200 / top) for i, (_, c) in enumerate(days)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    grid = "".join(f'<path d="M70 {270 - k * 50}H1160" stroke="#333"/><text x="55" y="{275 - k * 50}" text-anchor="end">{round(top * k / 4)}</text>' for k in range(5))
    marks = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"/><text x="{x:.1f}" y="295" text-anchor="middle">{int(d[8:])}</text>' for (x, y), (d, _) in zip(pts, days))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 330" fill="#fff" font-family="Segoe UI,Arial,sans-serif" font-size="14">
<rect width="1200" height="330" fill="#000"/><text x="600" y="38" font-size="22" text-anchor="middle">Sakib's Contribution Graph</text>
{grid}<polygon points="70,270 {line} 1160,270" fill="#fff" opacity=".1"/><polyline points="{line}" fill="none" stroke="#fff" stroke-width="3"/>{marks}
<text x="600" y="320" text-anchor="middle">Days</text></svg>'''


if __name__ == "__main__":
    with open("assets/graph.svg", "w") as f:
        f.write(draw(fetch()))
