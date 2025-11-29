from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.utils import timezone
from django.db.models import Q
from datetime import datetime, timedelta
from .models import Film, Screening, Hall, Seat


def home(request):
    today = timezone.now().date()

    today_screenings = Screening.objects.filter(
        start_time__date=today,
        start_time__gte=timezone.now()
    ).select_related('film', 'hall').order_by('start_time')

    new_films = Film.objects.order_by('-created_at')[:4]

    next_days = []
    for i in range(1, 4):
        day = today + timedelta(days=i)
        day_screenings = Screening.objects.filter(
            start_time__date=day
        ).select_related('film', 'hall')[:3]
        if day_screenings:
            next_days.append({
                'date': day,
                'screenings': day_screenings
            })

    context = {
        'today_screenings': today_screenings,
        'new_films': new_films,
        'next_days': next_days,
        'today': today,
    }
    return render(request, 'films/home.html', context)


class FilmListView(ListView):
    model = Film
    template_name = 'films/film_list.html'
    context_object_name = 'films'
    paginate_by = 12

    def get_queryset(self):
        queryset = Film.objects.all().order_by('title')

        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(title__icontains=search_query)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class FilmDetailView(DetailView):
    model = Film
    template_name = 'films/film_detail.html'
    context_object_name = 'film'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        film = self.get_object()

        context['screenings'] = Screening.objects.filter(
            film=film,
            start_time__gte=timezone.now()
        ).select_related('hall').order_by('start_time')

        return context


class ScheduleView(ListView):
    model = Screening
    template_name = 'films/schedule.html'
    context_object_name = 'screenings'
    paginate_by = 20

    def get_queryset(self):
        queryset = Screening.objects.filter(
            start_time__gte=timezone.now()
        ).select_related('film', 'hall').order_by('start_time')

        date_filter = self.request.GET.get('date')
        if date_filter:
            try:
                filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
                queryset = queryset.filter(start_time__date=filter_date)
            except ValueError:
                pass

        film_filter = self.request.GET.get('film')
        if film_filter:
            queryset = queryset.filter(film_id=film_filter)

        hall_filter = self.request.GET.get('hall')
        if hall_filter:
            queryset = queryset.filter(hall_id=hall_filter)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['films'] = Film.objects.all()
        context['halls'] = Hall.objects.all()
        context['selected_date'] = self.request.GET.get('date', '')
        context['selected_film'] = self.request.GET.get('film', '')
        context['selected_hall'] = self.request.GET.get('hall', '')

        today = timezone.now().date()
        context['date_range'] = [today + timedelta(days=i) for i in range(7)]

        return context