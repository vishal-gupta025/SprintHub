from django.utils import timezone
from rest_framework import serializers
from .models import UserProfile, Role, Workspace, WorkspaceMember


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'auth_user_id',
            'email',
            'first_name',
            'last_name',
            'timezone',
            'avatar_url',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'auth_user_id', 'email', 'created_at', 'updated_at']


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'created_at']
        read_only_fields = ['id', 'created_at']


class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = ['id', 'name', 'slug', 'owner_auth_user_id', 'created_at', 'updated_at']
        read_only_fields = ['id', 'owner_auth_user_id', 'created_at', 'updated_at']


class WorkspaceMemberReadSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = WorkspaceMember
        fields = [
            'id',
            'workspace',
            'profile',
            'role',
            'invited_by_auth_user_id',
            'status',
            'joined_at',
            'created_at',
            'updated_at',
        ]


class WorkspaceMemberCreateSerializer(serializers.ModelSerializer):
    profile_auth_user_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = WorkspaceMember
        fields = ['profile_auth_user_id', 'role', 'status']

    def validate_profile_auth_user_id(self, value):
        if not UserProfile.objects.filter(auth_user_id=value).exists():
            raise serializers.ValidationError('Target profile not found in User Service.')
        return value

    def create(self, validated_data):
        profile_auth_user_id = validated_data.pop('profile_auth_user_id')
        profile = UserProfile.objects.get(auth_user_id=profile_auth_user_id)
        workspace = self.context['workspace']
        invited_by_auth_user_id = self.context['invited_by_auth_user_id']

        membership, _ = WorkspaceMember.objects.update_or_create(
            workspace=workspace,
            profile=profile,
            defaults={
                'role': validated_data['role'],
                'status': validated_data.get('status', WorkspaceMember.Status.INVITED),
                'invited_by_auth_user_id': invited_by_auth_user_id,
                'joined_at': timezone.now() if validated_data.get('status') == WorkspaceMember.Status.ACTIVE else None,
            },
        )
        return membership


class WorkspaceMemberStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceMember
        fields = ['role', 'status']

    def validate_status(self, value):
        if value not in WorkspaceMember.Status.values:
            raise serializers.ValidationError('Invalid membership status.')
        return value
