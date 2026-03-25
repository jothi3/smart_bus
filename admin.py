from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Route, Complaint, Reminder


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display   = ('username', 'full_name', 'is_active', 'is_staff', 'created_at')
    search_fields  = ('username', 'full_name')
    ordering       = ('-created_at',)
    fieldsets      = (
        (None,           {'fields': ('username', 'password')}),
        ('Personal',     {'fields': ('full_name', 'preferred_route')}),
        ('Permissions',  {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets  = (
        (None, {'classes': ('wide',), 'fields': ('username', 'full_name', 'password1', 'password2')}),
    )


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display  = ('name', 'route_type', 'duration', 'occupancy', 'active_buses', 'is_active')
    list_filter   = ('route_type', 'occupancy', 'is_active')
    search_fields = ('name',)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display  = ('subject', 'user', 'category', 'status', 'created_at')
    list_filter   = ('status', 'category')
    search_fields = ('subject', 'user__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display  = ('text', 'user', 'reminder_time', 'is_active', 'created_at')
    list_filter   = ('is_active',)
    search_fields = ('text', 'user__username')
