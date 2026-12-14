"""Перетворення винятків PostgreSQL на зрозумілі повідомлення."""
import psycopg
from psycopg import errors


class ModelError(Exception):
    """Помилка, текст якої можна показати користувачу."""


def translate(exc: psycopg.Error, action: str = "") -> ModelError:
    name = exc.diag.constraint_name or ""
    if isinstance(exc, errors.UniqueViolation):
        if "Нікнейм" in name:
            return ModelError("Слухач із таким нікнеймом уже існує.")
        if "Пошта" in name:
            return ModelError("Слухач із такою поштою вже існує.")
        return ModelError("Такий запис уже існує (повтор первинного ключа).")
    if isinstance(exc, errors.ForeignKeyViolation):
        if action == "delete":
            return ModelError(
                f"Видалення заборонено: на цей запис посилаються рядки таблиці "
                f"«{exc.diag.table_name}» (правило NO ACTION). "
                f"Спочатку видаліть пов'язані рядки.")
        return ModelError("Пов'язаного запису не існує: перевірте вибраний ідентифікатор.")
    if isinstance(exc, errors.CheckViolation):
        if "Оцінка" in name:
            return ModelError("Оцінка має бути цілим числом від 1 до 10.")
        return ModelError("Значення не задовольняє обмеження перевірки.")
    if isinstance(exc, errors.NotNullViolation):
        return ModelError(f"Поле «{exc.diag.column_name}» є обов'язковим.")
    if isinstance(exc, errors.StringDataRightTruncation):
        return ModelError("Текст задовгий для цього поля.")
    if isinstance(exc, errors.DataError):
        return ModelError("Значення має неправильний формат або виходить за допустимі межі.")
    if isinstance(exc, errors.UndefinedTable):
        return ModelError("Таблиць не знайдено. Виконайте sql/schema.sql у потрібній базі.")
    if isinstance(exc, psycopg.OperationalError):
        return ModelError("Немає зв'язку з базою даних. Перевірте налаштування та пароль.")
    return ModelError(f"Помилка бази даних (код {exc.sqlstate}). Операцію скасовано.")
