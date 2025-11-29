from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('<int:screening_id>/', views.booking_view, name='booking'),
    path('<int:screening_id>/checkout/', views.checkout_view, name='checkout'),
    path('success/<int:booking_id>/', views.booking_success, name='booking_success'),
]