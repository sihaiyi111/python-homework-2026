"""Persistent gallery: JSON metadata and computed NumPy features in one snapshot."""
import json
import os
from pathlib import Path
from threading import RLock
import uuid

import numpy as np

ROOT = Path(__file__).resolve().parent


def resolve_image_path(raw):
    """Resolve gallery paths saved on another machine to this project checkout."""
    raw = str(raw)
    original = Path(raw)
    if original.exists():
        return str(original)
    if not original.is_absolute() and (ROOT / original).exists():
        return str(ROOT / original)
    normalized = raw.replace('\\', '/')
    for marker in ('demo_data/', 'datasets/', 'gallery_data/'):
        index = normalized.find(marker)
        if index >= 0:
            candidate = ROOT / normalized[index:]
            if candidate.exists():
                return str(candidate)
    return raw


class Gallery:
    def __init__(self, model, directory=None):
        self.model = model
        self.directory = Path(directory) if directory else ROOT / 'gallery_data'
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = RLock()
        self.path = self.directory / 'gallery.npz'
        if self.path.exists():
            with np.load(self.path, allow_pickle=False) as data:
                self.rows = json.loads(str(data['records']))
                for row in self.rows:
                    row['img'] = resolve_image_path(row['img'])
                self.images = data['images']
                self.texts = data['texts']
        else:
            source = json.loads((ROOT / 'demo_data/cases.json').read_text(encoding='utf-8'))
            self.rows = [dict(id=row['article_id'], text=row['text'], source='demo',
                              img=str(ROOT / 'demo_data' / row['image']))
                         for row in source['gallery']]
            # Compute with the student's encoders, never substitute reference features.
            self.images = np.concatenate([model.encode_image(row['img']) for row in self.rows])
            self.texts = model.encode_text([row['text'] for row in self.rows])
            self.save(self.rows, self.images, self.texts)

    def save(self, rows, images, texts):
        temporary = self.directory / 'gallery.tmp.npz'
        np.savez_compressed(temporary, records=json.dumps(rows, ensure_ascii=False),
                            images=images, texts=texts)
        os.replace(temporary, self.path)

    def add(self, image, text):
        """Store an uploaded image and its caption as a new searchable pair."""
        with self.lock:
            identifier = uuid.uuid4().hex
            path = self.directory / (identifier + '.jpg')
            image.save(path, format='JPEG')
            try:
                image_feature = self.model.encode_image(path)
                text_feature = self.model.encode_text(text)
                row = dict(id=identifier, img=str(path), text=text, source='user')
                rows = self.rows + [row]
                images = np.concatenate([self.images, image_feature])
                texts = np.concatenate([self.texts, text_feature])
                self.save(rows, images, texts)
            except Exception:
                path.unlink(missing_ok=True)
                raise
            self.rows, self.images, self.texts = rows, images, texts
            return row

    def search(self, query, kind, top_k):
        with self.lock:
            if kind == 'text':
                scores = self.model.similarity(self.images, self.model.encode_text(query))[:, 0]
            else:
                scores = self.model.similarity(self.model.encode_image(query), self.texts)[0]
            order = self.model.rank(scores)
            ranked = [dict(id=self.rows[int(i)]['id'], text=self.rows[int(i)]['text'],
                           source=self.rows[int(i)]['source'], score=float(scores[i]),
                           image_url='/api/images/' + self.rows[int(i)]['id']) for i in order]
            return ranked[:top_k], ranked
