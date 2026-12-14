"""Підключення та виконання запитів."""
import time

import psycopg

from model.errors import translate


class Database:
    def __init__(self, params: dict):
        try:
            self.connection = psycopg.connect(**params, autocommit=True, connect_timeout=5)
        except psycopg.Error as exc:
            raise translate(exc) from None

    def fetch(self, query, params=None):
        """Повертає (назви стовпців, рядки, час виконання в мс)."""
        try:
            with self.connection.cursor() as cursor:
                started = time.perf_counter()
                cursor.execute(query, params)
                rows = cursor.fetchall()
                elapsed = (time.perf_counter() - started) * 1000
                return [c.name for c in cursor.description], rows, elapsed
        except psycopg.Error as exc:
            raise translate(exc) from None

    def execute(self, query, params=None, action=""):
        """Повертає (кількість змінених рядків, час виконання в мс)."""
        try:
            with self.connection.cursor() as cursor:
                started = time.perf_counter()
                cursor.execute(query, params)
                return cursor.rowcount, (time.perf_counter() - started) * 1000
        except psycopg.Error as exc:
            raise translate(exc, action) from None

    def close(self):
        self.connection.close()
