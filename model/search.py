"""Три параметризовані пошукові запити."""

TRACKS_BY_ARTIST = """
SELECT a."Назва" AS "Виконавець", a."Країна", t."Назва" AS "Трек", t."Тривалість"
FROM public."Виконавець" AS a
JOIN public."Виконавець_Трек" AS at ON at."Виконавець_ID виконавця" = a."ID виконавця"
JOIN public."Трек" AS t ON t."ID трека" = at."Трек_ID трека"
WHERE a."Назва" LIKE %(artist)s
  AND a."Країна" LIKE %(country)s
  AND t."Тривалість" BETWEEN make_interval(secs => %(min_sec)s)
                         AND make_interval(secs => %(max_sec)s)
ORDER BY a."Назва", t."Назва"
"""

TRACK_RATINGS = """
SELECT t."Назва" AS "Трек",
       count(*) AS "Оцінок",
       round(avg(lt."Оцінка"), 2) AS "Середня оцінка"
FROM public."Трек" AS t
JOIN public."Слухач_Трек" AS lt ON lt."Трек_ID трека" = t."ID трека"
WHERE t."Назва" LIKE %(title)s
  AND lt."Оцінка" BETWEEN %(min_rating)s AND %(max_rating)s
GROUP BY t."ID трека", t."Назва"
HAVING count(*) >= %(min_count)s
ORDER BY "Середня оцінка" DESC, "Оцінок" DESC
"""

LISTENER_HISTORY = """
SELECT l."Нікнейм", t."Назва" AS "Трек", t."Тривалість", lt."Оцінка"
FROM public."Слухач" AS l
JOIN public."Слухач_Трек" AS lt ON lt."Слухач_ID користувача" = l."ID користувача"
JOIN public."Трек" AS t ON t."ID трека" = lt."Трек_ID трека"
WHERE l."Нікнейм" LIKE %(nickname)s
  AND (lt."Оцінка" IS NOT NULL) = %(rated)s
  AND t."Тривалість" BETWEEN make_interval(secs => %(min_sec)s)
                         AND make_interval(secs => %(max_sec)s)
ORDER BY l."Нікнейм", t."Назва"
"""


class SearchModel:
    def __init__(self, db):
        self.db = db

    def tracks_by_artist(self, params: dict):
        return self.db.fetch(TRACKS_BY_ARTIST, params)

    def track_ratings(self, params: dict):
        return self.db.fetch(TRACK_RATINGS, params)

    def listener_history(self, params: dict):
        return self.db.fetch(LISTENER_HISTORY, params)
