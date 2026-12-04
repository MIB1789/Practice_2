"""Решение практики по Django ORM, SQL и SQLite."""

import json
import os
import sqlite3
import sys
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import connection

from library.models import AvailableTable, Book, BookCopy, BookSelection

BASE_DIR = Path(__file__).resolve().parent
FAVORITE_BOOK_IDS = (8, 13, 15)


def inspect_database():
    tables = AvailableTable.objects.filter(
        table_schema__in=("library", "public")
    ).order_by("table_schema", "table_name")
    print("Доступные таблицы:", list(tables.values_list("table_schema", "table_name")))

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = %s AND table_name IN (%s, %s)
            ORDER BY table_name, ordinal_position
            """,
            ["library", "books", "copies"],
        )
        print("Поля library.books и library.copies:", cursor.fetchall())

    print(
        "Первые книги:",
        list(Book.objects.order_by("id").values_list(
            "id", "title", "author", "genre", "publication_year"
        )[:5]),
    )
    print(
        "Первые экземпляры:",
        list(BookCopy.objects.order_by("book_id").values_list(
            "book_id", "total_copies", "available_copies"
        )[:5]),
    )
    linked_book = Book.objects.filter(bookcopy__isnull=False).order_by("id").values_list(
        "id", "title", "bookcopy__book_id"
    ).first()
    print("Связь книги с экземплярами (id, название, book_id):", linked_book)


def collect_results():
    first = list(
        Book.objects.filter(author="Пушкин")
        .order_by("id")
        .values_list("id", "title")
    )
    second = list(
        Book.objects.order_by("title", "id").values_list("id", "title")[:5]
    )
    third = list(
        Book.objects.filter(genre="роман", bookcopy__available_copies=0)
        .order_by("id")
        .values_list("id", "title", "bookcopy__available_copies")
    )
    fourth = BookCopy.objects.filter(available_copies=0).count()

    selected_ids = list(
        Book.objects.filter(id__in=FAVORITE_BOOK_IDS)
        .order_by("id")
        .values_list("id", flat=True)
    )
    if len(selected_ids) != len(FAVORITE_BOOK_IDS):
        raise ValueError("В каталоге не найдены все книги для личной подборки.")

    BookSelection.objects.bulk_create(
        [BookSelection(book_id=book_id) for book_id in selected_ids],
        ignore_conflicts=True,
    )
    return {1: first, 2: second, 3: third, 4: fourth, 5: selected_ids}


def save_results(results):
    database = BASE_DIR / "results.sqlite3"
    with sqlite3.connect(database) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS results (
                task_no INTEGER PRIMARY KEY,
                result_json TEXT NOT NULL
            )
            """
        )
        db.executemany(
            """
            INSERT INTO results (task_no, result_json) VALUES (?, ?)
            ON CONFLICT(task_no) DO UPDATE SET result_json = excluded.result_json
            """,
            [
                (task_no, json.dumps(result, ensure_ascii=False))
                for task_no, result in results.items()
            ],
        )
        saved = db.execute(
            "SELECT task_no, result_json FROM results ORDER BY task_no"
        ).fetchall()
    print("Результаты из SQLite:", saved)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("Книг в общем каталоге:", Book.objects.count())
    inspect_database()
    results = collect_results()
    for task_no, result in results.items():
        print(f"Задание {task_no}:", result)
    save_results(results)


if __name__ == "__main__":
    main()
