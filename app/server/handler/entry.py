from inspect import iscoroutinefunction
from catalog.dispatch import DispatchRecord, dispatch
from index_type import about, album, articles, errpage, files, messages

from . import documents, fixpath, response, staticroot


def _handle_assets(d: DispatchRecord):
    if d.is_dir_request:
        return response.error(404)

    asset_dirfile = d.real_layer_dir / d.rest_dirfile
    return response.static_file(asset_dirfile, d.query)


_handle_map = {
    'assets': _handle_assets,
    'articles': articles.handle_articles,
    'about': about.handle_about,
    'album': album.handle_album,
    'messages': messages.handle_messages,
    'files': files.handle_files,
    'documents': documents.handle_documents,
}


async def resolve(uri_path: str, query: dict, request):
    path, redirect, is_dir = fixpath.formalized_path(uri_path)

    if redirect:
        return response.redirect(path, is_dir, request)


    if path.as_posix() == '/err':
        return errpage.errpage(query, request.headers)


    root_asset = staticroot.try_root_asset(path, query)
    if root_asset:
        return root_asset


    d = dispatch(path, is_dir, query, request)
    if d:
        route = _handle_map[d.index_type]
        if iscoroutinefunction(route):
            return await route(d)
        else:
            return route(d)


    return response.error(404)