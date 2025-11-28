import os
from django.conf import settings
from django.core.cache import cache
from rest_framework import generics, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.filters import OrderingFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Customer
from .serializers import CustomerSerializer
from .tasks import import_customers_from_csv

# ----------------------------
# Pagination Class
# ----------------------------
class CustomerPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

# ----------------------------
# CSV Import API
# ----------------------------
class CustomerImportView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('file', openapi.IN_FORM, type=openapi.TYPE_FILE, description="CSV file to upload")
        ],
        responses={200: "CSV upload successful. Importing in background."}
    )
    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response({"error": "CSV file is required"}, status=400)

        file_path = os.path.join(settings.MEDIA_ROOT, file.name)
        with open(file_path, 'wb+') as f:
            for chunk in file.chunks():
                f.write(chunk)

        import_customers_from_csv.delay(file_path)

        return Response({"message": "CSV upload successful. Importing in background."}, status=200)

# ----------------------------
# Customer CRUD APIs
# ----------------------------
class CustomerCreateView(generics.CreateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

# ----------------------------
# List API with Pagination, Sorting, and Redis Cache
# ----------------------------
class CustomerListView(generics.ListAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    pagination_class = CustomerPagination
    filter_backends = [OrderingFilter]
    ordering_fields = ['first_name', 'last_name', 'subscription_date', 'company', 'city']
    ordering = ['id']  # default ordering

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Page number", type=openapi.TYPE_INTEGER),
            openapi.Parameter('page_size', openapi.IN_QUERY, description="Items per page", type=openapi.TYPE_INTEGER),
            openapi.Parameter('ordering', openapi.IN_QUERY, description="Sort by fields, e.g., first_name,-city", type=openapi.TYPE_STRING),
        ]
    )
    def list(self, request, *args, **kwargs):
        cache_key = f"customers:{request.get_full_path()}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=getattr(settings, 'CACHE_TTL', 300))
        return response

class CustomerDetailView(generics.RetrieveAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

class CustomerUpdateView(generics.UpdateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = True  # allow partial update
        return super().update(request, *args, **kwargs)

class CustomerDeleteView(generics.DestroyAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
