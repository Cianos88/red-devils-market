"""Views for the Red Devils Market REST API."""

from django.shortcuts import get_object_or_404
from rest_framework.authentication import BasicAuthentication, SessionAuthentication
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.response import Response
from rest_framework import status

from .models import Product, Review, Store
from .permissions import IsShopUser, IsVendor
from .serializers import ProductSerializer, ReviewSerializer, StoreSerializer


@api_view(["GET"])
@authentication_classes([BasicAuthentication, SessionAuthentication])
@permission_classes([IsShopUser])
def vendor_stores(request, vendor_id):
    """Return the stores owned by the requested vendor to shop users."""
    stores = Store.objects.filter(owner_id=vendor_id).select_related("owner")
    serializer = StoreSerializer(stores, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@authentication_classes([BasicAuthentication, SessionAuthentication])
@permission_classes([IsShopUser])
def store_products(request, store_id):
    """Return available products in a store to buyers and vendors."""
    get_object_or_404(Store, pk=store_id)
    products = Product.objects.filter(
        store_id=store_id,
        is_active=True,
        stock__gt=0,
    ).select_related("store")
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["POST"])
@authentication_classes([BasicAuthentication, SessionAuthentication])
@permission_classes([IsVendor])
def create_store(request):
    """Create a store owned by the authenticated vendor."""
    serializer = StoreSerializer(data=request.data)
    if serializer.is_valid():
        store = serializer.save(owner=request.user)
        return Response(StoreSerializer(store).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@authentication_classes([BasicAuthentication, SessionAuthentication])
@permission_classes([IsVendor])
def create_product(request, store_id):
    """Add a product only to a store owned by the authenticated vendor."""
    store = get_object_or_404(Store, pk=store_id, owner=request.user)
    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        product = serializer.save(store=store)
        return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@authentication_classes([BasicAuthentication, SessionAuthentication])
@permission_classes([IsVendor])
def vendor_reviews(request):
    """Return reviews for products owned by the authenticated vendor."""
    reviews = Review.objects.filter(
        product__store__owner=request.user,
    ).select_related("buyer", "product")
    serializer = ReviewSerializer(reviews, many=True)
    return Response(serializer.data)
