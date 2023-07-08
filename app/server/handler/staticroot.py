from pathlib import Path, PurePath

from . import response


root_assets = Path('../frontend/assets')


def try_root_asset(path: PurePath, query: dict):
    root_asset_dirfile = root_assets.joinpath(*path.parts[1:])

    if root_asset_dirfile.is_file():
        return response.static_file(root_asset_dirfile, query)

    return None
