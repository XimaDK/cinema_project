from django.urls import path
from . import views

app_name = 'cashier'

urlpatterns = [
    path('', views.cashier_dashboard, name='dashboard'),
    path('screening/<int:screening_id>/', views.cashier_booking, name='screening_booking'),
    path('screening/<int:screening_id>/create/', views.create_booking, name='create_booking'),
]
