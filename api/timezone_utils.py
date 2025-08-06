"""
Timezone utilities for the fitness studio application
Handles conversion between IST and user timezones
"""
import pytz
from django.utils import timezone
from datetime import datetime

# Define supported timezones
SUPPORTED_TIMEZONES = {
    'IST': 'Asia/Kolkata',
    'UTC': 'UTC',
    'EST': 'America/New_York',
    'PST': 'America/Los_Angeles',
    'GMT': 'Europe/London',
    'JST': 'Asia/Tokyo',
    'AEST': 'Australia/Sydney',
}

DEFAULT_TIMEZONE = 'Asia/Kolkata'  # IST

def get_timezone_object(timezone_name):
    """
    Get timezone object from name
    """
    if timezone_name in SUPPORTED_TIMEZONES:
        return pytz.timezone(SUPPORTED_TIMEZONES[timezone_name])
    return pytz.timezone(DEFAULT_TIMEZONE)

def convert_to_user_timezone(dt, user_timezone='IST'):
    """
    Convert a datetime from UTC to user's timezone
    """
    if dt is None:
        return None
    
    # Ensure the datetime is timezone-aware and in UTC
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.utc)
    elif dt.tzinfo != pytz.UTC:
        dt = dt.astimezone(pytz.UTC)
    
    # Convert to user's timezone
    user_tz = get_timezone_object(user_timezone)
    return dt.astimezone(user_tz)

def convert_from_user_timezone(dt, user_timezone='IST'):
    """
    Convert a datetime from user's timezone to UTC
    """
    if dt is None:
        return None
    
    user_tz = get_timezone_object(user_timezone)
    
    # If naive, assume it's in user's timezone
    if timezone.is_naive(dt):
        dt = user_tz.localize(dt)
    
    # Convert to UTC
    return dt.astimezone(pytz.UTC)

def get_current_time_in_timezone(user_timezone='IST'):
    """
    Get current time in user's timezone
    """
    now_utc = timezone.now()
    return convert_to_user_timezone(now_utc, user_timezone)

def format_datetime_for_user(dt, user_timezone='IST', format_string='%Y-%m-%d %H:%M:%S %Z'):
    """
    Format datetime for display to user in their timezone
    """
    if dt is None:
        return None
    
    user_dt = convert_to_user_timezone(dt, user_timezone)
    return user_dt.strftime(format_string)

def get_timezone_choices():
    """
    Get list of timezone choices for forms/API
    """
    return [(key, f"{key} ({value})") for key, value in SUPPORTED_TIMEZONES.items()]

def validate_timezone(timezone_name):
    """
    Validate if timezone is supported
    """
    return timezone_name in SUPPORTED_TIMEZONES
