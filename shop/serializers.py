"""Convert shop models to and from API representations."""

from rest_framework import serializers

from .models import Product, Review, Store


class StoreSerializer(serializers.ModelSerializer):
    """Represent stores without allowing API clients to choose an owner."""

    vendor = serializers.CharField(source="owner.username", read_only=True)

    class Meta:
        """Define fields exposed by the store API."""

        model = Store
        fields = ["id", "vendor", "name", "description", "created_at"]
        read_only_fields = ["id", "vendor", "created_at"]


class ProductSerializer(serializers.ModelSerializer):
    """Represent products without allowing clients to choose their store."""

    class Meta:
        """Define fields exposed by the product API."""

        model = Product
        fields = [
            "id",
            "store",
            "name",
            "description",
            "price",
            "stock",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "store", "created_at"]

    def validate_price(self, value):
        """Reject prices that would also fail the website product form."""
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value


class ReviewSerializer(serializers.ModelSerializer):
    """Represent customer feedback for vendor review."""

    buyer = serializers.CharField(source="buyer.username", read_only=True)
    product = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        """Define fields returned by the vendor review endpoint."""

        model = Review
        fields = [
            "id",
            "buyer",
            "product",
            "rating",
            "comment",
            "verified_purchase",
            "created_at",
        ]
        read_only_fields = fields
