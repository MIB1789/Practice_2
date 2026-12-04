"""Модели существующих таблиц учебной базы sql_practice."""

from django.db import models


class Book(models.Model):
    id = models.IntegerField(primary_key=True)
    title = models.TextField()
    author = models.TextField()
    genre = models.TextField()
    publication_year = models.IntegerField()

    class Meta:
        managed = False
        db_table = '"library"."books"'


class BookCopy(models.Model):
    book = models.OneToOneField(
        Book,
        on_delete=models.DO_NOTHING,
        primary_key=True,
        db_column="book_id",
    )
    total_copies = models.IntegerField()
    available_copies = models.IntegerField()

    class Meta:
        managed = False
        db_table = '"library"."copies"'


class BookSelection(models.Model):
    book_id = models.IntegerField(primary_key=True)

    class Meta:
        managed = False
        db_table = "book_selection"


class AvailableTable(models.Model):
    table_schema = models.CharField(max_length=63)
    table_name = models.CharField(max_length=63)
    table_type = models.CharField(max_length=30)
    pk = models.CompositePrimaryKey("table_schema", "table_name")

    class Meta:
        managed = False
        db_table = '"information_schema"."tables"'
