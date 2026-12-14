"""Перегляд, внесення, редагування та вилучення."""
from psycopg import sql

from model.tables import BY_NAME, Table


def _table(table: Table):
    return sql.Identifier("public", table.name)


def _columns(table: Table):
    return sql.SQL(", ").join(sql.Identifier(c.name) for c in table.columns)


def _where(columns):
    return sql.SQL(" AND ").join(
        sql.SQL("{} = %s").format(sql.Identifier(c)) for c in columns)


class CrudModel:
    def __init__(self, db):
        self.db = db

    def count(self, table: Table) -> int:
        query = sql.SQL("SELECT count(*) FROM {}").format(_table(table))
        return self.db.fetch(query)[1][0][0]

    def page(self, table: Table, limit: int, offset: int):
        query = sql.SQL("SELECT {} FROM {} ORDER BY {} LIMIT %s OFFSET %s").format(
            _columns(table), _table(table),
            sql.SQL(", ").join(map(sql.Identifier, table.primary_key)))
        names, rows, _ = self.db.fetch(query, (limit, offset))
        return names, rows

    def find(self, table: Table, pattern: str, limit: int = 15):
        """Пошук записів основної таблиці за першим текстовим полем (для вибору)."""
        label = sql.Identifier(table.columns[1].name)
        query = sql.SQL("SELECT {} FROM {} WHERE {} ILIKE %s ORDER BY {} LIMIT %s").format(
            _columns(table), _table(table), label, label)
        names, rows, _ = self.db.fetch(query, (pattern, limit))
        return names, rows

    def select(self, table: Table, key: dict, limit: int = 15):
        """Рядки за значеннями ключових стовпців."""
        query = sql.SQL("SELECT {} FROM {} WHERE {} LIMIT %s").format(
            _columns(table), _table(table), _where(key))
        names, rows, _ = self.db.fetch(query, (*key.values(), limit))
        return names, rows

    def insert(self, table: Table, values: dict):
        columns, placeholders, params = [], [], []
        for name, value in values.items():
            columns.append(sql.Identifier(name))
            if value is None and name in table.primary_key:
                placeholders.append(sql.SQL("gen_random_uuid()"))
            else:
                placeholders.append(sql.Placeholder())
                params.append(value)
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            _table(table), sql.SQL(", ").join(columns), sql.SQL(", ").join(placeholders))
        return self.db.execute(query, params, "insert")

    def update(self, table: Table, key: dict, changes: dict):
        assignments = sql.SQL(", ").join(
            sql.SQL("{} = %s").format(sql.Identifier(c)) for c in changes)
        query = sql.SQL("UPDATE {} SET {} WHERE {}").format(
            _table(table), assignments, _where(key))
        return self.db.execute(query, (*changes.values(), *key.values()), "update")

    def delete(self, table: Table, key: dict):
        query = sql.SQL("DELETE FROM {} WHERE {}").format(_table(table), _where(key))
        return self.db.execute(query, tuple(key.values()), "delete")

    def parents(self, table: Table):
        return [BY_NAME[c.references] for c in table.columns if c.references]
