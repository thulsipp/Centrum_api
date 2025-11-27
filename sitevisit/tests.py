from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from django.utils import timezone
from user.models import User
from company.models import Company
from sitevisit.models import Shop, SiteVisit


class SiteVisitTests(APITestCase):

    def setUp(self):

        # Create Company
        self.company = Company.objects.create(
            name="My Company",
            address="Hyderabad",
            latitude=17.4,
            longitude=78.4
        )

        # Create User (your create_user does NOT accept company_id)
        self.user = User.objects.create_user(
            email="test@example.com",
            password="password123",
            name="Test User"
        )

        # Attach company manually
        self.user.company = self.company
        self.user.save()

        # Login client
        self.client = APIClient()
        self.client.force_authenticate(self.user)

        # Create a sample Shop
        self.shop = Shop.objects.create(
            company=self.company,
            name="ABC Software",
            address="Hi-Tech City",
            latitude=17.4337,
            longitude=78.3868
        )

    # ------------------------------------------------------------
    # SHOP TESTS
    # ------------------------------------------------------------

    def test_shop_list(self):
        response = self.client.get(reverse("shops"))
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.data), 1)

    def test_shop_create(self):
        data = {
            "company": self.company.id,
            "name": "New Shop",
            "address": "Madhapur",
            "latitude": 17.4,
            "longitude": 78.4,
        }
        response = self.client.post(reverse("shop-create"), data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["data"]["name"], "New Shop")

    def test_shop_detail(self):
        response = self.client.get(reverse("shop-detail", args=[self.shop.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "ABC Software")

    def test_shop_update(self):
        data = {
            "company": self.company.id,
            "name": "Updated Shop",
            "address": "Updated Address",
            "latitude": 17.5,
            "longitude": 78.5,
        }
        response = self.client.put(reverse("shop-update", args=[self.shop.id]), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["name"], "Updated Shop")

    def test_shop_delete(self):
        response = self.client.delete(reverse("shop-delete", args=[self.shop.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["message"], "Shop deleted successfully")

    # ------------------------------------------------------------
    # SITE VISIT TESTS
    # ------------------------------------------------------------

    def test_sitevisit_check_in(self):
        data = {
            "shop_id": self.shop.id,
            "latitude": 17.4337,
            "longitude": 78.3868,
            "address": "Check-in Address",
        }

        response = self.client.post(reverse("sitevisit-checkin"), data)
        self.assertEqual(response.status_code, 201)
        self.assertIn("visit_id", response.data)

    def test_sitevisit_check_out(self):
        visit = SiteVisit.objects.create(
            user=self.user,
            shop=self.shop,
            latitude=17.43,
            longitude=78.38,
            address="Check-in"
        )

        data = {
            "latitude": 17.44,
            "longitude": 78.39,
            "address": "Checkout Address",
        }

        response = self.client.post(reverse("sitevisit-checkout", args=[visit.id]), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["message"], "Check-out completed")

    def test_sitevisit_history(self):
        SiteVisit.objects.create(
            user=self.user,
            shop=self.shop,
            latitude=17.4,
            longitude=78.4,
            address="Visit 1"
        )
        SiteVisit.objects.create(
            user=self.user,
            shop=self.shop,
            latitude=17.5,
            longitude=78.5,
            address="Visit 2"
        )

        response = self.client.get(reverse("sitevisit-history"))
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.data), 2)
