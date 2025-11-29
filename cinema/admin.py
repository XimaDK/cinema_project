from django.contrib import admin
from django.utils import timezone
from bookings.models import Booking, Ticket

admin.site.site_header = "Администрирование Кинотеатра"
admin.site.site_title = "Кинотеатр"
admin.site.index_title = "Панель управления"


class CustomAdminSite(admin.AdminSite):
    def index(self, request, extra_context=None):
        if extra_context is None:
            extra_context = {}

        today = timezone.now().date()

        today_stats = {
            'bookings_today': Booking.objects.filter(created_at__date=today).count(),
            'tickets_today': Ticket.objects.filter(booking__created_at__date=today).count(),
            'revenue_today': sum(ticket.price for ticket in Ticket.objects.filter(booking__created_at__date=today)),
        }

        extra_context['today_stats'] = today_stats
        return super().index(request, extra_context)
