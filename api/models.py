from django.db import models
from django.db.models import Sum
from django.utils import timezone
from .timezone_utils import convert_to_user_timezone, format_datetime_for_user

class Workout(models.Model):
    WORKOUT_CHOICES = [
        ('Yoga', 'Yoga'),
        ('Cardio', 'Cardio'),
        ('Strength Training', 'Strength Training'),
        ('HIIT', 'HIIT'),
        ('Zumba', 'Zumba'),
    ]
    
    TIMEZONE_CHOICES = [
        ('IST', 'Asia/Kolkata (IST)'),
        ('UTC', 'UTC'),
        ('EST', 'America/New_York (EST)'),
        ('PST', 'America/Los_Angeles (PST)'),
        ('GMT', 'Europe/London (GMT)'),
        ('JST', 'Asia/Tokyo (JST)'),
        ('AEST', 'Australia/Sydney (AEST)'),
    ]
    
    name = models.CharField(max_length=50, choices=WORKOUT_CHOICES)
    duration = models.PositiveIntegerField(help_text="Duration in minutes")
    max_capacity = models.PositiveIntegerField(help_text="Maximum number of participants")
    instructor = models.CharField(max_length=100, help_text="Name of the instructor")
    time = models.DateTimeField(help_text="Date and time of the workout (stored in UTC)")
    created_timezone = models.CharField(
        max_length=10, 
        choices=TIMEZONE_CHOICES, 
        default='IST',
        help_text="Timezone in which this workout was originally created"
    )

    def __str__(self):
        return f"{self.name} - {self.time.strftime('%Y-%m-%d %H:%M')}"

    def get_time_in_timezone(self, target_timezone='IST'):
        """Get workout time converted to target timezone"""
        return convert_to_user_timezone(self.time, target_timezone)
    
    def get_formatted_time(self, target_timezone='IST'):
        """Get formatted workout time in target timezone"""
        return format_datetime_for_user(self.time, target_timezone)

    @property
    def available_slots(self):
        total_booked = self.workout_bookings.filter(status='confirmed').aggregate(
            total=Sum('count')
        )['total'] or 0
        return self.max_capacity - total_booked


class Booking(models.Model):
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE, related_name='workout_bookings')
    client_name = models.CharField(max_length=100)
    client_email = models.EmailField()
    count = models.PositiveIntegerField(default=1, help_text="Number of spots booked")
    booking_date = models.DateTimeField(auto_now_add=True)
    
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
        ('completed', 'Completed') 
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')

    class Meta:
        ordering = ['-booking_date']
        # Prevent double booking by same email for same workout
        unique_together = ['workout', 'client_email']

    def __str__(self):
        return f"{self.client_name} - {self.workout.name} - {self.count} spots - {self.status}"
    
    def should_be_completed(self):
        """Check if booking should be marked as completed (10 minutes after workout ends)"""
        from django.utils import timezone
        from datetime import timedelta
        
        if self.status != 'confirmed':
            return False
            
        workout_end_time = self.workout.time + timedelta(minutes=self.workout.duration)
        completion_time = workout_end_time + timedelta(minutes=10)
        
        return timezone.now() >= completion_time
    
    def mark_as_completed_if_due(self):
        """Mark booking as completed if it's due"""
        if self.should_be_completed() and self.status == 'confirmed':
            self.status = 'completed'
            self.save()
            return True
        return False