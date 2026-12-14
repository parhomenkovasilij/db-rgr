"""Консольне введення та виведення. Жодної логіки роботи з базою."""


class ConsoleView:
    def ask(self, prompt: str) -> str:
        return input(f"{prompt}: ").strip()

    def message(self, text: str):
        print(text)

    def error(self, text: str):
        print(f"[Помилка] {text}")

    def menu(self, title: str, items: list) -> str:
        print(f"\n=== {title} ===")
        for number, item in enumerate(items, 1):
            print(f"{number}. {item}")
        print("0. Назад / вихід")
        return self.ask("Ваш вибір")

    def table(self, headers: list, rows: list, numbered: bool = False):
        if not rows:
            print("Нічого не знайдено.")
            return
        data = [["—" if v is None else str(v) for v in row] for row in rows]
        head = list(headers)
        if numbered:
            head = ["№"] + head
            data = [[str(i)] + row for i, row in enumerate(data, 1)]
        widths = [max(len(head[i]), *(len(r[i]) for r in data)) for i in range(len(head))]
        print(" | ".join(h.ljust(w) for h, w in zip(head, widths)))
        print("-+-".join("-" * w for w in widths))
        for row in data:
            print(" | ".join(v.ljust(w) for v, w in zip(row, widths)))
