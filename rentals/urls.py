from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home, name='home'),                # homepage
    path('cycles/', views.cycle_list, name='cycle_list'),
    path('cycles/<int:pk>/', views.cycle_detail, name='cycle_detail'),
    path('cycles/<int:pk>/book/', views.create_booking, name='create_booking'),
    path('booking/<int:booking_id>/confirmation/', views.booking_confirmation, name='booking_confirmation'),
    path('bookings/', views.booking_list, name='booking_list'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('payment/success/', views.payment_success, name='payment_success'),
    path('profile/', views.update_profile, name='update_profile'),


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
