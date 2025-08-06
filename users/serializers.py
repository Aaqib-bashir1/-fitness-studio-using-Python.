from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

def normalize_email(email):
    """Normalize email to lowercase and strip whitespace"""
    if email:
        return email.strip().lower()
    return email

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password', 'password_confirm')

    def validate_email(self, value):
        """Normalize email to lowercase"""
        return normalize_email(value)

    def validate(self, attrs):
        if attrs['password'] != attrs["password_confirm"]:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user
    
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'date_joined')
class UserLoginSerializer(serializers.Serializer):
    username_or_email = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate_username_or_email(self, value):
        """Normalize email if it contains @"""
        if '@' in value:
            return normalize_email(value)
        return value.strip() if value else value

    def validate(self, attrs):
        if not attrs.get('username_or_email') or not attrs.get('password'):
            raise serializers.ValidationError("Username/Email and Password are required")
        return attrs