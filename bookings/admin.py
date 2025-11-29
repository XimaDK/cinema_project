from django.contrib import admin
from django.utils.html import format_html
from .models import Booking, Ticket


class TicketInline(admin.TabularInline):
    model = Ticket
    extra = 0
    readonly_fields = ['seat', 'price']
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'screening_info', 'tickets_count', 'total_cost', 'status_badge',
                    'created_at_formatted']
    list_filter = ['status', 'created_at', 'screening__film', 'screening__hall']
    search_fields = ['customer_name', 'customer_email', 'customer_phone']
    readonly_fields = ['created_at', 'total_cost', 'booking_details']
    inlines = [TicketInline]
    actions = ['mark_as_paid', 'mark_as_cancelled']
    list_select_related = ['screening__film', 'screening__hall']

    fieldsets = [
        ('Информация о клиенте', {
            'fields': ['customer_name', 'customer_email', 'customer_phone']
        }),
        ('Информация о брони', {
            'fields': ['screening', 'status', 'total_cost', 'created_at']
        }),
        ('Детали брони', {
            'fields': ['booking_details'],
            'classes': ['collapse']
        }),
    ]

    def screening_info(self, obj):
        return f"{obj.screening.film.title} - {obj.screening.start_time.strftime('%d.%m %H:%M')}"

    screening_info.short_description = "Сеанс"
    screening_info.admin_order_field = 'screening__start_time'

    def tickets_count(self, obj):
        return obj.tickets.count()

    tickets_count.short_description = "Билетов"

    def status_badge(self, obj):
        colors = {
            'reserved': 'orange',
            'paid': 'green',
            'cancelled': 'red',
            'used': 'blue'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; border-radius: 10px;">{}</span>',
            colors.get(obj.status, 'gray'),
            obj.get_status_display()
        )

    status_badge.short_description = "Статус"

    def created_at_formatted(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')

    created_at_formatted.short_description = "Создано"
    created_at_formatted.admin_order_field = 'created_at'

    def booking_details(self, obj):
        tickets_info = ""
        for ticket in obj.tickets.all():
            tickets_info += f"<li>Ряд {ticket.seat.row}, Место {ticket.seat.number} - {ticket.price} руб.</li>"

        return format_html(f"""
        <strong>Сеанс:</strong> {obj.screening}<br>
        <strong>Фильм:</strong> {obj.screening.film.title}<br>
        <strong>Зал:</strong> {obj.screening.hall.name}<br>
        <strong>Время:</strong> {obj.screening.start_time.strftime('%d.%m.%Y %H:%M')}<br>
        <strong>Билеты:</strong><ul>{tickets_info}</ul>
        """)

    booking_details.short_description = "Детали бронирования"

    def mark_as_paid(self, request, queryset):
        updated = queryset.update(status='paid')
        self.message_user(request, f"{updated} бронирований отмечены как оплаченные")

    mark_as_paid.short_description = "Отметить как оплаченные"

    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f"{updated} бронирований отменены")

    mark_as_cancelled.short_description = "Отменить бронирования"


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['id', 'booking_customer', 'screening_info', 'seat_info', 'price']
    list_filter = ['booking__screening__film', 'booking__screening__hall']
    search_fields = ['booking__customer_name', 'seat__row', 'seat__number']
    readonly_fields = ['ticket_details']
    list_select_related = ['booking__screening__film', 'booking__screening__hall', 'seat']

    def booking_customer(self, obj):
        return obj.booking.customer_name

    booking_customer.short_description = "Покупатель"
    booking_customer.admin_order_field = 'booking__customer_name'

    def screening_info(self, obj):
        return obj.booking.screening

    screening_info.short_description = "Сеанс"

    def seat_info(self, obj):
        return f"Ряд {obj.seat.row}, Место {obj.seat.number}"

    seat_info.short_description = "Место"

    def ticket_details(self, obj):
        return format_html(f"""
        <strong>Бронь #:</strong> {obj.booking.id}<br>
        <strong>Клиент:</strong> {obj.booking.customer_name}<br>
        <strong>Email:</strong> {obj.booking.customer_email}<br>
        <strong>Телефон:</strong> {obj.booking.customer_phone or 'Не указан'}<br>
        <strong>Фильм:</strong> {obj.booking.screening.film.title}<br>
        <strong>Зал:</strong> {obj.booking.screening.hall.name}<br>
        <strong>Время:</strong> {obj.booking.screening.start_time.strftime('%d.%m.%Y %H:%M')}<br>
        <strong>Место:</strong> Ряд {obj.seat.row}, Место {obj.seat.number}<br>
        <strong>Цена:</strong> {obj.price} руб.
        """)

    ticket_details.short_description = "Детали билета"