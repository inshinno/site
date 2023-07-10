from pathlib import PurePath
from urllib.parse import urlparse, quote


def branch_or_title(layer: dict, default: str):
    return (
        layer['branch'] if 'branch' in layer
        else layer['title'] if 'title' in layer
        else default
    )


def is_hidden_layer(layer: dict):
    return layer.get('index_type') in ['assets', 'noindex']


def canonical_directory(path: PurePath):
    s = path.as_posix()
    if not s.endswith('/'):
        s += '/'
    return s


def _parse_navigators(
    prev_nav: list, layer: dict, pending: list, layer_path: PurePath,
    bypass_sublayer: str | None
):
    new_nav = []

    for item in pending:
        if isinstance(item, str):
            if item == 'branch_or_title':
                bot = branch_or_title(layer, layer_path.parts[-1])
                new_nav.append({
                    'label': [ bot, quote(layer_path.as_posix()) ]
                })

            elif item == 'sublayers' and 'sublayers' in layer:
                for sub_name, layer in layer['sublayers'].items():
                    if sub_name == bypass_sublayer or is_hidden_layer(layer):
                        continue

                    bot = branch_or_title(layer, sub_name)
                    new_nav.append({
                        'link': [ bot, quote((layer_path / sub_name).as_posix()) ]
                    })

            elif item == 'inherit':
                new_nav.extend(prev_nav)

        else:
            if not (isinstance(item, dict) and ('label' in item or 'link' in item)):
                continue

            entry = None

            if 'label' in item:
                entry = item['label']
            elif 'link' in item:
                entry = item['link']
                if len(entry) < 2:
                    raise ValueError('invalid link in navigators')

            if entry and len(entry) >= 2:
                if not urlparse(entry[1]).netloc and not PurePath(entry[1]).is_absolute():
                    entry[1] = quote((layer_path / entry[1]).as_posix())

            new_nav.append(item)

    return new_nav


def _concat_navigators(
    navigators: list, current_layer: dict, parent_layer: dict | None, layer_path: PurePath
):
    if parent_layer:
        prev_path = PurePath().joinpath(*layer_path.parts[:-1])

        if 'navigators' not in parent_layer:
            if 'sublayers' in parent_layer and len(parent_layer['sublayers']) < 50:
                navigators = _parse_navigators(
                    navigators, parent_layer, ['sublayers', 'inherit'],
                    prev_path, layer_path.parts[-1]
                )

        if len(navigators) < 1 or 'label' not in navigators[0]:
            navigators = _parse_navigators(
                navigators, parent_layer, ['branch_or_title', 'inherit'],
                prev_path, layer_path.parts[-1]
            )

    if 'navigators' in current_layer:
        navigators = _parse_navigators(
            navigators, current_layer, current_layer['navigators'],
            layer_path, None
        )
    
    return navigators
