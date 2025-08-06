from rest_framework import serializers
from .models import Booking, Workout
from .timezone_utils import convert_to_user_timezone, convert_from_user_timezone

def normalize_email(email):
    """Normalize email to lowercase and strip whitespace"""
    if email:
        return email.strip().lower()
    return email

class WorkoutSerializer(serializers.ModelSerializer):
    available_slots = serializers.ReadOnlyField()
    time_ist = serializers.SerializerMethodField()
    time_utc = serializers.SerializerMethodField()
    time_user_timezone = serializers.SerializerMethodField()

    class Meta:
        model = Workout
        fields = ('id', 'name', 'duration', 'max_capacity', 'instructor', 'time', 
                 'created_timezone', 'available_slots', 'time_ist', 'time_utc', 'time_user_timezone')

    def get_time_ist(self, obj):
        """Get time in IST"""
        return obj.get_formatted_time('IST')
    
    def get_time_utc(self, obj):
        """Get time in UTC"""
        return obj.get_formatted_time('UTC')
    
    def get_time_user_timezone(self, obj):
        """Get time in user's preferred timezone from request context"""
        request = self.context.get('request')
        if request:
            user_timezone = request.GET.get('timezone', 'IST')
            return obj.get_formatted_time(user_timezone)
        return obj.get_formatted_time('IST')


class BookingSerializer(serializers.ModelSerializer):
    workout_details = WorkoutSerializer(source='workout', read_only=True)
    workout_time_user_timezone = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = ('id', 'workout', 'client_name', 'client_email', 'count', 'status', 
                 'booking_date', 'workout_details', 'workout_time_user_timezone')
    
    def get_workout_time_user_timezone(self, obj):
        """Get workout time in user's timezone"""
        request = self.context.get('request')
        if request:
            user_timezone = request.GET.get('timezone', 'IST')
            return obj.workout.get_formatted_time(user_timezone)
        return obj.workout.get_formatted_time('IST')
    
    def validate_client_email(self, value):
        """Normalize email to lowercase"""
        return normalize_email(value)
        
    def validate(self, data):
        """Custom validation for booking"""
        workout = data.get('workout')
        client_email = data.get('client_email')
        count = data.get('count', 1)
        
        # Check if already booked
        if Booking.objects.filter(workout=workout, client_email=client_email).exists():
            raise serializers.ValidationError("You have already booked this workout")
        
        # Check if enough slots available for the requested count
        if workout.available_slots < count:
            raise serializers.ValidationError(
                f"Only {workout.available_slots} slots available, but you requested {count} spots"
            )
            
        return data
            
