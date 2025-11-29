from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta


class Film(models.Model):
    AGE_RATINGS = [
        ('G', 'G - Для всех возрастов'),
        ('PG', 'PG - Рекомендуется с родителями'),
        ('PG-13', 'PG-13 - Для детей старше 13 лет'),
        ('R', 'R - Для лиц старше 17 лет'),
        ('NC-17', 'NC-17 - Лицам до 18 лет просмотр запрещен'),
    ]

    title = models.CharField(max_length=200, verbose_name="Название фильма")
    description = models.TextField(verbose_name="Описание")
    duration = models.DurationField(verbose_name="Продолжительность")
    poster = models.ImageField(upload_to='posters/', blank=True, null=True)
    age_rating = models.CharField(max_length=5, choices=AGE_RATINGS)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"

    def __str__(self):
        return self.title


class Hall(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название зала")
    capacity = models.PositiveIntegerField(verbose_name="Вместимость")
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = "Зал"
        verbose_name_plural = "Залы"

    def __str__(self):
        return self.name


class Seat(models.Model):
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='seats')
    row = models.CharField(max_length=3, verbose_name="Ряд")
    number = models.PositiveIntegerField(verbose_name="Номер места")

    class Meta:
        unique_together = ['hall', 'row', 'number']
        verbose_name = "Место"
        verbose_name_plural = "Места"

    def __str__(self):
        return f"Зал {self.hall.name}: Ряд {self.row}, Место {self.number}"


class Screening(models.Model):
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='screenings')
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='screenings')
    start_time = models.DateTimeField(verbose_name="Время начала")
    price = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Цена билета")

    class Meta:
        verbose_name = "Сеанс"
        verbose_name_plural = "Сеансы"
        ordering = ['start_time']

    def __str__(self):
        return f"{self.film.title} - {self.start_time.strftime('%d.%m.%Y %H:%M')}"

    @property
    def end_time(self):
        return self.start_time + self.film.duration

    def clean(self):
        if self.start_time and self.start_time < timezone.now():
            raise ValidationError('Время начала сеанса не может быть в прошлом')