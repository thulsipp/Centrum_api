from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from company.models import Company
from user.models import User
from rest_framework_simplejwt.tokens import RefreshToken


class CompanyAPITest(APITestCase):

    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            name="Tester",
            email="tester@example.com",
            password="Test@1234",
        )

        # Generate test access token
        refresh = RefreshToken.for_user(self.user)
        self.access = str(refresh.access_token)

        # Authenticate user for all requests
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

        # Create sample company
        self.company = Company.objects.create(
            name="Demo Company",
            address="123 Demo Street",
            latitude=12.9715987,
            longitude=77.5945660
        )

        # URLs
        self.list_url = reverse("company-list")
        self.detail_url = reverse("company-detail", args=[self.company.id])
        self.create_url = reverse("company-create")
        self.update_url = reverse("company-update", args=[self.company.id])
        self.delete_url = reverse("company-delete", args=[self.company.id])

    # ----------------------------
    # LIST COMPANIES
    # ----------------------------
    def test_company_list(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    # ----------------------------
    # RETRIEVE SINGLE COMPANY
    # ----------------------------
    def test_company_detail(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Demo Company")

    # ----------------------------
    # CREATE COMPANY
    # ----------------------------
    def test_company_create(self):
        payload = {
            "name": "New Company",
            "address": "New Address",
            "latitude": 10.1234567,
            "longitude": 20.7654321
        }

        response = self.client.post(self.create_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "New Company")

    # ----------------------------
    # UPDATE COMPANY
    # ----------------------------
    def test_company_update(self):
        payload = {
            "name": "Updated Company",
            "address": "Updated Address",
            "latitude": 11.2222333,
            "longitude": 22.3333444
        }

        response = self.client.put(self.update_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Updated Company")

        self.company.refresh_from_db()
        self.assertEqual(self.company.name, "Updated Company")

    # ----------------------------
    # DELETE COMPANY
    # ----------------------------
    def test_company_delete(self):
        response = self.client.delete(self.delete_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.assertFalse(Company.objects.filter(id=self.company.id).exists())
