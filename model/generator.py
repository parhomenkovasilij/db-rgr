"""Пакетна генерація даних виключно засобами SQL."""
from psycopg import sql

from model.tables import ARTIST, ARTIST_TRACK, LISTENER, LISTENER_TRACK, TRACK

# Якщо можливих пар не більше за це число, вибірка робиться з усіх вільних пар.
SMALL_PAIR_SPACE = 2_000_000

ARTISTS = """
INSERT INTO public."Виконавець" ("ID виконавця", "Назва", "Країна")
SELECT gen_random_uuid(),
       (ARRAY['Нічний','Срібний','Тихий','Дикий','Сонячний','Північний'])[1 + floor(random()*6)::int]
       || ' ' || (ARRAY['Гурт','Вітер','Океан','Квартет','Промінь','Ліс'])[1 + floor(random()*6)::int]
       || ' ' || g,
       (ARRAY['Україна','Польща','США','Велика Британія','Франція','Японія'])[1 + floor(random()*6)::int]
FROM generate_series(1, %(n)s) AS g
"""

TRACKS = """
INSERT INTO public."Трек" ("ID трека", "Назва", "Тривалість")
SELECT gen_random_uuid(),
       (ARRAY['Ранок','Дорога','Місто','Мрія','Зорі','Дощ','Весна','Тиша'])[1 + floor(random()*8)::int]
       || ' ' || (ARRAY['над рікою','без меж','у горах','додому','назавжди'])[1 + floor(random()*5)::int]
       || ' ' || g,
       make_interval(secs => 90 + floor(random()*300)::int)
FROM generate_series(1, %(n)s) AS g
"""

LISTENERS = """
INSERT INTO public."Слухач" ("ID користувача", "Нікнейм", "Пошта")
SELECT gen_random_uuid(), nick, nick || '@example.com'
FROM (
    SELECT (ARRAY['cat','fox','owl','wolf','bear','hawk'])[1 + floor(random()*6)::int]
           || '_' || substr(md5(gen_random_uuid()::text), 1, 12) AS nick
    FROM generate_series(1, %(n)s)
) AS s
ON CONFLICT DO NOTHING
"""

# Усі вільні пари у випадковому порядку (для невеликих таблиць).
PAIRS_SMALL = """
INSERT INTO {link} ({left_fk}, {right_fk}{extra_col})
SELECT l.{left_pk}, r.{right_pk}{extra_val}
FROM {left} AS l CROSS JOIN {right} AS r
WHERE NOT EXISTS (SELECT 1 FROM {link} AS x
                  WHERE x.{left_fk} = l.{left_pk} AND x.{right_fk} = r.{right_pk})
ORDER BY random()
LIMIT %(n)s
"""

# Випадкові номери рядків батьківських таблиць (для великих таблиць).
PAIRS_LARGE = """
WITH l AS (SELECT {left_pk} AS id, row_number() OVER () AS rn FROM {left}),
     r AS (SELECT {right_pk} AS id, row_number() OVER () AS rn FROM {right}),
     picks AS (
         SELECT DISTINCT 1 + floor(random() * (SELECT count(*) FROM l))::bigint AS ln,
                         1 + floor(random() * (SELECT count(*) FROM r))::bigint AS rn
         FROM generate_series(1, (%(n)s * 1.2)::int)
     )
INSERT INTO {link} ({left_fk}, {right_fk}{extra_col})
SELECT l.id, r.id{extra_val}
FROM picks JOIN l ON l.rn = picks.ln JOIN r ON r.rn = picks.rn
LIMIT %(n)s
ON CONFLICT DO NOTHING
"""


class GeneratorModel:
    def __init__(self, db):
        self.db = db

    def generate(self, table, n: int):
        """Повертає (кількість доданих рядків, час у мс)."""
        simple = {ARTIST.name: ARTISTS, TRACK.name: TRACKS, LISTENER.name: LISTENERS}
        if table.name in simple:
            return self.db.execute(simple[table.name], {"n": n}, "insert")
        left, right = (ARTIST, TRACK) if table == ARTIST_TRACK else (LISTENER, TRACK)
        rated = table == LISTENER_TRACK
        count_pairs = sql.SQL("SELECT (SELECT count(*) FROM {}) * (SELECT count(*) FROM {})").format(
            sql.Identifier("public", left.name), sql.Identifier("public", right.name))
        total = self.db.fetch(count_pairs)[1][0][0]
        template = PAIRS_SMALL if total <= SMALL_PAIR_SPACE else PAIRS_LARGE
        query = sql.SQL(template).format(
            link=sql.Identifier("public", table.name),
            left=sql.Identifier("public", left.name),
            right=sql.Identifier("public", right.name),
            left_pk=sql.Identifier(left.primary_key[0]),
            right_pk=sql.Identifier(right.primary_key[0]),
            left_fk=sql.Identifier(table.primary_key[0]),
            right_fk=sql.Identifier(table.primary_key[1]),
            extra_col=sql.SQL(', "Оцінка"' if rated else ""),
            extra_val=sql.SQL(
                ", CASE WHEN random() < 0.8 THEN 1 + floor(random()*10)::int END" if rated else ""))
        return self.db.execute(query, {"n": n}, "insert")
