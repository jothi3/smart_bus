from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Route, Complaint, Reminder


# ─── AUTH ─────────────────────────────────────────────────────────────────────

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=4)

    class Meta:
        model  = User
        fields = ('username', 'full_name', 'password')

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('Username already taken.')
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username  = validated_data['username'],
            password  = validated_data['password'],
            full_name = validated_data.get('full_name', ''),
        )


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid username or password.')
        if not user.is_active:
            raise serializers.ValidationError('Account is disabled.')
        data['user'] = user
        return data


# ─── USER ─────────────────────────────────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    preferred_route_name = serializers.CharField(
        source='preferred_route.name', read_only=True
    )

    class Meta:
        model  = User
        fields = ('id', 'username', 'full_name', 'preferred_route', 'preferred_route_name', 'created_at')
        read_only_fields = ('id', 'created_at')


class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ('full_name', 'preferred_route')


# ─── ROUTE ────────────────────────────────────────────────────────────────────

class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Route
        fields = (
            'id', 'name', 'route_type', 'stops',
            'duration', 'frequency', 'occupancy', 'active_buses',
        )


# ─── COMPLAINT ────────────────────────────────────────────────────────────────

class ComplaintSerializer(serializers.ModelSerializer):
    username   = serializers.CharField(source='user.username', read_only=True)
    created_at = serializers.DateTimeField(format='%d %b %Y, %I:%M %p', read_only=True)

    class Meta:
        model  = Complaint
        fields = ('id', 'username', 'category', 'subject', 'description', 'status', 'created_at')
        read_only_fields = ('id', 'username', 'status', 'created_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


# ─── REMINDER ─────────────────────────────────────────────────────────────────

class ReminderSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format='%d %b %Y, %I:%M %p', read_only=True)

    class Meta:
        model  = Reminder
        fields = ('id', 'text', 'reminder_time', 'is_active', 'created_at')
        read_only_fields = ('id', 'created_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
