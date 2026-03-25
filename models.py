from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


# ─── CUSTOM USER ──────────────────────────────────────────────────────────────

class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra):
        if not username:
            raise ValueError('Username is required')
        user = self.model(username=username, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(username, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    username        = models.CharField(max_length=50, unique=True)
    full_name       = models.CharField(max_length=120, blank=True)
    preferred_route = models.ForeignKey(
        'Route', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='preferred_by'
    )
    is_active       = models.BooleanField(default=True)
    is_staff        = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)

    objects  = UserManager()
    USERNAME_FIELD  = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'sb_users'

    def __str__(self):
        return self.username


# ─── ROUTE ────────────────────────────────────────────────────────────────────

class Route(models.Model):
    ROUTE_TYPE = [('express', 'Express'), ('local', 'Local')]
    OCC_LEVEL  = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]

    name            = models.CharField(max_length=100)
    route_type      = models.CharField(max_length=10, choices=ROUTE_TYPE)
    stops           = models.JSONField(default=list)          # ["Stop A", "Stop B", ...]
    duration        = models.CharField(max_length=30)         # "22 min"
    frequency       = models.CharField(max_length=40)         # "Every 8 min"
    occupancy       = models.CharField(max_length=10, choices=OCC_LEVEL, default='low')
    active_buses    = models.PositiveSmallIntegerField(default=1)
    is_active       = models.BooleanField(default=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table  = 'sb_routes'
        ordering  = ['id']

    def __str__(self):
        return self.name


# ─── COMPLAINT ────────────────────────────────────────────────────────────────

class Complaint(models.Model):
    STATUS_CHOICES = [
        ('pending',     'Pending'),
        ('reviewing',   'Reviewing'),
        ('resolved',    'Resolved'),
    ]
    CATEGORY_CHOICES = [
        ('Delay / Schedule',  'Delay / Schedule'),
        ('Driver Behaviour',  'Driver Behaviour'),
        ('Vehicle Condition', 'Vehicle Condition'),
        ('Safety Concern',    'Safety Concern'),
        ('Other',             'Other'),
    ]

    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    category   = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='Other')
    subject    = models.CharField(max_length=200)
    description= models.TextField()
    status     = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sb_complaints'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} — {self.subject}'


# ─── REMINDER ─────────────────────────────────────────────────────────────────

class Reminder(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reminders')
    text       = models.CharField(max_length=255)
    reminder_time = models.TimeField(null=True, blank=True)
    is_active  = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sb_reminders'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} — {self.text}'
