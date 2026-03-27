from django.urls import path
from .views import (
    UserMeAPIView,
    RoleListAPIView,
    WorkspaceListCreateAPIView,
    WorkspaceMemberListCreateAPIView,
    WorkspaceMemberStatusAPIView,
)

urlpatterns = [
    path('me/', UserMeAPIView.as_view(), name='users_me'),
    path('roles/', RoleListAPIView.as_view(), name='roles_list'),
    path('workspaces/', WorkspaceListCreateAPIView.as_view(), name='workspace_list_create'),
    path('workspaces/<int:workspace_id>/members/', WorkspaceMemberListCreateAPIView.as_view(), name='workspace_member_list_create'),
    path('memberships/<int:membership_id>/', WorkspaceMemberStatusAPIView.as_view(), name='workspace_member_status_update'),
]
