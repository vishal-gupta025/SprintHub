"""
Domain models owned by User Service.
This service does not store auth credentials; it stores profile and workspace membership metadata.
"""

from django.db import models


class Role(models.Model):
    """Role catalog used by workspace membership."""

    name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'roles'
        ordering = ['name']

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Profile mirrored from Auth Service user identity."""

    auth_user_id = models.BigIntegerField(unique=True, db_index=True)
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    avatar_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.email} ({self.auth_user_id})"


class Workspace(models.Model):
    """Logical collaboration space for projects and members."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=150, unique=True)
    owner_auth_user_id = models.BigIntegerField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'workspaces'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class WorkspaceMember(models.Model):
    """Maps a profile to a workspace with role and membership state."""

    class Status(models.TextChoices):
        INVITED = 'invited', 'Invited'
        ACTIVE = 'active', 'Active'
        REMOVED = 'removed', 'Removed'

    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='memberships')
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='workspace_memberships')
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='workspace_members')
    invited_by_auth_user_id = models.BigIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.INVITED)
    joined_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'workspace_members'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['workspace', 'profile'], name='uniq_workspace_profile_membership'),
        ]

    def __str__(self):
        return f"{self.workspace_id}:{self.profile_id}:{self.status}"
