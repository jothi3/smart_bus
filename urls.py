from django.urls import path
from .views import (
    ApiRootView,
    RegisterView, LoginView, LogoutView, ProfileView,
    RouteListView, RouteDetailView,
    ComplaintListCreateView, ComplaintDetailView,
    ReminderListCreateView, ReminderDetailView,
    StatsView,
)

urlpatterns = [
    path('', ApiRootView.as_view(), name='api-root'),

    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),

    path('profile/', ProfileView.as_view(), name='profile'),

    path('routes/', RouteListView.as_view(), name='route-list'),
    path('routes/<int:pk>/', RouteDetailView.as_view(), name='route-detail'),

    path('complaints/', ComplaintListCreateView.as_view(), name='complaint-list'),
    path('complaints/<int:pk>/', ComplaintDetailView.as_view(), name='complaint-detail'),

    path('reminders/', ReminderListCreateView.as_view(), name='reminder-list'),
    path('reminders/<int:pk>/', ReminderDetailView.as_view(), name='reminder-detail'),

    path('stats/', StatsView.as_view(), name='stats'),
]