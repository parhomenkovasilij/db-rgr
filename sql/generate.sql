-- Генерація даних. Запуск у psql: psql -v n=1000 -f generate.sql

INSERT INTO public."Виконавець" ("ID виконавця", "Назва", "Країна")
SELECT gen_random_uuid(),
       (ARRAY['Нічний','Срібний','Тихий','Дикий','Сонячний','Північний'])[1 + floor(random()*6)::int]
       || ' ' || (ARRAY['Гурт','Вітер','Океан','Квартет','Промінь','Ліс'])[1 + floor(random()*6)::int]
       || ' ' || g,
       (ARRAY['Україна','Польща','США','Велика Британія','Франція','Японія'])[1 + floor(random()*6)::int]
FROM generate_series(1, :n) AS g;

INSERT INTO public."Трек" ("ID трека", "Назва", "Тривалість")
SELECT gen_random_uuid(),
       (ARRAY['Ранок','Дорога','Місто','Мрія','Зорі','Дощ','Весна','Тиша'])[1 + floor(random()*8)::int]
       || ' ' || (ARRAY['над рікою','без меж','у горах','додому','назавжди'])[1 + floor(random()*5)::int]
       || ' ' || g,
       make_interval(secs => 90 + floor(random()*300)::int)
FROM generate_series(1, :n) AS g;

INSERT INTO public."Слухач" ("ID користувача", "Нікнейм", "Пошта")
SELECT gen_random_uuid(), nick, nick || '@example.com'
FROM (
    SELECT (ARRAY['cat','fox','owl','wolf','bear','hawk'])[1 + floor(random()*6)::int]
           || '_' || substr(md5(gen_random_uuid()::text), 1, 12) AS nick
    FROM generate_series(1, :n)
) AS s
ON CONFLICT DO NOTHING;

WITH l AS (SELECT "ID виконавця" AS id, row_number() OVER () AS rn FROM public."Виконавець"),
     r AS (SELECT "ID трека" AS id, row_number() OVER () AS rn FROM public."Трек"),
     picks AS (
         SELECT DISTINCT 1 + floor(random() * (SELECT count(*) FROM l))::bigint AS ln,
                         1 + floor(random() * (SELECT count(*) FROM r))::bigint AS rn
         FROM generate_series(1, (:n * 1.2)::int)
     )
INSERT INTO public."Виконавець_Трек" ("Виконавець_ID виконавця", "Трек_ID трека")
SELECT l.id, r.id
FROM picks JOIN l ON l.rn = picks.ln JOIN r ON r.rn = picks.rn
LIMIT :n
ON CONFLICT DO NOTHING;

WITH l AS (SELECT "ID користувача" AS id, row_number() OVER () AS rn FROM public."Слухач"),
     r AS (SELECT "ID трека" AS id, row_number() OVER () AS rn FROM public."Трек"),
     picks AS (
         SELECT DISTINCT 1 + floor(random() * (SELECT count(*) FROM l))::bigint AS ln,
                         1 + floor(random() * (SELECT count(*) FROM r))::bigint AS rn
         FROM generate_series(1, (:n * 1.2)::int)
     )
INSERT INTO public."Слухач_Трек" ("Слухач_ID користувача", "Трек_ID трека", "Оцінка")
SELECT l.id, r.id, CASE WHEN random() < 0.8 THEN 1 + floor(random()*10)::int END
FROM picks JOIN l ON l.rn = picks.ln JOIN r ON r.rn = picks.rn
LIMIT :n
ON CONFLICT DO NOTHING;

