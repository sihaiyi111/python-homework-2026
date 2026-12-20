"""Local FastAPI application for bidirectional image/text retrieval."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')

import base64
from contextlib import asynccontextmanager
from io import BytesIO
from threading import RLock

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image, ImageOps, UnidentifiedImageError

from clip import CLIP
from gallery import Gallery, ROOT

MAX_BYTES = 10 * 1024 * 1024
chart_lock = RLock()


@asynccontextmanager
async def lifespan(app):
    app.state.gallery = Gallery(CLIP())
    yield


app = FastAPI(title='Multimodal Gallery', lifespan=lifespan)


def load_image(upload):
    raw = upload.file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, '图片不能超过 10 MB')
    try:
        with Image.open(BytesIO(raw)) as image:
            if image.width * image.height > 25_000_000:
                raise HTTPException(413, '图片不能超过 2500 万像素')
            return ImageOps.exif_transpose(image).convert('RGB')
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(400, '无法读取图片，请使用有效的 JPG、PNG 等图片文件')


def check_text(text):
    text = text.strip()
    if not text or len(text) > 2000:
        raise HTTPException(400, '请输入 1–2000 个字符')
    return text


def result_payload(gallery, query, kind, top_k):
    if not 1 <= top_k <= 20:
        raise HTTPException(400, '返回数量应在 1–20 之间')
    results, ranked = gallery.search(query, kind, top_k)
    # Draw every candidate, in the same descending order as the result cards.
    with chart_lock:
        figure = Figure(figsize=(10, max(3.5, len(ranked) * .34)), layout='constrained', facecolor='#ffffff')
        FigureCanvasAgg(figure)
        axis = figure.subplots()
        values = [r['score'] for r in ranked]
        axis.barh(range(len(ranked)), values,
                  color=['#444444'] + ['#cccccc'] * (len(ranked) - 1), height=.65)
        labels = [str(i + 1).zfill(2) + '  ' + (r['text'][:38].encode('ascii', 'replace').decode() + '…')
                  for i, r in enumerate(ranked)]
        axis.set_yticks(range(len(ranked)), labels, fontsize=9, color='#746b5e')
        for i, value in enumerate(values):
            axis.text(value + .012 if value >= 0 else value - .012, i, f'{value:.3f}',
                      va='center', ha='left' if value >= 0 else 'right', fontsize=8, color='#776c5b')
        axis.invert_yaxis()
        axis.set(xlabel='Cosine similarity · not probability',
                 xlim=(min(-.04, min(values) - .12), max(.15, max(values) + .12)))
        axis.set_axisbelow(True)
        axis.grid(axis='x', color='#eeeae3', linewidth=.7)
        axis.tick_params(axis='both', length=0, labelcolor='#8d8375')
        for spine in axis.spines.values():
            spine.set_visible(False)
        axis.axvline(0, color='#d8d0c3', linewidth=.7)
        buffer = BytesIO()
        figure.savefig(buffer, format='png', dpi=120)
    return dict(results=results, scores=ranked, count=len(ranked),
                chart='data:image/png;base64,' + base64.b64encode(buffer.getvalue()).decode())


@app.get('/')
def home():
    return FileResponse(ROOT / 'web/index.html')


@app.get('/api/gallery')
def list_gallery():
    gallery = app.state.gallery
    with gallery.lock:
        return dict(count=len(gallery.rows), rows=[dict(id=r['id'], text=r['text'],
                    source=r['source'], image_url='/api/images/' + r['id']) for r in gallery.rows])


@app.get('/api/images/{identifier}')
def gallery_image(identifier: str):
    gallery = app.state.gallery
    with gallery.lock:
        row = next((r for r in gallery.rows if r['id'] == identifier), None)
        if row is None:
            raise HTTPException(404, '图片不存在')
        return FileResponse(row['img'])


@app.post('/api/search/text')
def search_text(text: str = Form(...), top_k: int = Form(3)):
    return result_payload(app.state.gallery, check_text(text), 'text', top_k)


@app.post('/api/search/image')
def search_image(image: UploadFile = File(...), top_k: int = Form(3)):
    picture = load_image(image)
    buffer = BytesIO()
    picture.save(buffer, format='PNG')
    buffer.seek(0)
    return result_payload(app.state.gallery, buffer, 'image', top_k)


@app.post('/api/gallery')
def add_image(image: UploadFile = File(...), text: str = Form(...)):
    text = check_text(text)
    row = app.state.gallery.add(load_image(image), text)
    return dict(id=row['id'], count=len(app.state.gallery.rows))
