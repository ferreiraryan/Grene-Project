import os

from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def inline_svg(path):
    """
    Injeta o conteúdo SVG diretamente no HTML.
    Exemplo de uso no template:
    {% inline_svg 'img/plants/herb_detailed.svg' %}
    """
    # Caminho absoluto até o arquivo dentro da pasta static/
    svg_path = os.path.join(settings.BASE_DIR, "theme", "static", path)

    if not os.path.exists(svg_path):
        return mark_safe(f"<!-- ⚠️ SVG não encontrado: {path} -->")

    with open(svg_path, encoding="utf-8") as svg_file:
        svg_content = svg_file.read()
        return mark_safe(svg_content)
