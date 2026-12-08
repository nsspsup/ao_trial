"""Convert a CSV file to a JSON array of objects."""

import argparse
import csv
import json
import os
import sys


def read_csv(path):
    """Return the rows of the CSV file at path as a list of dicts.

    The first row is the header. Values stay strings; fields missing from a
    short row become None. Raises ValueError if a row is longer than the header.
    """
    # utf-8-sig also accepts plain UTF-8, and drops the BOM Excel adds.
    with open(path, newline="", encoding="utf-8-sig") as f:
        # strict: otherwise an unclosed quote silently swallows the next rows.
        reader = csv.DictReader(f, strict=True)
        rows = []
        for row in reader:
            if None in row:
                raise ValueError(
                    f"line {reader.line_num}: more fields than the header"
                )
            rows.append(row)
        return rows


def non_negative_int(value):
    number = int(value)
    if number < 0:
        raise ValueError(value)
    return number


def build_parser():
    parser = argparse.ArgumentParser(prog="csv2json", description=__doc__)
    parser.add_argument("input", help="path of the CSV file to read")
    parser.add_argument(
        "-o", "--output", metavar="FILE", help="write to FILE instead of stdout"
    )
    parser.add_argument(
        "--indent",
        type=non_negative_int,
        metavar="N",
        help="indent the JSON by N spaces (default: single line)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        rows = read_csv(args.input)
        text = json.dumps(rows, indent=args.indent, ensure_ascii=False) + "\n"
        if args.output:
            # samefile also catches symlinks and hard links to the input.
            if os.path.exists(args.output) and os.path.samefile(
                args.input, args.output
            ):
                raise ValueError("output is the same file as the input")
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(text)
        else:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stdout.write(text)
    except OSError as exc:
        print(f"csv2json: error: {exc.filename}: {exc.strerror}", file=sys.stderr)
        return 1
    except (ValueError, csv.Error) as exc:
        print(f"csv2json: error: {args.input}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
