"""Integration check; uses a temporary gallery and leaves the real gallery alone."""
import base64
from contextlib import asynccontextmanager
from io import BytesIO
import json
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient
import numpy as np
from PIL import Image

from app import app
from clip import CLIP
from gallery import Gallery, ROOT


def main():
    model = CLIP()
    with TemporaryDirectory() as directory:
        gallery = Gallery(model, directory)
        app.state.gallery = gallery
        # Replace startup so the check never writes the production gallery.
        @asynccontextmanager
        async def test_lifespan(application):
            application.state.gallery = gallery
            yield
        app.router.lifespan_context = test_lifespan
        with TestClient(app) as client:
            app.state.gallery = gallery
            assert client.get('/').status_code == 200
            assert client.get('/api/gallery').json()['count'] == 10
            cases = json.loads((ROOT / 'demo_data/cases.json').read_text(encoding='utf-8'))
            for case in cases['cases']:
                row = gallery.rows[case['query_index']]
                if case['direction'] == 'text_to_image':
                    response = client.post('/api/search/text', data={'text': row['text']})
                else:
                    with open(row['img'], 'rb') as image:
                        response = client.post('/api/search/image', files={'image': ('query.jpg', image, 'image/jpeg')})
                assert response.status_code == 200, response.text
                result = response.json()
                assert result['results'][0]['id'] == case['expected_article_id']
                assert len(result['scores']) == 10
                scores = [r['score'] for r in result['scores']]
                assert scores == sorted(scores, reverse=True)
                png = base64.b64decode(result['chart'].split(',')[1])
                with Image.open(BytesIO(png)) as chart:
                    chart.verify()
                print(case['case_id'], 'HTTP + ranking + chart PASS', flush=True)
            assert client.post('/api/search/text', data={'text': ' '}).status_code == 400
            assert client.post('/api/search/text', data={'text': 'cat', 'top_k': 0}).status_code == 400
            assert client.post('/api/search/image', files={'image': ('bad.jpg', b'bad', 'image/jpeg')}).status_code == 400
            assert client.get('/api/images/missing').status_code == 404
            with open(gallery.rows[0]['img'], 'rb') as image:
                added = client.post('/api/gallery', data={'text': 'A person with artwork.'},
                                    files={'image': ('own.jpg', image, 'image/jpeg')})
            assert added.status_code == 200, added.text
            assert added.json()['count'] == 11
            assert client.get('/api/images/' + added.json()['id']).status_code == 200
            reloaded = Gallery(model, directory)
            assert len(reloaded.rows) == 11
            np.testing.assert_array_equal(reloaded.images, gallery.images)
            np.testing.assert_array_equal(reloaded.texts, gallery.texts)
            app.state.gallery = reloaded
            assert client.post('/api/search/text', data={'text': 'artwork'}).json()['count'] == 11
            with open(reloaded.rows[0]['img'], 'rb') as image:
                assert client.post('/api/search/image', files={'image': ('query.jpg', image, 'image/jpeg')}).json()['count'] == 11
            print('PASS: validation, upload, persistence, both searches after reload', flush=True)


if __name__ == '__main__':
    main()
