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
        ])
        books = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual([book["id"] for book in books], [1, 2, 3])
        self.assertEqual(books[1]["title"], "I, Robot")
        self.assertEqual(books[2]["author"], "Susanna Clarke")
        self.assertTrue(all(book["status"] == "to-read" for book in books))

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
