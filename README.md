one line

## csv2json

Converts a CSV file to a JSON array with one object per row. The first CSV row
gives the keys. Needs Python 3.9+ and nothing outside the standard library.

```sh
python3 csv2json.py data.csv                      # JSON to stdout
python3 csv2json.py data.csv --indent 2           # pretty-printed
python3 csv2json.py data.csv --output data.json   # write to a file
```

`pip install .` also installs it as a `csv2json` command.

- Input is read as UTF-8, and all values stay strings.
- An empty file gives `[]`; fields missing from a short row become `null`.
- A missing file, malformed quoting (such as an unclosed quote), or a row with
  more fields than the header prints an error to stderr and exits with status 1.
- `--output` overwrites an existing file, but refuses to overwrite the input.

Run the tests with `pip install pytest` and then `python3 -m pytest`.
