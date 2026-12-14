"""Опис таблиць. Назви беруться лише звідси, а не з введення користувача."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Column:
    name: str
    kind: str              # uuid | text | interval | rating
    max_length: int = 0
    required: bool = True
    references: str = ""   # назва батьківської таблиці для зовнішнього ключа


@dataclass(frozen=True)
class Table:
    name: str
    columns: tuple
    primary_key: tuple

    @property
    def is_link(self) -> bool:
        return any(c.references for c in self.columns)


ARTIST = Table("Виконавець", (
    Column("ID виконавця", "uuid"),
    Column("Назва", "text", 32),
    Column("Країна", "text", 56),
), ("ID виконавця",))

TRACK = Table("Трек", (
    Column("ID трека", "uuid"),
    Column("Назва", "text", 64),
    Column("Тривалість", "interval"),
), ("ID трека",))

LISTENER = Table("Слухач", (
    Column("ID користувача", "uuid"),
    Column("Нікнейм", "text", 64),
    Column("Пошта", "text", 64),
), ("ID користувача",))

ARTIST_TRACK = Table("Виконавець_Трек", (
    Column("Виконавець_ID виконавця", "uuid", references="Виконавець"),
    Column("Трек_ID трека", "uuid", references="Трек"),
), ("Виконавець_ID виконавця", "Трек_ID трека"))

LISTENER_TRACK = Table("Слухач_Трек", (
    Column("Слухач_ID користувача", "uuid", references="Слухач"),
    Column("Трек_ID трека", "uuid", references="Трек"),
    Column("Оцінка", "rating", required=False),
), ("Слухач_ID користувача", "Трек_ID трека"))

TABLES = (ARTIST, TRACK, LISTENER, ARTIST_TRACK, LISTENER_TRACK)
BY_NAME = {t.name: t for t in TABLES}
