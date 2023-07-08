from pathlib import PurePath
import re
from urllib.parse import unquote


def formalized_path(uri_path: str):
    path = uri_path
    redirect = False

    if not path.startswith('/'):
        path = '/' + path
        redirect = True

    unquoted = unquote(path)
    if unquoted != path:
        if next(re.finditer('%2[Ff]', path), None):
            redirect = True
        path = unquoted

    if path.startswith('//'):
        path = path[1:]
        redirect = True

    is_dir = path.endswith('/')
    
    pure_path = PurePath(path).as_posix()
    if is_dir and not pure_path.endswith('/'):
        pure_path += '/'

    if pure_path != path:
        path = pure_path
        redirect = True

    return PurePath(path), redirect, is_dir