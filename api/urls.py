from django.urls import path
from . import views

urlpatterns = [
    # Main API endpoints using APIView classes
    path('classes/', views.ListWorkoutSessionsView.as_view(), name='list_workout_sessions'),
    path('bookings/', views.ListBookingsView.as_view(), name='list_bookings'),
    path('book/', views.BookWorkoutView.as_view(), name='book_workout'),
    
    # Timezone endpoints
    path('timezone-info/', views.TimezoneInfoView.as_view(), name='timezone_info'),
]