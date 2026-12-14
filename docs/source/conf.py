from pathlib import Path
import sys

# Sphinx configuration for Chey-CAS-ADS.
project = "Chey-CAS-ADS"
author = "CheyFr"
copyright = "2026, CheyFr"

extensions = [
    "myst_nb",
]

# Notebook files are rendered from their saved outputs.
# They are NOT executed during the documentation build.
nb_execution_mode = "off"

root_doc = "index"
templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "**/.ipynb_checkpoints/**"]

html_theme = "furo"
html_title = "Chey-CAS-ADS Documentation"
html_static_path = ["_static"]

# Useful Markdown features for the hand-written documentation pages.
myst_enable_extensions = [
    "colon_fence",
    "deflist",
]
