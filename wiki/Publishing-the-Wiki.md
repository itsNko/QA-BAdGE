# Publishing this Wiki to GitHub

GitHub Wikis have a separate Git repository. Committing `wiki/` to the main repository preserves documentation source but does not publish Wiki pages. Create an initial page in the GitHub Wiki if it has not been initialized, then clone its repository. GitHub documents this workflow in [Adding or editing wiki pages](https://docs.github.com/en/communities/documenting-your-project-with-wikis/adding-or-editing-wiki-pages).

## Prepare the upload

From the QA-BAdGE repository root, clone the Wiki into a separate sibling directory:

```sh
git clone https://github.com/itsNko/QA-BAdGE.wiki.git ../QA-BAdGE.wiki
```

Keep local source links working as `.md` files. The following copies all Wiki Markdown pages to the clone and converts internal `.md` links to GitHub Wiki page URLs. It also includes `_Sidebar.md`. It replaces same-named pages in the clone; inspect changes before publishing.

```sh
python3 - <<'PY'
from pathlib import Path
import re

source = Path('wiki')
target = Path('../QA-BAdGE.wiki')
if not (target / '.git').exists():
    raise SystemExit('Clone the Wiki repository into ../QA-BAdGE.wiki first.')
names = {p.name for p in source.glob('*.md')}
base = 'https://github.com/itsNko/QA-BAdGE/wiki/'
def rewrite(match):
    name, fragment = match.group(1), match.group(2) or ''
    if name not in names:
        raise ValueError('Unknown local Wiki page: ' + name)
    return '](' + base + Path(name).stem + fragment + ')'
for page in source.glob('*.md'):
    content = re.sub(r'\]\(([A-Za-z0-9_-]+\.md)(#[^)]*)?\)', rewrite, page.read_text())
    (target / page.name).write_text(content, encoding='utf-8')
print('Copied', len(names), 'Markdown files to', target)
PY
```

Then review and publish:

```sh
git -C ../QA-BAdGE.wiki diff --check
git -C ../QA-BAdGE.wiki status --short
git -C ../QA-BAdGE.wiki diff
```

`git diff` does not show untracked new pages, so inspect those files as well. Once the pages are reviewed:

```sh
git -C ../QA-BAdGE.wiki add -- '*.md'
git -C ../QA-BAdGE.wiki commit -m "Document QA-BAdGE method and replication package"
git -C ../QA-BAdGE.wiki push
```

Push to the Wiki repository's existing default branch. The main repository and Wiki have independent histories; keep the `wiki/` source and published pages synchronized. Check Home, sidebar links, tables and the architecture diagram in the published Wiki.

## Publication templates

Before a research release, replace the clearly marked citation and license templates in the repository README and [References](References.md), and add the chosen license file. An archived release DOI/version/commit can be added when available. The documentation does not invent paper metadata, licensing permission or an archive identifier.

The checked-in run exports, source snapshots and analysis manifests provide distinct provenance. Describe the release version explicitly when citing the package; do not imply that the packaged skills and corrected source are identical.
