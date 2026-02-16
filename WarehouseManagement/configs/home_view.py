import os
import markdown

from django.conf import settings
from django.http import HttpResponseNotFound
from django.shortcuts import render


def home_view(request):
    """
    View to render the project's README.md file as HTML on the root URL.
    Uses the 'markdown' library to convert Markdown to HTML.
    Falls back to a friendly message if README.md is not found.
    """
    readme_path = os.path.join(settings.BASE_DIR, 'README.md')

    if not os.path.exists(readme_path):
        return HttpResponseNotFound(
            "<h1>README.md not found</h1>"
            "<p>Please add a README.md file to the project root directory.</p>"
        )

    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            markdown_text = f.read()

        # Convert Markdown to HTML with common useful extensions
        html_content = markdown.markdown(
            markdown_text,
            extensions=[
                'fenced_code',
                'tables',
                'toc',
                'nl2br',
                'codehilite',
                'sane_lists',
            ]
        )

        # Correct template name: just the logical path inside 'templates/'
        return render(request, 'home/index.html', {'content': html_content})

    except Exception as e:
        return HttpResponseNotFound(
            f"<h1>Error loading README</h1><p>{str(e)}</p>"
        )