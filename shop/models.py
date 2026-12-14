from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Store whether an account is a buyer or a vendor."""

    class Role(models.TextChoices):
        """List the account roles available in the shop."""

        BUYER = "buyer", "Buyer"
        VENDOR = "vendor", "Vendor"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=10, choices=Role.choices)

    def __str__(self):
        """Return the user's role for display."""
        return f"{self.user.username} ({self.get_role_display()})"


class Store(models.Model):
    """Represent a store managed by a vendor."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="stores",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Set a predictable order for store listings."""

        ordering = ["name"]

    def __str__(self):
        """Return the store name for display."""
        return self.name


class Product(models.Model):
    """Represent an item sold by a store."""

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="products",
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Show recently added products first."""

        ordering = ["-created_at", "name"]

    def __str__(self):
        """Return the product name for display."""
        return self.name


class Order(models.Model):
    """Record a buyer's completed checkout."""

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        """Show the newest orders first."""

        ordering = ["-created_at"]

    def __str__(self):
        """Return the order number and buyer for display."""
        return f"Order {self.pk} - {self.buyer.username}"


class OrderItem(models.Model):
    """Keep the product, quantity and price recorded at checkout."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    product_name = models.CharField(max_length=120)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        """Return the saved unit price multiplied by the purchased quantity."""
        return self.unit_price * self.quantity

    def __str__(self):
        """Return the purchased product and quantity for display."""
        return f"{self.quantity} x {self.product_name}"


class Review(models.Model):
    """Store a buyer's feedback and purchase verification status."""

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    verified_purchase = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Allow one review from a buyer for each product."""

        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["buyer", "product"],
                name="one_review_per_buyer_product",
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1) & models.Q(rating__lte=5),
                name="review_rating_between_1_and_5",
            ),
        ]

    def __str__(self):
        """Return the rating and product name for display."""
        return f"{self.rating}/5 - {self.product.name}"
