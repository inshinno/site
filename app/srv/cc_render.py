from jinja2 import Environment, FileSystemLoader
import minify_html

# won't update once loaded until restart
loader_cache = {}
template_cache = {}


def cc_render(template_path: str, template_name: str, **kwargs) -> str:
    if template_path not in loader_cache:
        loader_cache[template_path] = Environment(
            loader=FileSystemLoader(['template', 'template/' + template_path])
        )
    
    if template_path not in template_cache:
        template_cache[template_path] = {}

    if template_name not in template_cache[template_path]:
        template_cache[template_path][template_name] = (
            loader_cache[template_path].get_template(template_name)
        )

    return minify_html.minify(
        template_cache[template_path][template_name].render(**kwargs),
        minify_js=True, minify_css=True, keep_comments=True
    )
