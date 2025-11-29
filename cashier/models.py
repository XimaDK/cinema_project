from django.db import models
from bookings.models import Booking


class CashierSession(models.Model):
    cashier_name = models.CharField(max_length=100)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"Смена {self.cashier_name} - {self.start_time.strftime('%d.%m.%Y')}"
