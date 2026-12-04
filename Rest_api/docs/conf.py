import sys
import os


sys.path.append(os.path.abspath('..'))
project = 'PhotoShare'
copyright = '2026, Tabyreto4ka'
author = 'Tabyreto4ka'


extensions = [
    'sphinx.ext.autodoc',
]
templates_path = ['_templates']
exclude_patterns = []



html_theme = 'alabaster'
html_static_path = ['_static']
