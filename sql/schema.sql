-- Схема з лабораторної роботи №1
CREATE TABLE public."Виконавець" (
    "ID виконавця" uuid NOT NULL,
    "Назва" character varying(32) NOT NULL,
    "Країна" character varying(56) NOT NULL,
    PRIMARY KEY ("ID виконавця")
);

CREATE TABLE public."Трек" (
    "ID трека" uuid NOT NULL,
    "Назва" character varying(64) NOT NULL,
    "Тривалість" interval(0) NOT NULL,
    PRIMARY KEY ("ID трека")
);

CREATE TABLE public."Слухач" (
    "ID користувача" uuid NOT NULL,
    "Нікнейм" character varying(64) NOT NULL,
    "Пошта" character varying(64) NOT NULL,
    PRIMARY KEY ("ID користувача"),
    CONSTRAINT "Слухач_Нікнейм_key" UNIQUE ("Нікнейм"),
    CONSTRAINT "Слухач_Пошта_key" UNIQUE ("Пошта")
);

CREATE TABLE public."Виконавець_Трек" (
    "Виконавець_ID виконавця" uuid NOT NULL REFERENCES public."Виконавець",
    "Трек_ID трека" uuid NOT NULL REFERENCES public."Трек",
    PRIMARY KEY ("Виконавець_ID виконавця", "Трек_ID трека")
);

CREATE TABLE public."Слухач_Трек" (
    "Слухач_ID користувача" uuid NOT NULL REFERENCES public."Слухач",
    "Трек_ID трека" uuid NOT NULL REFERENCES public."Трек",
    "Оцінка" smallint,
    PRIMARY KEY ("Слухач_ID користувача", "Трек_ID трека"),
    CONSTRAINT "Оцінка_check" CHECK ("Оцінка" BETWEEN 1 AND 10)
);
