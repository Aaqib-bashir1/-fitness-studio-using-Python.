from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from .models import Workout, Booking
from .serializers import WorkoutSerializer, BookingSerializer
from .timezone_utils import validate_timezone, get_current_time_in_timezone

def normalize_email(email):
    """
    Normalize email to lowercase and strip whitespace
    """
    if email:
        return email.strip().lower()
    return email

class ListWorkoutSessionsView(APIView):
    """
    View to list all upcoming workout sessions/classes with timezone support.
    Query parameters:
    - timezone: Target timezone for displaying times (default: IST)
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """
        GET /api/classes/?timezone=IST
        Returns a list of all upcoming fitness classes in specified timezone
        """
        try:
            # Auto-complete any overdue bookings before showing classes
            from .signals import auto_complete_overdue_bookings
            completed_count = auto_complete_overdue_bookings()
            if completed_count > 0:
                print(f"🔄 Auto-completed {completed_count} overdue bookings")
            
            # Get timezone from query parameters
            user_timezone = request.GET.get('timezone', 'IST')
            
            # Validate timezone
            if not validate_timezone(user_timezone):
                return Response({
                    'error': f'Unsupported timezone: {user_timezone}',
                    'supported_timezones': ['IST', 'UTC', 'EST', 'PST', 'GMT', 'JST', 'AEST']
                }, status=status.HTTP_400_BAD_REQUEST)
            
            now = timezone.now()
            upcoming_workouts = Workout.objects.filter(time__gte=now).order_by('time')
            
            # Pass timezone context to serializer
            serializer = WorkoutSerializer(upcoming_workouts, many=True, context={'request': request})
            
            return Response({
                'message': 'Workout sessions retrieved successfully',
                'count': len(serializer.data),
                'timezone': user_timezone,
                'current_time': get_current_time_in_timezone(user_timezone).strftime('%Y-%m-%d %H:%M:%S %Z'),
                'classes': serializer.data
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Failed to retrieve workout sessions: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ListBookingsView(APIView):
    """
    View to list all bookings for a specific email.
    GET - Returns bookings for authenticated user's email or using provided email
    POST - Returns bookings for specified email in request body
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """
        GET /api/bookings/
        Returns all bookings for the authenticated user's email
        """
        try:
            # Check if user is authenticated
            if not request.user.is_authenticated:
                return Response({
                    'error': 'Authentication required to view your bookings'
                }, status=status.HTTP_401_UNAUTHORIZED)
            
            # Get authenticated user's email and normalize it
            user_email = normalize_email(request.user.email)
            
            if not user_email:
                return Response({
                    'error': 'User email not found'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get all bookings for this user's email
            bookings = Booking.objects.filter(
                client_email=user_email
            ).select_related('workout').order_by('-booking_date')
            
            if not bookings.exists():
                return Response({
                    'message': 'No bookings found for your account',
                    'email': user_email,
                    'bookings': []
                }, status=status.HTTP_200_OK)
            
            serializer = BookingSerializer(bookings, many=True)
            
            return Response({
                'message': 'Your bookings retrieved successfully',
                'email': user_email,
                'count': len(serializer.data),
                'bookings': serializer.data
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Failed to retrieve your bookings: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        """
        POST /api/bookings/
        Returns all bookings for a specified email address
        Body: {"email": "client@example.com"}
        """
        try:
            # Get email from request body and normalize it
            email = normalize_email(request.data.get('email'))
            
            if not email:
                return Response({
                    'error': 'email is required in request body'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Validate email format (basic validation)
            validator = EmailValidator()
            try:
                validator(email)
            except ValidationError:
                return Response({
                    'error': 'Invalid email format'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get all bookings for this email
            bookings = Booking.objects.filter(
                client_email=email
            ).select_related('workout').order_by('-booking_date')
            
            if not bookings.exists():
                return Response({
                    'message': 'No bookings found for this email',
                    'email': email,
                    'bookings': []
                }, status=status.HTTP_200_OK)
            
            serializer = BookingSerializer(bookings, many=True)
            
            return Response({
                'message': 'Bookings retrieved successfully',
                'email': email,
                'count': len(serializer.data),
                'bookings': serializer.data
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Failed to retrieve bookings: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class BookWorkoutView(APIView):
    """
    View to book a workout session.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        POST /api/book/
        Accepts a booking request (class_id, client_name, client_email)
        """
        try:
            # Get data from request
            class_id = request.data.get('class_id')
            client_name = request.data.get('client_name')
            client_email = normalize_email(request.data.get('client_email'))
            count = request.data.get('count', 1)  # Default to 1 if not provided
            
            # Validate required fields
            if not all([class_id, client_name, client_email]):
                return Response({
                    'error': 'class_id, client_name, and client_email are required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Validate count
            if count <= 0:
                return Response({
                    'error': 'count must be a positive number'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get the workout
            try:
                workout = Workout.objects.get(id=class_id)
            except Workout.DoesNotExist:
                return Response({
                    'error': 'Class not found'
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Check if class is in the future
            if workout.time <= timezone.now():
                return Response({
                    'error': 'Cannot book past classes'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Prepare data for serializer
            booking_data = {
                'workout': workout.id,
                'client_name': client_name,
                'client_email': client_email,
                'count': count,
                'status': 'confirmed'
            }
            
            # Use serializer for validation and creation
            serializer = BookingSerializer(data=booking_data)
            
            if serializer.is_valid():
                booking = serializer.save()
                
                return Response({
                    'message': 'Booking confirmed successfully',
                    'booking': BookingSerializer(booking).data
                }, status=status.HTTP_201_CREATED)
            else:
                return Response({
                    'error': 'Booking validation failed',
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({
                'error': f'Booking failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class CompleteOverdueBookingsView(APIView):
    """
    POST /api/admin/complete-overdue-bookings/
    Manually trigger completion of all overdue bookings
    Useful for admin actions or testing
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Check and complete all overdue bookings
        """
        try:
            from .signals import check_and_complete_overdue_bookings
            
            completed_count = check_and_complete_overdue_bookings()
            
            return Response({
                'message': f'Completed {completed_count} overdue booking(s)',
                'completed_count': completed_count
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Failed to cancel booking: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TimezoneInfoView(APIView):
    """
    GET /api/timezone-info/
    Get information about supported timezones and current times
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """
        Get timezone information and current times in different zones
        """
        try:
            from .timezone_utils import SUPPORTED_TIMEZONES, get_current_time_in_timezone
            
            timezone_info = {}
            for tz_code, tz_name in SUPPORTED_TIMEZONES.items():
                current_time = get_current_time_in_timezone(tz_code)
                timezone_info[tz_code] = {
                    'name': tz_name,
                    'current_time': current_time.strftime('%Y-%m-%d %H:%M:%S %Z'),
                    'utc_offset': current_time.strftime('%z')
                }
            
            return Response({
                'message': 'Timezone information retrieved successfully',
                'default_timezone': 'IST',
                'timezones': timezone_info
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Failed to retrieve timezone information: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)