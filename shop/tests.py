from datetime import datetime, timedelta
from decimal import Decimal
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Order, OrderItem, Product, Profile, Review, Store
from .roles import assign_role_group


User = get_user_model()


class ShopFlowTests(TestCase):
    """Test the main buyer, vendor and account flows."""

    def create_user(self, username, role):
        """Create a user with the requested shop role."""
        user = User.objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="GoodPassword123!",
        )
        Profile.objects.create(user=user, role=role)
        assign_role_group(user, role)
        return user

    def create_product(self, vendor, **overrides):
        """Create a store and product for a vendor."""
        store = Store.objects.create(owner=vendor, name=f"{vendor.username} Store")
        values = {
            "store": store,
            "name": "Red Devils Scarf",
            "description": "A match-day scarf.",
            "price": Decimal("18.50"),
            "stock": 5,
        }
        values.update(overrides)
        return Product.objects.create(**values)

    def test_home_page_loads_and_lists_active_products(self):
        """Check that shoppers can see an available product on the home page."""
        vendor = self.create_user("seller", Profile.Role.VENDOR)
        self.create_product(vendor)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Red Devils Scarf")

    def test_buyer_can_register_and_get_buyer_permissions(self):
        """Check that registration creates a buyer profile and group."""
        response = self.client.post(
            reverse("register"),
            {
                "username": "matchdaybuyer",
                "email": "buyer@example.com",
                "role": Profile.Role.BUYER,
                "password1": "GoodPassword123!",
                "password2": "GoodPassword123!",
            },
        )

        user = User.objects.get(username="matchdaybuyer")
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(user.profile.role, Profile.Role.BUYER)
        self.assertTrue(user.check_password("GoodPassword123!"))
        self.assertTrue(user.groups.filter(name="Buyer").exists())
        self.assertTrue(user.has_perm("shop.view_product"))

    def test_vendor_can_create_and_edit_a_store(self):
        """Check that a vendor can create and update their own store."""
        vendor = self.create_user("vendor", Profile.Role.VENDOR)
        self.client.force_login(vendor)

        response = self.client.post(
            reverse("store_create"),
            {"name": "Stretford End Goods", "description": "Match-day gear."},
        )
        store = Store.objects.get(owner=vendor)
        self.assertRedirects(response, reverse("vendor_dashboard"))

        response = self.client.post(
            reverse("store_edit", args=[store.pk]),
            {"name": "Stretford End Shop", "description": "Updated goods."},
        )
        store.refresh_from_db()
        self.assertRedirects(response, reverse("vendor_dashboard"))
        self.assertEqual(store.name, "Stretford End Shop")

    def test_vendor_cannot_edit_another_vendors_store(self):
        """Check that store ownership is enforced by the edit view."""
        owner = self.create_user("owner", Profile.Role.VENDOR)
        other_vendor = self.create_user("other", Profile.Role.VENDOR)
        store = Store.objects.create(owner=owner, name="Old Trafford Finds")
        self.client.force_login(other_vendor)

        response = self.client.post(
            reverse("store_edit", args=[store.pk]),
            {"name": "Changed", "description": "Not mine."},
        )

        self.assertEqual(response.status_code, 404)
        store.refresh_from_db()
        self.assertEqual(store.name, "Old Trafford Finds")

    def test_vendor_can_delete_a_product_with_post(self):
        """Check that product deletion requires an explicit POST request."""
        vendor = self.create_user("productvendor", Profile.Role.VENDOR)
        product = self.create_product(vendor)
        self.client.force_login(vendor)

        get_response = self.client.get(reverse("product_delete", args=[product.pk]))
        self.assertEqual(get_response.status_code, 200)
        self.assertTrue(Product.objects.filter(pk=product.pk).exists())

        response = self.client.post(reverse("product_delete", args=[product.pk]))
        self.assertRedirects(response, reverse("store_detail", args=[product.store_id]))
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    def test_buyer_cart_can_be_updated_and_removed(self):
        """Check that cart contents persist in the session across requests."""
        vendor = self.create_user("cartvendor", Profile.Role.VENDOR)
        buyer = self.create_user("cartbuyer", Profile.Role.BUYER)
        product = self.create_product(vendor)
        self.client.force_login(buyer)

        response = self.client.post(reverse("cart_add", args=[product.pk]), {"quantity": 2})
        self.assertRedirects(response, reverse("cart_detail"))
        response = self.client.get(reverse("cart_detail"))
        self.assertContains(response, "Red Devils Scarf")
        self.assertContains(response, 'value="2"')

        response = self.client.post(
            reverse("cart_update", args=[product.pk]),
            {"quantity": 3},
        )
        self.assertRedirects(response, reverse("cart_detail"))
        self.assertEqual(self.client.session["cart"][str(product.pk)], 3)

        self.client.post(reverse("cart_remove", args=[product.pk]))
        self.assertEqual(self.client.session["cart"], {})

    def test_checkout_creates_order_updates_stock_and_emails_invoice(self):
        """Check that checkout saves an order and sends its invoice email."""
        vendor = self.create_user("checkoutvendor", Profile.Role.VENDOR)
        buyer = self.create_user("checkoutbuyer", Profile.Role.BUYER)
        product = self.create_product(vendor)
        self.client.force_login(buyer)
        self.client.post(reverse("cart_add", args=[product.pk]), {"quantity": 2})

        response = self.client.post(reverse("checkout"))

        order = Order.objects.get(buyer=buyer)
        item = OrderItem.objects.get(order=order)
        product.refresh_from_db()
        self.assertRedirects(response, reverse("order_detail", args=[order.pk]))
        self.assertEqual(order.total, Decimal("37.00"))
        self.assertEqual(item.line_total, Decimal("37.00"))
        self.assertEqual(product.stock, 3)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Red Devils Scarf x 2", mail.outbox[0].body)
        self.assertNotIn("cart", self.client.session)

    def test_checkout_keeps_cart_when_stock_changes(self):
        """Check that checkout does not place an order for unavailable stock."""
        vendor = self.create_user("stockvendor", Profile.Role.VENDOR)
        buyer = self.create_user("stockbuyer", Profile.Role.BUYER)
        product = self.create_product(vendor)
        self.client.force_login(buyer)
        self.client.post(reverse("cart_add", args=[product.pk]), {"quantity": 2})
        product.stock = 1
        product.save(update_fields=["stock"])

        response = self.client.post(reverse("checkout"))

        self.assertRedirects(response, reverse("cart_detail"))
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(self.client.session["cart"][str(product.pk)], 2)

    def test_review_without_purchase_is_unverified(self):
        """Check that a buyer can leave an unverified review."""
        vendor = self.create_user("reviewvendor", Profile.Role.VENDOR)
        buyer = self.create_user("reviewbuyer", Profile.Role.BUYER)
        product = self.create_product(vendor)
        self.client.force_login(buyer)

        response = self.client.post(
            reverse("review_create", args=[product.pk]),
            {"rating": 4, "comment": "Great match-day colours."},
        )

        self.assertRedirects(response, reverse("product_detail", args=[product.pk]))
        self.assertFalse(Review.objects.get(buyer=buyer, product=product).verified_purchase)

    def test_review_after_purchase_is_verified(self):
        """Check that a review is verified when the buyer ordered the product."""
        vendor = self.create_user("verifiedvendor", Profile.Role.VENDOR)
        buyer = self.create_user("verifiedbuyer", Profile.Role.BUYER)
        product = self.create_product(vendor)
        order = Order.objects.create(buyer=buyer, total=product.price)
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            quantity=1,
            unit_price=product.price,
        )
        self.client.force_login(buyer)

        self.client.post(
            reverse("review_create", args=[product.pk]),
            {"rating": 5, "comment": "Excellent quality."},
        )

        review = Review.objects.get(buyer=buyer, product=product)
        self.assertTrue(review.verified_purchase)

    def test_password_reset_sends_a_link_without_revealing_account_status(self):
        """Check that reset requests use the development email backend."""
        user = self.create_user("resetbuyer", Profile.Role.BUYER)

        response = self.client.post(
            reverse("shop_password_reset"),
            {"email": user.email},
        )

        self.assertRedirects(response, reverse("shop_password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/reset/", mail.outbox[0].body)

    def test_vendor_can_register_and_get_inventory_permissions(self):
        """Check that vendor registration grants the store and product permissions."""
        response = self.client.post(
            reverse("register"),
            {
                "username": "newvendor",
                "email": "newvendor@example.com",
                "role": Profile.Role.VENDOR,
                "password1": "GoodPassword123!",
                "password2": "GoodPassword123!",
            },
        )

        user = User.objects.get(username="newvendor")
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(user.profile.role, Profile.Role.VENDOR)
        self.assertTrue(user.has_perm("shop.add_store"))
        self.assertTrue(user.has_perm("shop.add_product"))

    def test_vendor_can_create_and_update_a_product(self):
        """Check that product forms save only to a vendor's own store."""
        vendor = self.create_user("inventoryvendor", Profile.Role.VENDOR)
        store = Store.objects.create(owner=vendor, name="Old Trafford Finds")
        self.client.force_login(vendor)

        response = self.client.post(
            reverse("product_create", args=[store.pk]),
            {
                "name": "Match scarf",
                "description": "Red and gold.",
                "price": "20.00",
                "stock": 4,
                "is_active": True,
            },
        )
        product = Product.objects.get(store=store)
        self.assertRedirects(response, reverse("store_detail", args=[store.pk]))
        self.assertEqual(product.price, Decimal("20.00"))

        response = self.client.post(
            reverse("product_edit", args=[product.pk]),
            {
                "name": "Match scarf - home edition",
                "description": "Updated design.",
                "price": "22.50",
                "stock": 7,
                "is_active": True,
            },
        )
        product.refresh_from_db()
        self.assertRedirects(response, reverse("store_detail", args=[store.pk]))
        self.assertEqual(product.name, "Match scarf - home edition")
        self.assertEqual(product.price, Decimal("22.50"))
        self.assertEqual(product.stock, 7)

    def test_vendor_can_delete_a_store_with_post(self):
        """Check that store deletion is explicit and removes its products."""
        vendor = self.create_user("storedeletevendor", Profile.Role.VENDOR)
        product = self.create_product(vendor)
        store = product.store
        self.client.force_login(vendor)

        response = self.client.post(reverse("store_delete", args=[store.pk]))

        self.assertRedirects(response, reverse("vendor_dashboard"))
        self.assertFalse(Store.objects.filter(pk=store.pk).exists())
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    def test_cart_rejects_a_quantity_above_available_stock(self):
        """Check that the buyer cannot add more units than a store has."""
        vendor = self.create_user("stocklimitvendor", Profile.Role.VENDOR)
        buyer = self.create_user("stocklimitbuyer", Profile.Role.BUYER)
        product = self.create_product(vendor, stock=2)
        self.client.force_login(buyer)

        response = self.client.post(
            reverse("cart_add", args=[product.pk]),
            {"quantity": 3},
        )

        self.assertRedirects(response, reverse("product_detail", args=[product.pk]))
        self.assertEqual(self.client.session.get("cart", {}), {})

    def test_buyer_cannot_open_vendor_dashboard(self):
        """Check that the vendor dashboard is limited to vendors."""
        buyer = self.create_user("dashboardbuyer", Profile.Role.BUYER)
        self.client.force_login(buyer)

        response = self.client.get(reverse("vendor_dashboard"))

        self.assertEqual(response.status_code, 403)

    def test_password_reset_link_changes_password(self):
        """Check that a buyer can use their emailed link to reset a password."""
        user = self.create_user("resetflowbuyer", Profile.Role.BUYER)
        self.client.post(reverse("shop_password_reset"), {"email": user.email})
        email = mail.outbox[0]
        reset_url = next(line for line in email.body.splitlines() if "/reset/" in line)

        response = self.client.get(urlsplit(reset_url).path, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose a new password")
        confirm_path = response.request["PATH_INFO"]

        response = self.client.post(
            confirm_path,
            {"new_password1": "AnotherGoodPassword123!", "new_password2": "AnotherGoodPassword123!"},
            follow=True,
        )
        self.assertRedirects(response, reverse("shop_password_reset_complete"))
        user.refresh_from_db()
        self.assertTrue(user.check_password("AnotherGoodPassword123!"))

    @override_settings(PASSWORD_RESET_TIMEOUT=60)
    def test_password_reset_token_expires(self):
        """Check that Django rejects a reset token after its timeout."""
        user = self.create_user("expiredtokenbuyer", Profile.Role.BUYER)
        generator = PasswordResetTokenGenerator()
        token = generator.make_token(user)
        generator._now = lambda: datetime.now() + timedelta(seconds=61)

        self.assertFalse(generator.check_token(user, token))

    def test_unknown_password_reset_email_gets_the_same_confirmation(self):
        """Check that the password reset page does not reveal account existence."""
        response = self.client.post(
            reverse("shop_password_reset"),
            {"email": "nobody@example.com"},
        )

        self.assertRedirects(response, reverse("shop_password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_vendor_cannot_open_buyer_cart(self):
        """Check that role restrictions protect buyer-only pages."""
        vendor = self.create_user("cartdeniedvendor", Profile.Role.VENDOR)
        self.client.force_login(vendor)

        response = self.client.get(reverse("cart_detail"))

        self.assertEqual(response.status_code, 403)
