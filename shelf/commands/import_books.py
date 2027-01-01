"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv

from shelf.store import ShelfError, Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("import", help="import books from a CSV file")
    parser.add_argument("file", metavar="FILE")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    try:
        with open(args.file, encoding="utf-8", newline="") as source:
            reader = csv.reader(source, strict=True)
            if next(reader, None) != ["title", "author"]:
                raise ShelfError("CSV header must be title,author")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as error:
        raise ShelfError(f"cannot read CSV: {error}") from error

    for row_number, row in enumerate(rows, start=2):
        if len(row) != 2 or not all(value.strip() for value in row):
            raise ShelfError(f"CSV row {row_number} must contain a title and author")

    for title, author in rows:
        book = store.add(title, author)
        print(f"Added {book}")
    return 0
