"""Керування сценаріями: зв'язує View та Model."""
from controller.validators import parse_bool, parse_int, parse_uuid, parse_value
from model.crud import CrudModel
from model.errors import ModelError
from model.generator import GeneratorModel
from model.search import SearchModel
from model.tables import BY_NAME, TABLES

PAGE_SIZE = 10


class Cancelled(Exception):
    pass


class Controller:
    def __init__(self, db, view):
        self.view = view
        self.crud = CrudModel(db)
        self.generator = GeneratorModel(db)
        self.search = SearchModel(db)

    def run(self):
        actions = [self.show, self.add, self.edit, self.remove, self.generate, self.find]
        items = ["Переглянути дані", "Додати запис", "Редагувати запис", "Видалити запис",
                 "Згенерувати дані", "Пошук"]
        while True:
            choice = self.view.menu("Музичний каталог", items)
            if choice == "0":
                return
            try:
                actions[self._index(choice, len(actions))]()
            except Cancelled:
                self.view.message("Дію скасовано.")
            except ModelError as exc:
                self.view.error(str(exc))

    # --- допоміжні методи ---

    def _ask(self, prompt, parser):
        """Запитує, доки значення не стане коректним; «q» скасовує дію."""
        while True:
            text = self.view.ask(prompt)
            if text.lower() == "q":
                raise Cancelled
            try:
                return parser(text)
            except ValueError as exc:
                self.view.error(str(exc))

    def _index(self, text, count):
        if not text.isdigit() or not 1 <= int(text) <= count:
            raise Cancelled
        return int(text) - 1

    def _choose_table(self):
        choice = self.view.menu("Таблиці", [t.name for t in TABLES])
        return TABLES[self._index(choice, len(TABLES))]

    def _pick_entity(self, table):
        """Повертає ключ запису основної таблиці: за частиною назви або UUID."""
        label = table.columns[1].name
        text = self.view.ask(f"{table.name}: частина поля «{label}» або UUID (q — скасувати)")
        if text.lower() == "q":
            raise Cancelled
        try:
            return parse_uuid(text)
        except ValueError:
            pass
        names, rows = self.crud.find(table, f"%{text}%")
        self.view.table(names, rows, numbered=True)
        if not rows:
            raise Cancelled
        return rows[self._index(self.view.ask("Номер запису"), len(rows))][0]

    def _pick_key(self, table):
        """Вибір наявного запису будь-якої таблиці; повертає {стовпець: значення}."""
        if not table.is_link:
            return {table.primary_key[0]: self._pick_entity(table)}
        parent = self.crud.parents(table)[0]
        names, rows = self.crud.select(table, {table.primary_key[0]: self._pick_entity(parent)})
        self.view.table(names, rows, numbered=True)
        if not rows:
            raise Cancelled
        row = rows[self._index(self.view.ask("Номер запису"), len(rows))]
        return {name: row[names.index(name)] for name in table.primary_key}

    def _input_column(self, column):
        if column.references:
            return self._pick_entity(BY_NAME[column.references])
        hint = {"interval": " (хв:сс)", "rating": " (1–10, порожньо — без оцінки)"}.get(column.kind, "")
        return self._ask(column.name + hint, lambda text: parse_value(column, text))

    # --- пункти меню ---

    def show(self):
        table = self._choose_table()
        total, offset = self.crud.count(table), 0
        while True:
            names, rows = self.crud.page(table, PAGE_SIZE, offset)
            self.view.message(f"\nТаблиця «{table.name}», усього рядків: {total}")
            self.view.table(names, rows)
            command = self.view.ask("n — далі, p — назад, Enter — вихід").lower()
            if command == "n" and offset + PAGE_SIZE < total:
                offset += PAGE_SIZE
            elif command == "p":
                offset = max(0, offset - PAGE_SIZE)
            elif command != "n":
                return

    def add(self):
        table = self._choose_table()
        values = {}
        for column in table.columns:
            if column.name in table.primary_key and not table.is_link:
                values[column.name] = None   # UUID створить PostgreSQL
            else:
                values[column.name] = self._input_column(column)
        count, _ = self.crud.insert(table, values)
        self.view.message(f"Додано записів: {count}")

    def edit(self):
        table = self._choose_table()
        key = self._pick_key(table)
        names, rows = self.crud.select(table, key)
        if not rows:
            self.view.error("Такого запису немає.")
            return
        self.view.table(names, rows)
        changes = {}
        for column in table.columns:
            if column.name in table.primary_key and not table.is_link:
                continue
            if self.view.ask(f"Змінити «{column.name}»? (y/Enter)").lower() == "y":
                changes[column.name] = self._input_column(column)
        if not changes:
            self.view.message("Нічого не змінено.")
            return
        count, _ = self.crud.update(table, key, changes)
        self.view.message(f"Оновлено записів: {count}")

    def remove(self):
        table = self._choose_table()
        key = self._pick_key(table)
        if self.view.ask("Видалити запис? (y/n)").lower() != "y":
            raise Cancelled
        count, _ = self.crud.delete(table, key)
        self.view.message(f"Видалено записів: {count}" if count else "Такого запису немає.")

    def generate(self):
        table = self._choose_table()
        amount = self._ask("Кількість записів", lambda t: parse_int(t, 1, 1_000_000))
        count, elapsed = self.generator.generate(table, amount)
        self.view.message(f"Додано записів: {count} за {elapsed:.1f} мс")
        if count < amount:
            self.view.message("Додано менше, ніж замовлено: бракує вільних пар або були повтори.")

    def find(self):
        choice = self.view.menu("Пошук", [
            "Треки виконавця (назва, країна, тривалість)",
            "Рейтинг треків (назва, оцінка, кількість оцінок)",
            "Історія слухача (нікнейм, чи є оцінка, тривалість)"])
        searches = [self._tracks_by_artist, self._track_ratings, self._listener_history]
        names, rows, elapsed = searches[self._index(choice, len(searches))]()
        self.view.table(names, rows[:20])
        self.view.message(f"Знайдено рядків: {len(rows)} (показано до 20). "
                          f"Час виконання: {elapsed:.2f} мс")

    def _pattern(self, prompt):
        return self.view.ask(f"{prompt} (шаблон LIKE, Enter — будь-яке)") or "%"

    def _range(self, label, low, high):
        first = self._ask(f"{label}: від", lambda t: parse_int(t, low, high))
        second = self._ask(f"{label}: до", lambda t: parse_int(t, first, high))
        return first, second

    def _tracks_by_artist(self):
        artist, country = self._pattern("Виконавець"), self._pattern("Країна")
        low, high = self._range("Тривалість, с", 0, 32000)
        return self.search.tracks_by_artist(
            {"artist": artist, "country": country, "min_sec": low, "max_sec": high})

    def _track_ratings(self):
        title = self._pattern("Назва треку")
        low, high = self._range("Оцінка", 1, 10)
        minimum = self._ask("Мінімальна кількість оцінок", lambda t: parse_int(t, 1, 32000))
        return self.search.track_ratings(
            {"title": title, "min_rating": low, "max_rating": high, "min_count": minimum})

    def _listener_history(self):
        nickname = self._pattern("Нікнейм")
        rated = self._ask("Лише з оцінкою? (True/False)", parse_bool)
        low, high = self._range("Тривалість, с", 0, 32000)
        return self.search.listener_history(
            {"nickname": nickname, "rated": rated, "min_sec": low, "max_sec": high})
