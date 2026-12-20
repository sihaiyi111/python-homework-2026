"""Regenerate report figures from the running local application."""
import json
from pathlib import Path
import textwrap

import httpx
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image

ROOT = Path(__file__).resolve().parent


def main():
    figures = ROOT / 'figures'
    figures.mkdir(exist_ok=True)
    query = 'a dog playing outside'
    with httpx.Client(base_url='http://127.0.0.1:8000', timeout=120) as client:
        response = client.post('/api/search/text', data={'text': query, 'top_k': 3})
        response.raise_for_status()
        result = response.json()
    (ROOT / 'search_result.json').write_text(json.dumps(dict(query=query, count=result['count'],
                      results=result['results'], scores=result['scores']), ensure_ascii=False, indent=2), encoding='utf-8')
    # Images are loaded from the local dataset, not fabricated or generated.
    import numpy as np
    with np.load(ROOT.parent / 'gallery_data/gallery.npz', allow_pickle=False) as data:
        rows = {r['id']: r for r in json.loads(str(data['records']))}
    figure = Figure(figsize=(10, 3.1), layout='constrained')
    FigureCanvasAgg(figure)
    axes = figure.subplots(1, 3)
    for index, (axis, row) in enumerate(zip(axes, result['results'])):
        with Image.open(rows[row['id']]['img']) as image:
            axis.imshow(image)
        axis.set_title(f'Rank {index + 1} | cosine {row["score"]:.4f}', fontsize=10)
        axis.axis('off')
    figure.savefig(figures / 'retrieval.png', dpi=160)
    top = result['scores'][:10]
    figure = Figure(figsize=(10, 3.2), layout='constrained')
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    values = [r['score'] for r in top]
    axis.barh(range(10), values, color=['#444'] + ['#ccc'] * 9)
    axis.set_yticks(range(10), [str(i + 1) + '. ' + textwrap.shorten(r['text'], width=42, placeholder='...')
                              for i, r in enumerate(top)], fontsize=8)
    axis.invert_yaxis()
    axis.set(xlim=(0, max(values) + .1), xlabel='Cosine similarity (not probability)')
    axis.set_axisbelow(True)
    axis.grid(axis='x', color='#eee')
    for i, value in enumerate(values):
        axis.text(value + .008, i, f'{value:.4f}', va='center', fontsize=8)
    for spine in axis.spines.values():
        spine.set_visible(False)
    figure.savefig(figures / 'scores.png', dpi=160)
    print('Report figures generated from', result['count'], 'candidates')


if __name__ == '__main__':
    main()
