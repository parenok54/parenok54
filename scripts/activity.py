"""Render the public GitHub calendar and primary languages without third-party widgets."""
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent': 'parenok54-profile'}), timeout=30) as response:
        return response.read().decode()


def render(page, repos):
    days = sorted(re.findall(r'data-date="([\d-]+)"[^>]*data-level="([0-4])"', page))
    if len(days) < 360:
        raise ValueError('Incomplete contribution calendar')
    count = sum(int(v.replace(',', '')) for v in re.findall(r'>([\d,]+) contributions? on ', page))
    if not count and any(level != '0' for _, level in days):
        raise ValueError('Missing contribution counts')
    langs = Counter(r['language'] for r in repos if r['language'])
    top = '   ·   '.join(f'{escape(k)} {v}' for k, v in langs.most_common(4))
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="334" viewBox="0 0 1100 334">
    <style>text{{font-family:Arial,sans-serif;fill:#eaecef}}@media(prefers-reduced-motion:reduce){{.snake{{display:none}}}}</style>
    <rect width="1100" height="334" fill="#0d1016"/>
    <text x="46" y="52" font-size="26" font-weight="bold">{count} contributions over the past year</text>
    <text x="1054" y="52" text-anchor="end" font-size="23">{len(repos)} public repositories</text>''']
    colors = ['#242932','#722039','#b52141','#ee2548','#ff788b']
    start = date.fromisoformat(days[0][0])
    for day, level in days:
        week, weekday = divmod((date.fromisoformat(day)-start).days, 7)
        out.append(f'<rect x="{47+19*week}" y="{83+19*weekday}" width="15" height="15" rx="3" fill="{colors[int(level)]}"/>')
    path = 'M54 90' + ''.join(f' H{1042 if row%2==0 else 54}' + (' v19' if row<6 else '') for row in range(7))
    out.append(f'''<path class="snake" d="{path}" fill="none" stroke="#ff3956" stroke-linecap="round" stroke-width="11" stroke-dasharray="76 7200">
      <animate attributeName="stroke-dashoffset" from="76" to="-7200" dur="29s" repeatCount="indefinite"/></path>
    <text x="46" y="261" font-size="20" letter-spacing="2" style="fill:#a8b2c1">REPOSITORIES BY PRIMARY LANGUAGE</text>
    <text x="46" y="303" font-size="26">{top}</text></svg>''')
    return '\n'.join(out)


if __name__ == '__main__':
    calendar = fetch('https://github.com/users/parenok54/contributions')
    repos = json.loads(fetch('https://api.github.com/users/parenok54/repos?per_page=100'))
    Path('assets/activity.svg').write_text(render(calendar, repos), encoding='utf8')
