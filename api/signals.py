from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from .models import Booking
from .email_utils import send_booking_email

@receiver(post_save, sender=Booking)
def send_booking_email_notification(sender, instance, created, **kwargs):
    """
    Send email notifications for booking status changes
    """
    try:
        # Send confirmation email for new confirmed bookings
        if created and instance.status == 'confirmed':
            send_booking_email(instance, 'confirmation')
        
        # Send cancellation email for cancelled bookings (not new bookings)
        elif not created and instance.status == 'cancelled':
            send_booking_email(instance, 'cancellation')
        
        # Send completion email for completed bookings (not new bookings)
        elif not created and instance.status == 'completed':
            send_booking_email(instance, 'completion')
            
    except Exception as e:
        print(f"❌ Error in booking email notification: {str(e)}")


@receiver(post_save, sender=Booking)
def auto_complete_booking(sender, instance, created, **kwargs):
    """
    Automatically mark confirmed bookings as completed when the workout ends + 10 minutes grace period
    This signal is triggered whenever a booking is saved, and checks if it should be completed
    """
    # Only process confirmed bookings
    if instance.status == 'confirmed':
        # Use the model method to check and complete if needed
        if instance.mark_as_completed_if_due():
            print(f"🎯 Auto-completed booking {instance.id} for {instance.client_name}")


def auto_complete_overdue_bookings():
    """
    Utility function to automatically complete overdue bookings.
    Called from views to check all confirmed bookings and complete overdue ones.
    """
    from django.utils import timezone
    from datetime import timedelta
    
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
            booking.save()  # This will trigger the completion email via signals
            updated_count += 1
            print(f"✅ Auto-completed booking {booking.id} ({booking.client_name} - {booking.workout.name})")
    
    return updated_count