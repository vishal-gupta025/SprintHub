from django.test import TestCase
from .models import Role


class RoleModelTest(TestCase):
    def test_role_create(self):
        role = Role.objects.create(name='member', description='Standard member')
        self.assertEqual(role.name, 'member')
