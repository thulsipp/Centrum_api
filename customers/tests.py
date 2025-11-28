from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Customer
from django.core.files.uploadedfile import SimpleUploadedFile
import io
import csv

class CustomerAPITestCase(APITestCase):
    
    def setUp(self):
        # Create some sample customers
        Customer.objects.create(first_name="John", last_name="Doe", email="john@example.com", city="Chennai", company="Centrum")
        Customer.objects.create(first_name="Jane", last_name="Smith", email="jane@example.com", city="Mumbai", company="Centrum")
    
    def test_list_customers(self):
        url = reverse('customer-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_create_customer(self):
        url = reverse('customer-create')
        data = {
            "first_name": "Alice",
            "last_name": "Johnson",
            "email": "alice@example.com",
            "city": "Delhi",
            "company": "Centrum"
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Customer.objects.count(), 3)

    def test_retrieve_customer(self):
        customer = Customer.objects.first()
        url = reverse('customer-detail', args=[customer.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], customer.first_name)
    
    def test_update_customer(self):
        customer = Customer.objects.first()
        url = reverse('customer-update', args=[customer.id])
        data = {"first_name": "Johnny"}
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        customer.refresh_from_db()
        self.assertEqual(customer.first_name, "Johnny")
    
    def test_delete_customer(self):
        customer = Customer.objects.first()
        url = reverse('customer-delete', args=[customer.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Customer.objects.count(), 1)

    def test_import_csv(self):
        url = reverse('customer-import')
        # Create a CSV file in memory
        csv_file = io.StringIO()
        writer = csv.writer(csv_file)
        writer.writerow(['first_name', 'last_name', 'email', 'city', 'company'])
        writer.writerow(['Bob', 'Marley', 'bob@example.com', 'Kolkata', 'Centrum'])
        csv_file.seek(0)
        uploaded_file = SimpleUploadedFile("customers.csv", csv_file.read().encode('utf-8'), content_type="text/csv")
        response = self.client.post(url, {'file': uploaded_file})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
