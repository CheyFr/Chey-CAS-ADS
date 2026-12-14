
"""Copy valid Jupyter notebooks into the Sphinx documentation tree."""

from pathlib import Path
import shutil
import json

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "docs" / "source"
NOTEBOOK_ROOT = SOURCE_ROOT / "notebooks"

IGNORED_DIRS = {
    ".git", ".venv", "venv", "env", "__pycache__",
    ".ipynb_checkpoints", "node_modules", "site-packages",
}


def is_candidate_folder(path: Path) -> bool:
    name = path.name.lower()
    return name.startswith("module-") or name == "final project"


def is_valid_notebook(path: Path) -> bool:
    """Check whether a file contains valid notebook JSON."""
    try:
        with path.open("r", encoding="utf-8") as f:
            notebook = json.load(f)

        return (
            isinstance(notebook, dict)
            and isinstance(notebook.get("cells"), list)
            and notebook.get("nbformat") == 4
        )

    except (json.JSONDecodeError, UnicodeDecodeError):
        print(f"Skipping invalid notebook: {path.relative_to(ROOT)}")
        return False


def main() -> None:
    if NOTEBOOK_ROOT.exists():
        shutil.rmtree(NOTEBOOK_ROOT)

    NOTEBOOK_ROOT.mkdir(parents=True, exist_ok=True)

    folders = sorted(
        [
            p for p in ROOT.iterdir()
            if p.is_dir() and is_candidate_folder(p)
        ],
        key=lambda p: p.name.lower(),
    )

    groups = []

    root_notebooks = [
        p for p in ROOT.glob("*.ipynb")
        if p.is_file() and is_valid_notebook(p)
    ]

    if root_notebooks:
        groups.append((None, sorted(root_notebooks)))

    for folder in folders:
        notebooks = sorted(
            p for p in folder.rglob("*.ipynb")
            if not any(part in IGNORED_DIRS for part in p.parts)
            and is_valid_notebook(p)
        )

        if notebooks:
            groups.append((folder, notebooks))

    all_pages = []
    total_notebooks = 0

    for folder, notebooks in groups:
        group_name = "Repository root" if folder is None else folder.name
        group_slug = "_root" if folder is None else folder.name

        destination_group = NOTEBOOK_ROOT / group_slug
        destination_group.mkdir(parents=True, exist_ok=True)

        page_entries = []

        for notebook in notebooks:
            relative = (
                Path(notebook.name)
                if folder is None
                else notebook.relative_to(folder)
            )

            destination = destination_group / relative
            destination.parent.mkdir(parents=True, exist_ok=True)

            shutil.copy2(notebook, destination)

            page_path = destination.relative_to(
                NOTEBOOK_ROOT
            ).with_suffix("")

            page_entries.append(f"   {page_path.as_posix()}")
            total_notebooks += 1

        group_index = destination_group / "index.md"

        group_index.write_text(
            f"# {group_name}\n\n"
            "The following notebooks are included in this section.\n\n"
            "```{toctree}\n:maxdepth: 2\n\n"
            + "\n".join(page_entries)
            + "\n```\n",
            encoding="utf-8",
        )

        all_pages.append((group_name, group_slug))

    lines = [
        "# Jupyter Notebooks",
        "",
        "Browse the notebooks by module. All notebook outputs are taken "
        "from the saved `.ipynb` files; notebooks are not executed "
        "during the build.",
        "",
        "```{toctree}",
        ":maxdepth: 2",
        "",
    ]

    lines.extend(
        f"   {slug}/index"
        for _, slug in all_pages
    )

    lines.extend(["```", ""])

    if not all_pages:
        lines = [
            "# Jupyter Notebooks",
            "",
            "No valid notebooks were found.",
            "",
        ]

    (NOTEBOOK_ROOT / "index.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(f"Prepared documentation for {total_notebooks} notebook(s).")


if __name__ == "__main__":
    main()
