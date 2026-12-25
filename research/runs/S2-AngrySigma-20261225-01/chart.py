"""Render paired score differences at each training budget with no dependencies."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="912" height="498" '
           'viewBox="0 0 912 498" role="img" aria-labelledby="title desc">',
           '<title id="title">Qwen minus Astra, original and pronoun-mapped chrF</title>',
           '<desc id="desc">The mapped interval crosses zero at 121 training pairs. '
           'Both intervals are above zero at 242, 363 and 484 pairs.</desc>',
           '<rect width="912" height="498" fill="#fafbf9" rx="14"/>',
           '<g font-family="system-ui,sans-serif" fill="#1c3246">']

    def label(x, y, text, size=14, color='#1c3246', anchor='start', weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{text}</text>')

    def line(x1, y1, x2, y2, color, width=1):
        svg.append(f'<path d="M{x1:.2f} {y1} L{x2:.2f} {y2}" stroke="{color}" '
                   f'stroke-width="{width}"/>')

    def scale(delta):
        return 375 + 24 * delta

    label(26, 34, 'How much does pronoun choice change the gap?', 23, weight=700)
    label(26, 60, 'Qwen3-4B minus Astra high  ·  98 Meyer passages  ·  chrF points', 15)
    colors = ['#006f68', '#9d4812']
    for x, name, color in zip([28, 196], ['Original', 'Pronouns mapped'], colors):
        line(x, 87, x+25, 87, color, 4)
        label(x+33, 92, name, 15, color, weight=650)
    label(26, 125, 'Train pairs', 14, weight=650)
    label(822, 125, 'Gap', 14, anchor='middle', weight=650)
    for tick in range(-8, 15, 2):
        x = scale(tick)
        line(x, 136, x, 438, '#93a3aa' if tick == 0 else '#dce4e4', 2 if tick == 0 else 1)
        label(x, 125, f'{tick:+}' if tick else '0', 13, anchor='middle')
    for i, (key, n) in enumerate(zip(['base','10%','25%','50%','75%','Qwen'], [0,48,121,242,363,484])):
        y = 158 + 51*i
        label(75, y+5, n, 16, anchor='end', weight=650)
        for offset, color, panel in zip([-9, 9], colors, [data, data['pronoun_mapping']]):
            r = panel['by_budget'][key]
            lo, hi = map(scale, r['interval95'])
            center = scale(r['delta_chrF'])
            pos = y+offset
            line(lo, pos, hi, pos, color, 2)
            for x in (lo, hi):
                line(x, pos-4, x, pos+4, color, 2)
            svg.append(f'<circle cx="{center:.2f}" cy="{pos}" r="5" fill="{color}"/>')
            label(822, pos+5, format(r['delta_chrF'], '+.2f'), 14, color, 'middle', 650)
    label(26, 474, '95% paired chapter intervals  ·  One training seed  ·  Positive values favor Qwen', 14)
    return '\n'.join(svg + ['</g></svg>', ''])


if __name__ == '__main__':
    (HERE/'budget.svg').write_text(render(json.loads((HERE/'results.json').read_text())))
