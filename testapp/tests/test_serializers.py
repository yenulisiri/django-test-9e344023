from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add'
        }
        self.calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        self.assertTrue(serializer.is_valid())

    def test_serializer_invalid_data(self):
        invalid_data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Cannot divide by zero.", serializer.errors['non_field_errors'])

    def test_serializer_read_only_fields(self):
        serializer = CalculationSerializer(instance=self.calculation)
        self.assertEqual(serializer.data['id'], self.calculation.id)
        self.assertEqual(serializer.data['result'], self.calculation.result)
        self.assertEqual(str(serializer.data['timestamp']), self.calculation.timestamp.isoformat().replace('+00:00', 'Z'))