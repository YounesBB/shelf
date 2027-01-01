# Import books from CSV

## Task 1: Read the CSV header and import new books — complete

- [x] Create the `feat/import-csv` branch.
- [x] Add `python3 -m shelf import FILE`.
- [x] Read the `title,author` CSV header using Python's standard `csv` module, including quoted fields such as `"I, Robot"`.
- [x] Import rows using Shelf's existing book creation behavior, ID allocation, and default `to-read` status.
- [x] Test importing new books, quoted fields, and invalid input.
- [x] Run `python -m unittest`: all 20 tests passed.

Task 1 assumes the input contains new books. Duplicate detection, skipping, and reporting are deferred to task 2.

## Task 2: Skip duplicates and report their existing IDs — complete

- [x] Detect exact, case-sensitive matches of both title and author against existing books and books added earlier in the same import.
- [x] Skip matching rows without changing existing books or their reading progress.
- [x] Report each skipped row's title, author, and existing Shelf ID.
- [x] If multiple existing books match, report the lowest matching ID.
- [x] Report imported and skipped totals.
- [x] Test existing-shelf duplicates, repeated CSV rows, repeated imports, and multiple existing matches; run `python -m unittest`.

Duplicate policy: skip and report the existing ID. Task 2 is implemented; all 24 tests pass with `python -m unittest`.
