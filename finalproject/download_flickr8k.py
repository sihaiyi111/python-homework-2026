"""Download a deterministic Flickr8k subset from the GitHub release.

HTTP range reads retrieve only selected ZIP members, not the full 1.1 GB archive.
"""
import io
import json
from pathlib import Path
import urllib.request
import time
import zipfile
import struct
import zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
BASE = 'https://github.com/jbrownlee/Datasets/releases/download/Flickr8k/'


class RemoteZip(io.RawIOBase):
    def __init__(self, url, size):
        self.url, self.size, self.position = url, size, 0
        self.cache_start, self.cache = 0, b''

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.position = offset if whence == 0 else (self.position if whence == 1 else self.size) + offset
        return self.position

    def tell(self):
        return self.position

    def read(self, size=-1):
        end = min(self.size, self.position + size) if size >= 0 else self.size
        if end <= self.position:
            return b''
        if self.cache_start <= self.position and end <= self.cache_start + len(self.cache):
            data = self.cache[self.position - self.cache_start:end - self.cache_start]
            self.position = end
            return data
        requested_end = min(self.size, max(end, self.position + 262144))
        # Different query strings prevent a shared proxy caching a previous range.
        request = urllib.request.Request(self.url + '?range=' + str(self.position) + '-' + str(requested_end),
                                         headers={'Range': f'bytes={self.position}-{requested_end - 1}'})
        for attempt in range(6):
            try:
                with urllib.request.urlopen(request, timeout=45) as response:
                    if response.status != 206:
                        raise RuntimeError('Server did not honor HTTP Range; no full archive downloaded.')
                    data = response.read()
                break
            except (OSError, urllib.error.URLError):
                if attempt == 5:
                    raise
                time.sleep(1 + attempt)
        if len(data) != requested_end - self.position:
            raise RuntimeError('Incomplete HTTP range response')
        self.cache_start, self.cache = self.position, data
        data = data[:end - self.position]
        self.position = end
        return data


def main(count=60):
    folder = ROOT / 'datasets/flickr8k'
    images = folder / 'images'
    images.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(BASE + 'Flickr8k_text.zip', timeout=90) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    captions = {}
    for line in archive.read('Flickr8k.token.txt').decode('utf-8').splitlines():
        key, caption = line.split('\t', 1)
        name, index = key.rsplit('#', 1)
        captions.setdefault(name, []).append(caption.strip())
    # Evenly sample the official test split to avoid taking only adjacent filenames.
    names = sorted(archive.read('Flickr_8k.testImages.txt').decode().splitlines())
    selected = [names[i * len(names) // count] for i in range(count)]
    print('Reading remote image archive directory...', flush=True)
    remote = RemoteZip(BASE + 'Flickr8k_Dataset.zip', 1115419746)
    with zipfile.ZipFile(remote) as photos:
        members = {Path(info.filename).name: info for info in photos.infolist() if info.filename.endswith('.jpg')}
        def fetch(name):
            path = images / name
            if not path.exists():
                info = members[name]
                stream = RemoteZip(BASE + 'Flickr8k_Dataset.zip', 1115419746)
                stream.seek(info.header_offset)
                header = stream.read(30)
                if header[:4] != b'PK\x03\x04':
                    raise RuntimeError('Invalid ZIP member header')
                filename_length, extra_length = struct.unpack('<HH', header[26:30])
                stream.seek(info.header_offset + 30 + filename_length + extra_length)
                compressed = stream.read(info.compress_size)
                data = zlib.decompress(compressed, -15) if info.compress_type == zipfile.ZIP_DEFLATED else compressed
                if len(data) != info.file_size or (zlib.crc32(data) & 0xffffffff) != info.CRC:
                    raise RuntimeError('Image CRC mismatch: ' + name)
                path.write_bytes(data)
            return dict(id='flickr8k_' + Path(name).stem, image='images/' + name,
                        text=captions[name][0], captions=captions[name], source='flickr8k')
        records = []
        with ThreadPoolExecutor(max_workers=6) as pool:
            for index, record in enumerate(pool.map(fetch, selected)):
                records.append(record)
                print(f'{index + 1}/{count} {record["image"]}', flush=True)
    manifest = dict(dataset='Flickr8k', split='official test split subset', count=len(records),
                    selection='sorted filenames, evenly spaced, first caption indexed; all five retained',
                    source=BASE, records=records)
    (folder / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    notice_url = 'https://raw.githubusercontent.com/jbrownlee/Datasets/master/Flickr8k_Dataset.names'
    with urllib.request.urlopen(notice_url, timeout=60) as response:
        (folder / 'SOURCE_NOTICE.txt').write_bytes(response.read())
    print('DONE: manifest and source notice saved.', flush=True)


if __name__ == '__main__':
    main()
