from pathlib import Path

from PIL import Image


def image_with_meta(
    dirfile: Path, path: str, max_width: int | None = None, alt: str | None = None
):
    size = Image.open(dirfile).size

    if max_width:
        path = '%s?w=%d' % (path, max_width)
        new_size = (max_width, size[1] * max_width // size[0])
        size = new_size

    new_alt = dirfile.name if not alt else alt

    return {
        'path': path,
        'size': size,
        'alt': new_alt
    }


def lang_nodash(lang: str | None):
    return lang.replace('-', '_') if lang else None