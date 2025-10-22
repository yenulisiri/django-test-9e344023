from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')

    def test_get_endpoint(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 0.0)

    def test_post_endpoint_add_positive_floats(self):
        data = {'num1': 2.5, 'num2': 3.7, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 6.2)
        self.assertEqual(response.data['num1'], 2.5)
        self.assertEqual(response.data['num2'], 3.7)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 6.2)

    def test_post_endpoint_add_positive_negative_floats(self):
        data = {'num1': 5.0, 'num2': -2.5, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 2.5)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 2.5)

    def test_post_endpoint_reject_non_numeric_input(self):
        data = {'num1': 3.14, 'num2': 'abc', 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_reject_overflow(self):
        data = {'num1': 1.7976931348623157E+308, 'num2': 1.0E+300, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_subtract_positive_floats(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 5.3)

    def test_post_endpoint_subtract_negative_floats(self):
        data = {'num1': -5.0, 'num2': -10.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 5.0)

    def test_post_endpoint_subtract_reject_non_numeric_input(self):
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_subtract_reject_overflow(self):
        data = {'num1': 1.0e308, 'num2': -1.0e308, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_multiply_positive_floats(self):
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 10.0)

    def test_post_endpoint_multiply_positive_negative_floats(self):
        data = {'num1': 3.0, 'num2': -2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -6.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, -6.0)

    def test_post_endpoint_multiply_reject_non_numeric_input(self):
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_multiply_reject_null_input(self):
        data = {'num1': None, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_divide_valid_quotient(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 5.0)

    def test_post_endpoint_divide_negative_numbers(self):
        data = {'num1': -10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, -5.0)

    def test_post_endpoint_divide_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_divide_invalid_input_type(self):
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_endpoint(self):
        Calculation.current_result = 10.0
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.current_result, 0.0)

    def test_maintain_current_result(self):
        data = {'num1': 10, 'num2': 5, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.data['current_result'], 15)
        data = {'num1': 15, 'num2': 3, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.data['current_result'], 45)

    def test_clear_calculator_state(self):
        data = {'num1': 5, 'num2': 5, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.data['current_result'], 10)
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.data['current_result'], 0)
        data = {'num1': 5.0, 'num2': 0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = {'num1': 2.0, 'num2': 0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.data['current_result'], 10)
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.data['current_result'], 0)

    def test_reject_invalid_operation(self):
        data = {'num1': 5, 'num2': 3, 'operation': 'SquareRoot'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_execute_addition_operation(self):
        data = {'num1': 5, 'num2': 3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('result', response.data)
        self.assertEqual(response.data['result'], 8)

    def test_execute_subtraction_operation_with_negative_numbers(self):
        data = {'num1': -5, 'num2': -3, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('result', response.data)
        self.assertEqual(response.data['result'], -2)

    def test_arithmetic_operations_maintain_floating_point_precision(self):
        data = {'num1': 1.000000001, 'num2': 2.000000002, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('result', response.data)
        self.assertEqual(response.data['result'], 3.000000003)

        data = {'num1': 1.000000007, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('result', response.data)
        self.assertEqual(response.data['result'], 2.000000014)