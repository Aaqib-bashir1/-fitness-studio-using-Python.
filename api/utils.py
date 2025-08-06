from django.utils import timezone
from datetime import timedelta
from .models import Booking

def update_booking_statuses():
    """
    Update booking statuses:
    - Mark confirmed bookings as completed if 10 minutes have passed after workout end
    """
    now = timezone.now()
    updated_count = 0
    
    # Get all confirmed bookings
    confirmed_bookings = Booking.objects.filter(status='confirmed').select_related('workout')
    
    for booking in confirmed_bookings:
        # Calculate when the workout ends
        workout_end_time = booking.workout.time + timedelta(minutes=booking.workout.duration)
        # Add 10 minutes grace period
        completion_time = workout_end_time + timedelta(minutes=10)
        
        # Check if it's time to mark as completed
        if now >= completion_time:
            booking.status = 'completed'
            booking.save()
            updated_count += 1
            print(f'✅ Marked booking {booking.id} ({booking.client_name} - {booking.workout.name}) as completed')
    
    return updated_count

def check_booking_completion_status(booking):
    """
    Check if a specific booking should be marked as completed
    """
    from django.utils import timezone
    from datetime import timedelta
    
    if booking.status != 'confirmed':
        return False
        
    now = timezone.now()
    workout_end_time = booking.workout.time + timedelta(minutes=booking.workout.duration)
    completion_time = workout_end_time + timedelta(minutes=10)
    
    if now >= completion_time:
        booking.status = 'completed'
        booking.save()
        return True
    
    return False
