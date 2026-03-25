from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.reverse import reverse

from .models import Route, Complaint, Reminder
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    UpdateProfileSerializer, RouteSerializer,
    ComplaintSerializer, ReminderSerializer,
)

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def get_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }

# ─── API ROOT (for /api/) ─────────────────────────────────────────────────────

class ApiRootView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({
            "auth_register": reverse('register', request=request),
            "auth_login":    reverse('login', request=request),
            "auth_logout":   reverse('logout', request=request),
            "profile":       reverse('profile', request=request),
            "routes":        reverse('route-list', request=request),
            "complaints":    reverse('complaint-list', request=request),
            "reminders":     reverse('reminder-list', request=request),
            "stats":         reverse('stats', request=request),
        })

# ─── AUTH ─────────────────────────────────────────────────────────────────────

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        s = RegisterSerializer(data=request.data)
        if s.is_valid():
            user = s.save()
            tokens = get_tokens(user)
            return Response({
                'message': 'Account created successfully.',
                'user': UserSerializer(user).data,
                **tokens,
            }, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        s = LoginSerializer(data=request.data)
        if s.is_valid():
            user = s.validated_data['user']
            tokens = get_tokens(user)
            return Response({
                'message': 'Login successful.',
                'user': UserSerializer(user).data,
                **tokens,
            })
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh'))
            token.blacklist()
        except Exception:
            pass
        return Response({'message': 'Logged out successfully.'})

# ─── PROFILE ──────────────────────────────────────────────────────────────────

class ProfileView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        s = UpdateProfileSerializer(request.user, data=request.data, partial=True)
        if s.is_valid():
            s.save()
            return Response({
                'message': 'Profile updated.',
                'user': UserSerializer(request.user).data,
            })
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

# ─── ROUTES ───────────────────────────────────────────────────────────────────

class RouteListView(generics.ListAPIView):
    serializer_class = RouteSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Route.objects.filter(is_active=True)
        rtype = self.request.query_params.get('type')
        q = self.request.query_params.get('q')

        if rtype in ('express', 'local'):
            qs = qs.filter(route_type=rtype)

        if q:
            qs = qs.filter(name__icontains=q)

        return qs


class RouteDetailView(generics.RetrieveAPIView):
    serializer_class = RouteSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Route.objects.filter(is_active=True)

# ─── COMPLAINTS ───────────────────────────────────────────────────────────────

class ComplaintListCreateView(generics.ListCreateAPIView):
    serializer_class = ComplaintSerializer

    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user)


class ComplaintDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ComplaintSerializer

    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user)

# ─── REMINDERS ────────────────────────────────────────────────────────────────

class ReminderListCreateView(generics.ListCreateAPIView):
    serializer_class = ReminderSerializer

    def get_queryset(self):
        return Reminder.objects.filter(user=self.request.user, is_active=True)


class ReminderDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ReminderSerializer

    def get_queryset(self):
        return Reminder.objects.filter(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return Response({'message': 'Reminder removed.'}, status=status.HTTP_200_OK)

# ─── STATS ────────────────────────────────────────────────────────────────────

class StatsView(APIView):
    def get(self, request):
        user = request.user
        return Response({
            'routes': Route.objects.filter(is_active=True).count(),
            'complaints': Complaint.objects.filter(user=user).count(),
            'reminders': Reminder.objects.filter(user=user, is_active=True).count(),
        })