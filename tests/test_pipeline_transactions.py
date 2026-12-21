"""Regression tests for connection and transaction ownership in the runner."""
import os
import unittest
from unittest.mock import patch

import run_store_pipeline


class TransactionConnection:
    def __init__(self):
        self.active = False
        self.closed = False
        self.commits = 0
        self.rollbacks = 0

    def __enter__(self):
        if self.active:
            raise RuntimeError("connection cannot be re-entered recursively")
        self.active = True
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.active = False
        if exc_type:
            self.rollbacks += 1
        else:
            self.commits += 1

    def close(self):
        self.closed = True


class PipelineTransactionsTest(unittest.TestCase):
    def test_runner_leaves_transaction_scopes_to_uploader(self):
        connection = TransactionConnection()

        def initialize(conn, simulator, start):
            with conn:
                pass
            with conn:
                pass

        def ingest(conn, simulator, cutoff):
            with conn:
                return False

        with patch.dict(os.environ, {"SUPABASE_DB_URL": "test-connection"}), \
             patch("sys.argv", ["run_store_pipeline.py"]), \
             patch("psycopg2.connect", return_value=connection), \
             patch("database.store_uploader.initialize", side_effect=initialize), \
             patch("database.store_uploader.ingest_next_hour", side_effect=ingest):
            self.assertEqual(run_store_pipeline.main(), 0)
        self.assertEqual(connection.commits, 3)
        self.assertTrue(connection.closed)


if __name__ == "__main__":
    unittest.main()
