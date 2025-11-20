# Export Instructions

This project is ready for export. To create an exportable archive and preserve virtual environment exclusion, do the following from the workspace root:

```bash
# from /workspaces/BlackNode
# create a git archive (recommended) or a tarball excluding .venv
git archive --format=tar --output=../BlackNode.tar main
# or create a tar.gz excluding virtualenvs
tar --exclude='./backend/.venv' --exclude='./backend/venv' -czf BlackNode-export.tar.gz .
```

If you want to include a Postman collection, it's available at `postman/BlackNode.postman_collection.json`.

When sharing the repository, include:
- `BlackNode_Project_Plan.md`
- `backend/` (source) — exclude `.venv` or `venv`
- `postman/BlackNode.postman_collection.json`
- `blacknode-helper/` (the extension under `backend/blacknode-helper`)

