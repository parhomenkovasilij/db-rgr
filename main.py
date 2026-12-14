"""Точка входу."""
import getpass
import sys

from config import load_config
from controller.app import Controller
from model.database import Database
from model.errors import ModelError
from view.console import ConsoleView


def main() -> int:
    view = ConsoleView()
    params = load_config()
    try:
        if "password" not in params:
            params["password"] = getpass.getpass("Пароль PostgreSQL: ")
        db = Database(params)
    except ModelError as exc:
        view.error(str(exc))
        return 1
    except (KeyboardInterrupt, EOFError):
        return 1
    try:
        Controller(db, view).run()
    except (KeyboardInterrupt, EOFError):
        view.message("\nЗавершення роботи.")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
