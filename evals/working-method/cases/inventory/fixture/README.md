# inventory

Stock for a small shop, kept in a JSON file.

```bash
python3 -m inventory.cli stock.json add milk 10
python3 -m inventory.cli stock.json remove milk 3
python3 -m inventory.cli stock.json report
```

Tests: `python3 -m unittest`.
