from datetime import datetime, timezone
from pathlib import Path, PurePath
import math
import os
import re

import babel.dates
import requests
from catalog.cache import Cache
from catalog.dispatch import DispatchRecord
from handler.helper import lang_nodash
from handler.response import redirect
from handler.template import template
from index_type.article_lib.pagination import select_page
from PIL import ExifTags, Image

from .article_lib.layernav import general_layer_nav


def insert_consecutive_list(d: dict[int, dict], l: list[dict]):
    keys = list(d.keys())
    consecutive_keys = (
        [keys[0]] +
        [keys[i] for i in range(1, len(keys)) if d[keys[i]] != d[keys[i-1]]]
    )
    for i in consecutive_keys:
        l[i].update(d[i])
    return l


def coord_from_exif(exif: Image.Exif):
    gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)

    lat = gps_ifd.get(ExifTags.GPS.GPSLatitude)
    lng = gps_ifd.get(ExifTags.GPS.GPSLongitude)
    north = gps_ifd.get(ExifTags.GPS.GPSLatitudeRef) != 'S'
    east = gps_ifd.get(ExifTags.GPS.GPSLongitudeRef) != 'W'

    if not lat or not lng:
        return None

    lat = (1 if north else -1) * float(lat[0] + lat[1] / 60 + lat[2] / 3600)
    lng = (1 if east else -1) * float(lng[0] + lng[1] / 60 + lng[2] / 3600)
    coord = (round(lat, 6), round(lng, 6))

    if math.isnan(lat) or math.isnan(lng):
        return None

    return coord


class GeoDescriptionCache(Cache[tuple[tuple[float, float], str], str]):
    def update(self, key):
        coord, lang = key
        lat, lng = coord
        try:
            api_sk = os.environ['AZURE_MAP_KEY']

            api_url = (
                'https://atlas.microsoft.com/reverseGeocode?api-version=2023-06-01&coordinates=%f,%f&subscription-key=%s'
                % (lng, lat, api_sk)
            )
            api_headers = {
                'Accept-Language': lang
            }
            map_data = requests.get(api_url, headers=api_headers, timeout=1).json()

            return map_data['features'][0]['properties']['address']['formattedAddress']
        except Exception as e:
        	# Access to the API can be denied for any issues, including
        	# missing secret keys, invalid parameters, or network disruptions.
            return None


geolocations = GeoDescriptionCache()


def geo_display(coord: tuple[float, float], lang: str):
    return geolocations.get((coord, lang)) or '%+06.4f%+07.4f/' % coord


front_matter_matcher = re.compile(r'^-{3,}\n.*\n-{3,}\n', re.S)


def interpret_album(content: str):
    parts = []
    text = ''

    front_match = front_matter_matcher.match(content)
    if front_match:
        content = content[front_match.end() + 1:]

    for line in content.splitlines():
        if line.startswith('<') and line.endswith('>'):
            entry = { 'picture': line[1:-1] }
            text = text.strip()
            if text:
                entry['text'] = text
                text = ''
            parts.append(entry)
        else:
            text += line + '\n'

    if text:
        parts.append({ 'text': text.strip() })

    return parts


def album_add_info(
    album: list, real_layer_dir: Path, layer_path: PurePath, lang: str
):
    picture_meta = {}

    for i, entry in enumerate(album):
        if 'picture' not in entry:
            continue

        dirfile = real_layer_dir / 'assets' / entry['picture']
        path = layer_path / 'assets' / entry['picture']

        image = Image.open(dirfile)

        entry['picture'] = {
            'path': path,
            'size': image.size,
            'alt': entry['picture']
        }

        exif = image.getexif()

        date = (
            exif.get(ExifTags.Base.DateTimeOriginal)
            or exif.get(ExifTags.Base.DateTime)
        )
        if date:
            date = datetime.strptime(date, '%Y:%m:%d %H:%M:%S')
        if not date:
            date = datetime.fromtimestamp(
                dirfile.stat().st_mtime, tz=timezone.utc
            )
        date = babel.dates.format_date(date, format='short', locale=lang_nodash(lang))

        coord = coord_from_exif(exif)

        picture_meta[i] = {
            'meta': {
                'date': date,
                'coord': coord
            }
        }

    return insert_consecutive_list(picture_meta, album)


class AlbumCache(Cache[tuple[Path, PurePath, str], list]):
    @staticmethod
    def check_time(key):
        real_layer_dir, _, _ = key
        dirfile = real_layer_dir / 'index.md'
        return dirfile.stat().st_mtime if dirfile.exists() else None

    @staticmethod
    def update(key):
        real_layer_dir, layer_path, lang = key
        dirfile = real_layer_dir / 'index.md'
        article = dirfile.read_text()
        album = interpret_album(article)

        if not album:
            return None
        
        return album_add_info(album, real_layer_dir, layer_path, lang)


albums = AlbumCache()


def handle_album(d: DispatchRecord):
    if not d.is_dir_request:
        return redirect(d.layer_path, True, d.request)

    album = albums.get((d.real_layer_dir, d.layer_path, d.lang)) or []

    per_page = 6
    current_page = int(d.query['p']) if 'p' in d.query else 1

    album, pages_num = select_page(album, per_page, current_page)

    return template(
        's/album.jinja',

        album=album,
        geo_display = geo_display,
        pages_num=pages_num,
        current_page=current_page,

        title=d.title,
        branch=d.branch,
        branch_path=d.branch_path,
        lang=d.lang,
        navigators=d.navigators,
        layer_nav=general_layer_nav(d.layer_path, d.parent_layer, d.sublayers, d.lang)
    )
