"""URL patterns for the Red Devils Market REST API."""

from django.urls import path

from . import api_views


urlpatterns = [
    path("vendors/<int:vendor_id>/stores/", api_views.vendor_stores, name="api_vendor_stores"),
    path("stores/<int:store_id>/products/", api_views.store_products, name="api_store_products"),
    path("stores/", api_views.create_store, name="api_create_store"),
    path("stores/<int:store_id>/products/add/", api_views.create_product, name="api_create_product"),
    path("vendor/reviews/", api_views.vendor_reviews, name="api_vendor_reviews"),
]
