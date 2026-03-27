from django.contrib import admin
from .models import UserProfile, Role, Workspace, WorkspaceMember


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'auth_user_id', 'email', 'first_name', 'last_name', 'is_active', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'auth_user_id')
    list_filter = ('is_active', 'created_at')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'owner_auth_user_id', 'created_at')
    search_fields = ('name', 'slug', 'owner_auth_user_id')


@admin.register(WorkspaceMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ('id', 'workspace', 'profile', 'role', 'status', 'invited_by_auth_user_id', 'created_at')
    list_filter = ('status', 'role', 'created_at')
    search_fields = ('workspace__name', 'profile__email', 'profile__auth_user_id')
