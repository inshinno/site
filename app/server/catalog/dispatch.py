from pathlib import Path, PurePath

from . import getcatalog, getnav

# dir  = folder path on file system
# path = request path in uri


class DispatchRecord:
    def __init__(
        self,
        index_type: str,
        real_layer_dir: Path,
        layer_path: PurePath,
        rest_dirfile: PurePath,
        is_dir_request: bool,
        query: dict[str, str],
        request,
        branch: str | None = None,
        branch_path: PurePath | None = None,
        lang: str | None = None,
        title: str | None = None,
        navigators: list = [],
        parent_layer: dict | None = None,
        sublayers: dict[str, dict] = {}
    ):
        self.branch = branch
        self.branch_path = branch_path
        self.index_type = index_type
        self.lang = lang
        self.title = title
        self.parent_layer = parent_layer
        self.navigators = navigators
        self.sublayers = sublayers
        self.real_layer_dir = real_layer_dir
        self.layer_path = layer_path
        self.rest_dirfile = rest_dirfile
        self.query = query
        self.request = request
        self.is_dir_request = is_dir_request


def _dispatch(
    path: PurePath, catalog: dict, storages: tuple,
    is_dir_request: bool, query: dict, request
):
    # path must begin with '/'
    if len(path.parts) < 1 or path.parts[0] != '/':
        return None

    index_type = 'noindex'
    layer_from = -1

    i = 0
    current_layer = catalog
    while i < len(path.parts):
        if i != 0:
            if 'sublayers' not in current_layer:
                break
            if path.parts[i] not in current_layer['sublayers']:
                break
            current_layer = current_layer['sublayers'][path.parts[i]]

        index_type = current_layer.get('index_type') or 'noindex'

        if layer_from == -1 and '_parent' in current_layer:
            layer_from = current_layer['_parent']

        i += 1
    
    if index_type == 'noindex':
        return None

    if i < len(path.parts):
        # requesting something *inside* a direct subdirectory named 'assets'
        if path.parts[i] == 'assets' and len(path.parts) > i + 1:
            index_type = 'assets'
            i += 1
        
        # Accept direct sublayers
        if index_type in ['articles']:
            if len(path.parts) > i + 1:
                return None
        
        # Accept all sublayers
        elif index_type not in ['files', 'documents', 'assets']:
            return None

    layer_path = PurePath().joinpath(*path.parts[:i])
    rest_dirfile = PurePath().joinpath(*path.parts[i:])

    storage = storages[layer_from if layer_from != -1 else 0]
    real_layer_dir = storage.joinpath(*path.parts[1:i])

    dispatch_ans = DispatchRecord(
        index_type, real_layer_dir, layer_path, rest_dirfile, is_dir_request, query, request
    )

    # Prepare additional info
    if dispatch_ans.index_type in ['articles', 'about', 'album', 'messages', 'files']:
        j = 0
        current_layer_j = catalog
        parent_layer_j = None
        
        while j < i:
            if j != 0:
                parent_layer_j = current_layer_j
                current_layer_j = current_layer_j['sublayers'][path.parts[j]]
                
            layer_path_j = PurePath().joinpath(*path.parts[0:j+1])

            if 'branch' in current_layer_j:
                dispatch_ans.branch = current_layer_j['branch']
                dispatch_ans.branch_path = layer_path_j
            
            dispatch_ans.navigators = getnav._concat_navigators(
                dispatch_ans.navigators, current_layer_j, parent_layer_j, layer_path_j
            )

            j += 1
        
        dispatch_ans.lang = current_layer.get('lang') or 'en'
        dispatch_ans.title = current_layer.get('title')
        dispatch_ans.sublayers = current_layer.get('sublayers') or {}
        dispatch_ans.parent_layer = parent_layer_j
            

    return dispatch_ans


def dispatch(
    path: PurePath, is_dir_request: bool, query: dict, request
):
    catalog, storages = getcatalog.get_unified_catalog()
    return _dispatch(path, catalog, storages, is_dir_request, query, request)
