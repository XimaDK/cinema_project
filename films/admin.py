from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Sum
from .models import Film, Hall, Seat, Screening

class SeatInline(admin.TabularInline):
    model = Seat
    extra = 1
    fields = ['row', 'number']
    ordering = ['row', 'number']


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ['title', 'duration_formatted', 'age_rating', 'has_poster', 'created_at']
    list_filter = ['age_rating', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'poster_preview']
    fieldsets = [
        ('Основная информация', {
            'fields': ['title', 'description', 'duration', 'age_rating']
        }),
        ('Постер', {
            'fields': ['poster', 'poster_preview'],
            'classes': ['collapse']
        }),
        ('Дополнительно', {
            'fields': ['created_at'],
            'classes': ['collapse']
        }),
    ]

    def duration_formatted(self, obj):
        total_seconds = int(obj.duration.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours}ч {minutes}м"

    duration_formatted.short_description = "Продолжительность"

    def has_poster(self, obj):
        return "✅" if obj.poster else "❌"

    has_poster.short_description = "Постер"

    def poster_preview(self, obj):
        if obj.poster:
            return format_html('<img src="{}" style="max-height: 200px;" />', obj.poster.url)
        return "Постер не загружен"

    poster_preview.short_description = "Превью постера"


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ['name', 'capacity', 'seats_count', 'screenings_count']
    search_fields = ['name', 'description']
    inlines = [SeatInline]
    fieldsets = [
        ('Основная информация', {
            'fields': ['name', 'capacity', 'description']
        }),
    ]

    def seats_count(self, obj):
        return obj.seats.count()

    seats_count.short_description = "Количество мест"

    def screenings_count(self, obj):
        return obj.screenings.count()

    screenings_count.short_description = "Сеансов"


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ['hall', 'row', 'number', 'tickets_count']
    list_filter = ['hall']
    search_fields = ['hall__name', 'row']
    list_select_related = ['hall']

    def tickets_count(self, obj):
        return obj.tickets.count()

    tickets_count.short_description = "Проданных билетов"


@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = ['film', 'hall', 'start_time_formatted', 'end_time_calculated', 'price', 'is_past', 'tickets_sold']
    list_filter = ['hall', 'start_time']
    search_fields = ['film__title', 'hall__name']
    readonly_fields = ['end_time_calculated', 'occupancy_rate']
    list_select_related = ['film', 'hall']
    date_hierarchy = 'start_time'

    fieldsets = [
        ('Основная информация', {
            'fields': ['film', 'hall', 'start_time', 'price']
        }),
        ('Статистика', {
            'fields': ['end_time_calculated', 'occupancy_rate'],
            'classes': ['collapse']
        }),
    ]

    def start_time_formatted(self, obj):
        return obj.start_time.strftime('%d.%m.%Y %H:%M')

    start_time_formatted.short_description = "Начало"
    start_time_formatted.admin_order_field = 'start_time'

    def end_time_calculated(self, obj):
        return obj.end_time.strftime('%d.%m.%Y %H:%M')

    end_time_calculated.short_description = "Окончание (вычислено)"

    def is_past(self, obj):
        from django.utils import timezone
        now = timezone.now()
        if obj.start_time < now:
            return format_html('<span style="color: red;">Прошел</span>')
        else:
            return format_html('<span style="color: green;">Предстоит</span>')

    is_past.short_description = "Статус"

    def tickets_sold(self, obj):
        from django.db.models import Count
        sold = obj.bookings.aggregate(
            total_tickets=Count('tickets')
        )['total_tickets'] or 0
        return f"{sold}/{obj.hall.capacity}"

    tickets_sold.short_description = "Билетов продано"

    def occupancy_rate(self, obj):
        from django.db.models import Count
        sold_tickets = obj.bookings.aggregate(
            total_tickets=Count('tickets')
        )['total_tickets'] or 0
        if obj.hall.capacity > 0:
            rate = (sold_tickets / obj.hall.capacity) * 100
            return f"{rate:.1f}% ({sold_tickets}/{obj.hall.capacity})"
        return "0%"

    occupancy_rate.short_description = "Заполняемость зала"