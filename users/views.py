from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from django.contrib.auth import get_user_model
from .serializers import UserRegistrationSerializer, UserLoginSerializer, UserSerializer    

User = get_user_model()

def normalize_email(email):
    """Normalize email to lowercase and strip whitespace"""
    if email:
        return email.strip().lower()
    return email

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    User registration endpoint.
    """
    serializer=UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({   
            "message": "User registered successfully",
            "user": UserSerializer(user).data,
            "tokens":{
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            }
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    """
    user login 
    """
    username_or_email = request.data.get('username_or_email')
    password = request.data.get('password')

    if not username_or_email or not password:
        return Response({"error": "username/email and password required"}, status=status.HTTP_400_BAD_REQUEST)
    
    # Normalize if it's an email
    if '@' in username_or_email:
        username_or_email = normalize_email(username_or_email)
    
    # Try to authenticate with username first
    user = authenticate(username=username_or_email, password=password)

    if not user:
        # If username authentication failed, try with email
        try:
            user_obj = User.objects.get(email=username_or_email)
            user = authenticate(username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None
    
    if not user:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
    
    # Generate tokens for successful login
    refresh = RefreshToken.for_user(user)
    return Response({
        "message": "Login successful",
        "user": UserSerializer(user).data,
        "tokens": {
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        }
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """
    User logout endpoint - blacklists all refresh tokens for the authenticated user.
    """
    try:
        # Get refresh token from request data (optional fallback)
        refresh_token = request.data.get('refresh_token')
        
        if refresh_token:
            # If refresh token is provided, blacklist it
            token = RefreshToken(refresh_token)
            token.blacklist()
        else:
            # If no refresh token provided, blacklist all outstanding tokens for the user
            outstanding_tokens = OutstandingToken.objects.filter(user=request.user)
            for outstanding_token in outstanding_tokens:
                # Check if token is not already blacklisted
                if not BlacklistedToken.objects.filter(token=outstanding_token).exists():
                    # Create a blacklisted token entry
                    BlacklistedToken.objects.create(token=outstanding_token)
        
        return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": f"Logout failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)