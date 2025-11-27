from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Shop,SiteVisit
from .serializers import ShopSerializer,SiteVisitSerializer
from rest_framework.response import Response
from django.utils import timezone

# Create your views here.

class ShopListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shops = Shop.objects.all()
        serializer = ShopSerializer(shops, many=True)
        return Response(serializer.data)
    
class ShopCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ShopSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Shop created successfully", "data": serializer.data}, status=201)
        return Response(serializer.errors, status=400)
    
class ShopDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, shop_id):
        try:
            shop = Shop.objects.get(id=shop_id)
        except Shop.DoesNotExist:
            return Response({"error": "Shop not found"}, status=404)

        serializer = ShopSerializer(shop)
        return Response(serializer.data)

class ShopUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, shop_id):
        try:
            shop = Shop.objects.get(id=shop_id)
        except Shop.DoesNotExist:
            return Response({"error": "Shop not found"}, status=404)

        serializer = ShopSerializer(shop, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Shop updated successfully", "data": serializer.data})
        return Response(serializer.errors, status=400)
    
    
class ShopDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, shop_id):
        try:
            shop = Shop.objects.get(id=shop_id)
        except Shop.DoesNotExist:
            return Response({"error": "Shop not found"}, status=404)

        shop.delete()
        return Response({"message": "Shop deleted successfully"})
    

class SiteVisitCheckInView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        shop_id = request.data.get("shop_id")
        latitude = request.data.get("latitude")
        longitude = request.data.get("longitude")
        address = request.data.get("address")
        photo = request.FILES.get("photo")

        # Validate shop
        try:
            shop = Shop.objects.get(id=shop_id)
        except Shop.DoesNotExist:
            return Response({"error": "Shop not found"}, status=404)

        # Create visit
        visit = SiteVisit.objects.create(
            user=user,
            shop=shop,
            latitude=latitude,
            longitude=longitude,
            address=address,
            photo=photo
        )

        return Response({
            "message": "Site Visit Check-In Successful",
            "visit_id": visit.id,
            "photo_url": request.build_absolute_uri(visit.photo.url) if visit.photo else None
        }, status=201)

    
class SiteVisitCheckOutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        user = request.user

        try:
            visit = SiteVisit.objects.get(id=pk, user=user, checkout_time__isnull=True)
        except SiteVisit.DoesNotExist:
            return Response({"error": "No active site visit found"}, status=404)

        visit.checkout_time = timezone.now()
        visit.checkout_latitude = request.data.get("latitude")
        visit.checkout_longitude = request.data.get("longitude")
        visit.checkout_address = request.data.get("address")
        visit.checkout_photo = request.FILES.get("photo")

        # Duration
        duration = visit.checkout_time - visit.time
        visit.duration_minutes = int(duration.total_seconds() // 60)

        visit.save()

        return Response({
            "message": "Check-out completed",
            "data": SiteVisitSerializer(visit).data
        })
    
class SiteVisitHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        visits = SiteVisit.objects.filter(user=request.user).order_by("-time")
        serializer = SiteVisitSerializer(visits, many=True)
        return Response(serializer.data)
