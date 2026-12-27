import re
from django import template
from django.utils.html import format_html, format_html_join
from django.template.defaultfilters import linebreaks_filter as linebreaks

register = template.Library()
pictures = re.compile(r'!\[([^\]\n]*)\]\((/media/inline/[a-f0-9]{32}\.webp)\)')

@register.filter
def excerpt(text):
    return pictures.sub(' ', text)

@register.filter
def illustrated(text):
    blocks = []
    start = 0
    for match in pictures.finditer(text):
        blocks.append(linebreaks(text[start:match.start()].strip(), autoescape=True))
        caption, url = match.groups()
        blocks.append(format_html(
            '<figure><img src="{}" alt="{}" loading="lazy"><figcaption>{}</figcaption></figure>',
            url, caption, caption))
        start = match.end()
    blocks.append(linebreaks(text[start:].strip(), autoescape=True))
    return format_html_join('', '{}', ((block,) for block in blocks))

