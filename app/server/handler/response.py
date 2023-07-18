import mimetypes
import sys
import tempfile
from pathlib import Path, PurePath
from urllib.parse import quote, urljoin

import magic
from catalog.cache import Spool
from PIL import Image
from starlette.requests import Request
from starlette.responses import (FileResponse, JSONResponse, RedirectResponse,
                                 Response)


def error(code: int):
    return JSONResponse({'err': code}, status_code=code)


def redirect(path: PurePath, is_dir: bool, request: Request):
    url = quote(path.as_posix())

    if is_dir and not url.endswith('/'):
        url += '/'

    if request.url.query:
        url += '?' + request.url.query

    # use absolute URL for redirect responses
    if url.startswith('/'):
        url = urljoin(str(request.base_url), url)
    else:
        url = urljoin(str(request.url), url)

    return RedirectResponse(url)


def redirect_get(path: PurePath, is_dir: bool, request: Request):
    resp = redirect(path, is_dir, request)
    resp.status_code = 303

    return resp


class ImageSpool(Spool[
    tuple[Path, int], tempfile.SpooledTemporaryFile[bytes]
]):
    @staticmethod
    def check_time(key):
        dirfile, _ = key
        return dirfile.stat().st_mtime if dirfile.exists() else None

    @staticmethod
    def update(key):
        dirfile, target_width = key

        img = Image.open(dirfile)
        img_format = img.format

        img.thumbnail((target_width, sys.maxsize))

        f = tempfile.SpooledTemporaryFile(prefix='cc_imgcache_')
        img.save(f, format=img_format)

        return f


image_spool = ImageSpool()


def _image(dirfile: Path, query: dict, mime: str):
    if 'w' in query or 'h' in query:
        try:
            img = Image.open(dirfile)

            w = int(query['w']) if 'w' in query else sys.maxsize
            h = int(query['h']) if 'h' in query else sys.maxsize

            target_width = min(w, img.width * h // img.height)

            f = image_spool.get((dirfile, target_width))
            if not f:
                raise FileNotFoundError()

            f.seek(0)
            return Response(f.read(), media_type=mime)
        except:
            return error(400)

    return FileResponse(dirfile, media_type=mime)


def static_file(dirfile: Path, query: dict = {}, mime: str | None = None):
    if not dirfile.is_file():
        return error(404)

    use_mime = mime or (
        mimetypes.guess_type(dirfile, strict=False)[0]
        or magic.from_file(dirfile, mime=True)
    )

    if use_mime.startswith('image/'):
        return _image(dirfile, query, use_mime)

    return FileResponse(dirfile, media_type=use_mime)


def static_data(data: bytes, exact_mime: str):
    return Response(
        data, 
        media_type=None,  # don't guess charset
        headers={
            'Content-Type': exact_mime
        }
    )
