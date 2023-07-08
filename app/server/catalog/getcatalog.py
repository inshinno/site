from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from . import getindex
from .wrapper import DictWrapper


internal_storage = Path('../storage/internal')
roaming_storage = Path('../storage/roaming')


def _load_catalog(dir: Path, with_sublayers: bool, catalog: dict):
    has_index = getindex.load_index(dir, catalog)

    if has_index and with_sublayers:
        tmp_sublayers = {}
        if 'sublayers' in catalog:
            tmp_sublayers = catalog['sublayers']
        catalog['sublayers'] = {}
        
        for sub in dir.iterdir():
            if sub.is_dir():
                if sub.name in tmp_sublayers:
                    # avoid depth-first search reads on the file system
                    catalog['sublayers'][sub.name] = tmp_sublayers[sub.name]
                else:
                    sub_catalog = _load_catalog(sub, with_sublayers, {})
                    if sub_catalog:
                        catalog['sublayers'][sub.name] = sub_catalog

        if catalog['sublayers'] == {}:
            del catalog['sublayers']
    
    return catalog


def _seek_catalog_parent(layers: list, catalog: dict):
    if not layers:
        raise ValueError('seek catalog parent on root catalog')
    
    sub_name = layers[0]
    
    if len(layers) == 1:
        if 'sublayers' not in catalog:
            catalog['sublayers'] = {}
        if sub_name not in catalog['sublayers']:
            catalog['sublayers'][sub_name] = {}

        return catalog

    # len(layers) >= 2:

    if 'sublayers' in catalog and sub_name in catalog['sublayers']:
        return _seek_catalog_parent(layers[1:], catalog['sublayers'][sub_name])
    else:
        return None


internal_catalog = _load_catalog(internal_storage, True, {})
roaming_catalog = _load_catalog(roaming_storage, True, {})


def _choose_catalog(real_dir: Path):
    global internal_storage, internal_catalog
    global roaming_storage, roaming_catalog

    for catalog, storage in [
        (internal_catalog, internal_storage.resolve()),
        (roaming_catalog, roaming_storage.resolve())
    ]:
        if real_dir.is_relative_to(storage):
            layers = list(real_dir.relative_to(storage).parts)
            return layers, catalog, storage
    
    return None, None, real_dir


def sync_catalog(dir: Path, with_sublayers: bool):
    real_dir = dir.resolve()

    layers, catalog, storage = _choose_catalog(real_dir)

    if layers is None or catalog is None: return

    if layers == []: # real_dir.samefile(storage)
        new_catalog = _load_catalog(storage, with_sublayers, catalog)

        global internal_catalog, roaming_catalog

        if catalog == internal_catalog:
            internal_catalog = new_catalog
        elif catalog == roaming_catalog:
            roaming_catalog = new_catalog

    else:
        sub_name = layers[-1]
        parent_catalog = _seek_catalog_parent(layers, catalog)

        # Catalogs only includes directories that have an index,
        # so if neither this directory nor its direct parent directory has an index,
        # this directory won't be included in the catalog
        if parent_catalog is None: return

        new_catalog = parent_catalog['sublayers'][sub_name]
        parent_catalog['sublayers'][sub_name] = (
            _load_catalog(real_dir, with_sublayers, new_catalog)
        )

        if parent_catalog['sublayers'][sub_name] == {}:
            del parent_catalog['sublayers'][sub_name]
        
        if parent_catalog['sublayers'] == {}:
            del parent_catalog['sublayers']


def _start_catalog_watcher():
    class StorageListener(FileSystemEventHandler):
        def on_modified(self, event):
            path = Path(event.src_path)
            if path.is_dir():
                sync_catalog(path, True)

    event_handler = StorageListener()
    observer = Observer()

    for path in [internal_storage, roaming_storage]:
        observer.schedule(event_handler, path, recursive=True)

    observer.start()
    return observer


catalog_watcher = _start_catalog_watcher()


def get_unified_catalog():
    return (
        DictWrapper(internal_catalog, roaming_catalog),
        (internal_storage, roaming_storage)
    )

