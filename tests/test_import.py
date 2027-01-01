import json

from tests.support import ShelfTestCase


class ImportCommandTest(ShelfTestCase):
    def test_import_reads_header_and_quoted_fields_using_existing_ids(self):
        self.shelf("add", "Dune", "Frank Herbert")
        source = self.home / "books.csv"
        source.write_text(
            'title,author\n"I, Robot",Isaac Asimov\nPiranesi,Susanna Clarke\n',
            encoding="utf-8",
        )

        result = self.shelf("import", str(source))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #2 [to-read] I, Robot by Isaac Asimov",
            "Added #3 [to-read] Piranesi by Susanna Clarke",
            "Imported 2, skipped 0.",
        ])
        books = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual([book["id"] for book in books], [1, 2, 3])
        self.assertEqual(books[1]["title"], "I, Robot")
        self.assertEqual(books[2]["author"], "Susanna Clarke")
        self.assertTrue(all(book["status"] == "to-read" for book in books))

    def test_duplicates_preserve_existing_progress_and_choose_lowest_id(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        self.shelf("add", "Dune", "Frank Herbert", "--status", "reading")
        records = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.shelf_path.write_text(json.dumps(list(reversed(records))), encoding="utf-8")
        before = self.shelf_path.read_bytes()
        source = self.home / "books.csv"
        source.write_text("title,author\nDune,Frank Herbert\n", encoding="utf-8")

        result = self.shelf("import", str(source))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Skipped #1 Dune by Frank Herbert",
            "Imported 0, skipped 1.",
        ])
        self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_repeated_rows_and_imports_skip_duplicates(self):
        source = self.home / "books.csv"
        source.write_text("title,author\nDune,Frank Herbert\nDune,Frank Herbert\n", encoding="utf-8")

        first = self.shelf("import", str(source))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout.splitlines(), [
            "Added #1 [to-read] Dune by Frank Herbert",
            "Skipped #1 Dune by Frank Herbert",
            "Imported 1, skipped 1.",
        ])
        before = self.shelf_path.read_bytes()
        second = self.shelf("import", str(source))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stdout.splitlines(), [
            "Skipped #1 Dune by Frank Herbert",
            "Skipped #1 Dune by Frank Herbert",
            "Imported 0, skipped 2.",
        ])
        self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_matching_requires_exact_title_and_author(self):
        source = self.home / "books.csv"
        source.write_text(
            "title,author\nDune,Frank Herbert\ndune,Frank Herbert\n"
            "Dune,frank herbert\nDune,Other Author\nOther Book,Frank Herbert\n",
            encoding="utf-8",
        )

        result = self.shelf("import", str(source))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Imported 5, skipped 0.", result.stdout)
        self.assertEqual(len(json.loads(self.shelf_path.read_text(encoding="utf-8"))), 5)

    def test_empty_csv_reports_zero_totals(self):
        source = self.home / "books.csv"
        source.write_text("title,author\n", encoding="utf-8")
        result = self.shelf("import", str(source))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 0, skipped 0.\n")
        self.assertFalse(self.shelf_path.exists())

    def test_invalid_csv_does_not_import_books(self):
        source = self.home / "books.csv"
        for contents in (
            "author,title\nAuthor,Book\n",
            "title,author\nBook,Author\nMissing author\n",
        ):
            with self.subTest(contents=contents):
                source.write_text(contents, encoding="utf-8")
                result = self.shelf("import", str(source))

                self.assertEqual(result.returncode, 1)
                self.assertIn("shelf: error:", result.stderr)
                self.assertFalse(self.shelf_path.exists())

    def test_missing_file_reports_an_error(self):
        result = self.shelf("import", str(self.home / "missing.csv"))

        self.assertEqual(result.returncode, 1)
        self.assertIn("shelf: error: cannot read CSV:", result.stderr)
