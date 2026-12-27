# Offline catalog previews

Run with Python 3.9+ from this directory. Keep the English output in the authorized preview workspace. Use a separate output path.

```sh
python3 preview.py layout /path/to/README.md > README.preview.md
python3 preview.py search /path/to/parity-classification-63-and-53.json /path/to/index.json > preview.tsv
python3 preview.py search /path/to/parity-classification-63-and-53.json /path/to/index.json --parity C
```

The layout command accepts the reviewed English README at 0d3ccb8b and moves only the Local checks heading. Apply after generation.

Use docs/parity-implementation-v1/parity-classification-63-and-53.json from staging #678 at 2ed9ac7e and the public pgextwin/catalog index at 69cebbe3. The TSV keeps every central name, including 11 absent from the index. The in_index column measures exact name membership only. Classes come from the supplied draft map. No package records, signed feed, CLI behavior or inclusion decisions change.
