from django.db import models
from films.models import Screening, Seat


class Booking(models.Model):
    STATUS_CHOICES = [
        ('reserved', 'Забронирован'),
        ('paid', 'Оплачен'),
        ('cancelled', 'Отменен'),
        ('used', 'Использован'),
    ]

    customer_name = models.CharField(max_length=100, verbose_name="Имя посетителя")
    customer_email = models.EmailField(verbose_name="Email посетителя")
    customer_phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    screening = models.ForeignKey(Screening, on_delete=models.CASCADE, related_name='bookings')
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='reserved')
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Бронь"
        verbose_name_plural = "Брони"
        ordering = ['-created_at']

    def __str__(self):
        return f"Бронь #{self.id} - {self.customer_name}"


class Ticket(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='tickets')
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE, related_name='tickets')
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = "Билет"
        verbose_name_plural = "Билеты"
        unique_together = ['booking', 'seat']

    def __str__(self):
        return f"Билет: {self.seat} - {self.booking.screening.film.title}"
