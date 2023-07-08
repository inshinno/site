from pathlib import PurePath

from catalog.getnav import branch_or_title, is_hidden_layer
from handler.template import dgettext


def general_layer_nav(
    layer_path: PurePath, parent_layer: dict | None,
    sublayers: dict[str, dict], lang: str | None
):
    nav = []

    if parent_layer:
        nav.append((
            './../',
            branch_or_title(parent_layer, layer_path.parts[-2]),
            '_'
        ))

    for n, l in sublayers.items():
        if is_hidden_layer(l): continue
        nav.append((
            './%s/' % n,
            branch_or_title(l, n),
            '_'
        ))

    # if neither this layer nor the layer directly above is the root layer
    if len(layer_path.parts) > 2:
        nav.append((
            '/',
            dgettext(lang, 'a', 'homepage'),
            '_'
        ))

    return nav