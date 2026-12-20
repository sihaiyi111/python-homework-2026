"""Import downloaded Flickr8k manifest into the local gallery; run with server stopped."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')
import json

import numpy as np

from clip import CLIP
from gallery import Gallery, ROOT


def main():
    folder = ROOT / 'datasets/flickr8k'
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    model = CLIP()
    gallery = Gallery(model)
    existing = {r['id'] for r in gallery.rows}
    records = [r for r in manifest['records'] if r['id'] not in existing]
    for index, record in enumerate(records):
        row = dict(id=record['id'], text=record['text'], captions=record['captions'],
                   img=str(folder / record['image']), source='flickr8k')
        image = model.encode_image(row['img'])
        text = model.encode_text(row['text'])
        rows = gallery.rows + [row]
        images = np.concatenate([gallery.images, image])
        texts = np.concatenate([gallery.texts, text])
        gallery.save(rows, images, texts)
        gallery.rows, gallery.images, gallery.texts = rows, images, texts
        print(f'{index + 1}/{len(records)} imported {row["id"]}', flush=True)
    print('DONE. Total gallery rows:', len(gallery.rows), flush=True)


if __name__ == '__main__':
    main()
