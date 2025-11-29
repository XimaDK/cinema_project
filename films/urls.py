from django.urls import path
from . import views

app_name = 'films'

urlpatterns = [
    path('', views.home, name='home'),
    path('films/', views.FilmListView.as_view(), name='film_list'),
    path('films/<int:pk>/', views.FilmDetailView.as_view(), name='film_detail'),
    path('schedule/', views.ScheduleView.as_view(), name='schedule'),
]