"""
URL configuration for Centrum project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.urls import path
from .views import (ShopListView,ShopCreateView,ShopDetailView,
                    ShopUpdateView,ShopDeleteView,
                    SiteVisitCheckInView,
                    SiteVisitCheckOutView,SiteVisitHistoryView)

urlpatterns = [
    path("shops/", ShopListView.as_view(), name="shops"),
    path("shop/create/", ShopCreateView.as_view(), name="shop-create"),
    path("shop/<int:shop_id>/", ShopDetailView.as_view(), name="shop-detail"),
    path("shop/<int:shop_id>/update/", ShopUpdateView.as_view(), name="shop-update"),
    path("shop/<int:shop_id>/delete/", ShopDeleteView.as_view(), name="shop-delete"),
    path("check-in/", SiteVisitCheckInView.as_view(), name="sitevisit-checkin"),
    path("check-out/<int:pk>/", SiteVisitCheckOutView.as_view(), name="sitevisit-checkout"),
    path("history/", SiteVisitHistoryView.as_view(), name="sitevisit-history"),
]
