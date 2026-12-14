-- Пошукові запити. Параметри позначені як :назва (у коді це %(назва)s).

SELECT a."Назва" AS "Виконавець", a."Країна", t."Назва" AS "Трек", t."Тривалість"
FROM public."Виконавець" AS a
JOIN public."Виконавець_Трек" AS at ON at."Виконавець_ID виконавця" = a."ID виконавця"
JOIN public."Трек" AS t ON t."ID трека" = at."Трек_ID трека"
WHERE a."Назва" LIKE :artist
  AND a."Країна" LIKE :country
  AND t."Тривалість" BETWEEN make_interval(secs => :min_sec)
                         AND make_interval(secs => :max_sec)
ORDER BY a."Назва", t."Назва";

SELECT t."Назва" AS "Трек",
       count(*) AS "Оцінок",
       round(avg(lt."Оцінка"), 2) AS "Середня оцінка"
FROM public."Трек" AS t
JOIN public."Слухач_Трек" AS lt ON lt."Трек_ID трека" = t."ID трека"
WHERE t."Назва" LIKE :title
  AND lt."Оцінка" BETWEEN :min_rating AND :max_rating
GROUP BY t."ID трека", t."Назва"
HAVING count(*) >= :min_count
ORDER BY "Середня оцінка" DESC, "Оцінок" DESC;

SELECT l."Нікнейм", t."Назва" AS "Трек", t."Тривалість", lt."Оцінка"
FROM public."Слухач" AS l
JOIN public."Слухач_Трек" AS lt ON lt."Слухач_ID користувача" = l."ID користувача"
JOIN public."Трек" AS t ON t."ID трека" = lt."Трек_ID трека"
WHERE l."Нікнейм" LIKE :nickname
  AND (lt."Оцінка" IS NOT NULL) = :rated
  AND t."Тривалість" BETWEEN make_interval(secs => :min_sec)
                         AND make_interval(secs => :max_sec)
ORDER BY l."Нікнейм", t."Назва";

