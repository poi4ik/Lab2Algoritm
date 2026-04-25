from datetime import datetime
from urllib.parse import urlparse


DATE_FORMAT = "%d-%m-%Y %H:%M:%S"


class HistoryEntry:

    def __init__(self, url, visited_at, is_bookmark=False):
        self.url = url
        self.visited_at = visited_at
        self.is_bookmark = is_bookmark

    @property
    def domain(self):
        return urlparse(self.url).netloc.lower()

    def visited_at_text(self):
        return self.visited_at.strftime(DATE_FORMAT)


class Node:

    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class BrowserHistory:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def visit(self, url, visited_at=None, is_bookmark=False):
        if not url or not url.strip():
            raise ValueError("URL не может быть пустым")

        entry = HistoryEntry(
            url=url.strip(),
            visited_at=visited_at or datetime.now(),
            is_bookmark=is_bookmark,
        )
        node = Node(entry)

        if self.current is None:
            self.head = node
            self.tail = node
            self.current = node
            self.size = 1
            return entry

        removed = 0
        cursor = self.current.next
        while cursor is not None:
            removed += 1
            cursor = cursor.next

        self.current.next = node
        node.prev = self.current
        self.tail = node
        self.current = node
        self.size = self.size - removed + 1
        return entry

    def back(self):
        if self.current is None or self.current.prev is None:
            return None
        self.current = self.current.prev
        return self.current.value

    def forward(self):
        if self.current is None or self.current.next is None:
            return None
        self.current = self.current.next
        return self.current.value

    def clear(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def search_by_domain(self, domain):
        normalized = domain.strip().lower()
        if not normalized:
            return []
        return [entry for entry in self if normalized in entry.domain]

    def get_period(self, start, end):
        if start > end:
            raise ValueError("Дата начала не может быть позже даты конца")
        return [entry for entry in self if start <= entry.visited_at <= end]

    def to_table(self, entries=None):
        data = entries if entries is not None else list(self)

        headers = ["№", "Дата и время", "URL", "Домен", "Закладка"]
        rows = []

        for index, entry in enumerate(data, start=1):
            rows.append([
                str(index),
                entry.visited_at_text(),
                entry.url,
                entry.domain,
                "да" if entry.is_bookmark else "нет",
            ])

        widths = [len(header) for header in headers]
        for row in rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(cell))

        def format_row(row):
            return " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row))

        separator = "-+-".join("-" * width for width in widths)
        table = [format_row(headers), separator]

        if rows:
            table.extend(format_row(row) for row in rows)
        else:
            table.append("История пуста")

        return "\n".join(table)

    def __iter__(self):
        cursor = self.head
        while cursor is not None:
            yield cursor.value
            cursor = cursor.next

    def __len__(self):
        return self.size


def print_section(title):
    print("\n" + "=" * len(title))
    print(title)
    print("=" * len(title))


def main():
    history = BrowserHistory()

    history.visit("https://mail.google.com", datetime(2026, 3, 20, 10, 0), False)
    history.visit("https://edu.stankin.ru", datetime(2026, 3, 21, 12, 30), True)
    history.visit("https://ru.wikipedia.org", datetime(2026, 3, 22, 9, 15), True)
    history.visit("https://github.com", datetime(2026, 3, 23, 18, 45), False)

    print_section("Вся история")
    print(history.to_table())

    print_section("Навигация назад / вперед")
    previous_page = history.back()
    print("Назад:", previous_page.url if previous_page else "некуда идти")

    next_page = history.forward()
    print("Вперед:", next_page.url if next_page else "некуда идти")

    print_section("Поиск по домену: github.com")
    print(history.to_table(history.search_by_domain("github.com")))

    print_section("История за заданный период")
    start = datetime.strptime("21-03-2026 00:00:00", DATE_FORMAT)
    end = datetime.strptime("22-03-2026 23:59:59", DATE_FORMAT)
    print(history.to_table(history.get_period(start, end)))

    print_section("Открываем новую страницу после перехода назад")
    history.back()
    history.visit("https://stackoverflow.com", datetime(2026, 3, 24, 14, 10), False)
    print(history.to_table())

    print_section("Очистка истории")
    history.clear()
    print(history.to_table())


if __name__ == "__main__":
    main()
