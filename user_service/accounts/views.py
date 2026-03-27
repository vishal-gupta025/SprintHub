"""
User Service API views.
Boundaries:
- Owns profile, role catalog, and workspace membership.
- Validates auth via Auth Service delegation in authentication backend.
"""

from django.conf import settings
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.utils.text import slugify
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserProfile, Role, Workspace, WorkspaceMember
from .serializers import (
    UserProfileSerializer,
    RoleSerializer,
    WorkspaceSerializer,
    WorkspaceMemberReadSerializer,
    WorkspaceMemberCreateSerializer,
    WorkspaceMemberStatusSerializer,
)


class UserMeAPIView(APIView):
    """Get or update current user profile, with Redis cache read-through."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        cache_key = f"profile:{request.user.id}"
        cached_payload = cache.get(cache_key)
        if cached_payload:
            return Response(cached_payload, status=status.HTTP_200_OK)

        # Auto-create local profile from principal data on first access.
        profile, _ = UserProfile.objects.get_or_create(
            auth_user_id=request.user.id,
            defaults={
                'email': request.user.email,
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
            },
        )

        serializer = UserProfileSerializer(profile)
        payload = serializer.data
        cache.set(cache_key, payload, timeout=settings.PROFILE_CACHE_TTL)
        return Response(payload, status=status.HTTP_200_OK)

    def put(self, request):
        profile = get_object_or_404(UserProfile, auth_user_id=request.user.id)
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        serializer.save()
        cache.delete(f"profile:{request.user.id}")
        return Response(serializer.data, status=status.HTTP_200_OK)


class RoleListAPIView(APIView):
    """List role catalog used for workspace memberships."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        roles = Role.objects.all()
        return Response(RoleSerializer(roles, many=True).data, status=status.HTTP_200_OK)


class WorkspaceListCreateAPIView(APIView):
    """Create workspace and list workspaces for which caller is owner/member."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        owned_ids = Workspace.objects.filter(owner_auth_user_id=request.user.id).values_list('id', flat=True)
        member_workspace_ids = WorkspaceMember.objects.filter(
            profile__auth_user_id=request.user.id,
            status=WorkspaceMember.Status.ACTIVE,
        ).values_list('workspace_id', flat=True)

        workspace_ids = set(list(owned_ids) + list(member_workspace_ids))
        workspaces = Workspace.objects.filter(id__in=workspace_ids).order_by('-created_at')
        return Response(WorkspaceSerializer(workspaces, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = WorkspaceSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        name = serializer.validated_data['name']
        generated_slug = serializer.validated_data.get('slug') or slugify(name)

        workspace = Workspace.objects.create(
            name=name,
            slug=generated_slug,
            owner_auth_user_id=request.user.id,
        )

        # Ensure caller has a local profile then add as workspace owner/admin membership.
        owner_profile, _ = UserProfile.objects.get_or_create(
            auth_user_id=request.user.id,
            defaults={
                'email': request.user.email,
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
            },
        )
        owner_role, _ = Role.objects.get_or_create(name='owner', defaults={'description': 'Workspace owner'})
        WorkspaceMember.objects.get_or_create(
            workspace=workspace,
            profile=owner_profile,
            defaults={
                'role': owner_role,
                'status': WorkspaceMember.Status.ACTIVE,
                'invited_by_auth_user_id': request.user.id,
            },
        )

        return Response(WorkspaceSerializer(workspace).data, status=status.HTTP_201_CREATED)


class WorkspaceMemberListCreateAPIView(APIView):
    """List members of a workspace and invite/add a member."""

    permission_classes = [IsAuthenticated]

    def get(self, request, workspace_id):
        workspace = get_object_or_404(Workspace, id=workspace_id)
        memberships = WorkspaceMember.objects.filter(workspace=workspace).select_related('profile', 'role')
        data = WorkspaceMemberReadSerializer(memberships, many=True).data
        return Response(data, status=status.HTTP_200_OK)

    def post(self, request, workspace_id):
        workspace = get_object_or_404(Workspace, id=workspace_id)
        serializer = WorkspaceMemberCreateSerializer(
            data=request.data,
            context={
                'workspace': workspace,
                'invited_by_auth_user_id': request.user.id,
            },
        )
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        membership = serializer.save()
        return Response(WorkspaceMemberReadSerializer(membership).data, status=status.HTTP_201_CREATED)


class WorkspaceMemberStatusAPIView(APIView):
    """Update membership role or status."""

    permission_classes = [IsAuthenticated]

    def patch(self, request, membership_id):
        membership = get_object_or_404(WorkspaceMember, id=membership_id)
        serializer = WorkspaceMemberStatusSerializer(membership, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        updated = serializer.save()
        return Response(WorkspaceMemberReadSerializer(updated).data, status=status.HTTP_200_OK)
