from django.contrib import messages
from django.contrib.auth import login
from decimal import Decimal

from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import role_required
from .forms import ProductForm, RegistrationForm, ReviewForm, StoreForm
from .functions.jsonplaceholder import get_posts
from .models import Order, OrderItem, Product, Profile, Review, Store


def home(request):
    """Display active products from all stores."""
    products = Product.objects.filter(is_active=True, stock__gt=0).select_related("store")
    return render(request, "shop/home.html", {"products": products})


def external_posts(request):
    """Display sample posts retrieved from JSONPlaceholder."""
    user_id = request.GET.get("userId")
    posts = get_posts(user_id=user_id)
    return render(request, "shop/external_posts.html", {"posts": posts})


def register(request):
    """Create a buyer or vendor account and sign the user in."""
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created.")
            return redirect("home")
    else:
        form = RegistrationForm()
    return render(request, "shop/register.html", {"form": form})


def store_list(request):
    """Display stores that shoppers can browse."""
    stores = Store.objects.all().select_related("owner")
    return render(request, "shop/store_list.html", {"stores": stores})


def store_detail(request, pk):
    """Display a store and its active products."""
    store = get_object_or_404(Store, pk=pk)
    products = store.products.all()
    if request.user != store.owner:
        products = products.filter(is_active=True, stock__gt=0)
    return render(
        request,
        "shop/store_detail.html",
        {"store": store, "products": products},
    )


@login_required
@role_required(Profile.Role.VENDOR)
def vendor_dashboard(request):
    """Display the signed-in vendor's stores."""
    stores = Store.objects.filter(owner=request.user)
    return render(request, "shop/vendor_dashboard.html", {"stores": stores})


@login_required
@role_required(Profile.Role.VENDOR)
@permission_required("shop.add_store", raise_exception=True)
def store_create(request):
    """Create a store owned by the signed-in vendor."""
    if request.method == "POST":
        form = StoreForm(request.POST)
        if form.is_valid():
            store = form.save(commit=False)
            store.owner = request.user
            store.save()
            messages.success(request, "Store created.")
            return redirect("vendor_dashboard")
    else:
        form = StoreForm()
    return render(request, "shop/store_form.html", {"form": form, "heading": "Add a store"})


@login_required
@role_required(Profile.Role.VENDOR)
@permission_required("shop.change_store", raise_exception=True)
def store_edit(request, pk):
    """Edit a store belonging to the signed-in vendor."""
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if request.method == "POST":
        form = StoreForm(request.POST, instance=store)
        if form.is_valid():
            form.save()
            messages.success(request, "Store updated.")
            return redirect("vendor_dashboard")
    else:
        form = StoreForm(instance=store)
    return render(request, "shop/store_form.html", {"form": form, "heading": "Edit store"})


@login_required
@role_required(Profile.Role.VENDOR)
@permission_required("shop.delete_store", raise_exception=True)
def store_delete(request, pk):
    """Delete a store only after a vendor confirms with a POST request."""
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if request.method == "POST":
        store.delete()
        messages.success(request, "Store deleted.")
        return redirect("vendor_dashboard")
    return render(request, "shop/store_confirm_delete.html", {"store": store})


@login_required
@role_required(Profile.Role.VENDOR)
@permission_required("shop.add_product", raise_exception=True)
def product_create(request, store_pk):
    """Add a product to a store owned by the signed-in vendor."""
    store = get_object_or_404(Store, pk=store_pk, owner=request.user)
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()
            messages.success(request, "Product added.")
            return redirect("store_detail", pk=store.pk)
    else:
        form = ProductForm()
    return render(
        request,
        "shop/product_form.html",
        {"form": form, "store": store, "heading": "Add a product"},
    )


@login_required
@role_required(Profile.Role.VENDOR)
@permission_required("shop.change_product", raise_exception=True)
def product_edit(request, pk):
    """Edit a product belonging to the signed-in vendor's store."""
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated.")
            return redirect("store_detail", pk=product.store_id)
    else:
        form = ProductForm(instance=product)
    return render(
        request,
        "shop/product_form.html",
        {"form": form, "store": product.store, "heading": "Edit product"},
    )


@login_required
@role_required(Profile.Role.VENDOR)
@permission_required("shop.delete_product", raise_exception=True)
def product_delete(request, pk):
    """Delete a product only after its vendor confirms with a POST request."""
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    if request.method == "POST":
        store_pk = product.store_id
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("store_detail", pk=store_pk)
    return render(request, "shop/product_confirm_delete.html", {"product": product})


def product_detail(request, pk):
    """Display one product and its reviews."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    reviews = product.reviews.select_related("buyer")
    return render(
        request,
        "shop/product_detail.html",
        {"product": product, "reviews": reviews},
    )


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.view_product", raise_exception=True)
def cart_detail(request):
    """Display the products and quantities stored in the buyer's session."""
    cart = request.session.get("cart", {})
    items = []
    total = 0
    valid_cart = {}
    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(pk=int(product_id), is_active=True)
            quantity = int(quantity)
        except (Product.DoesNotExist, TypeError, ValueError):
            continue
        if quantity < 1:
            continue
        valid_cart[product_id] = quantity
        subtotal = product.price * quantity
        items.append({"product": product, "quantity": quantity, "subtotal": subtotal})
        total += subtotal
    if valid_cart != cart:
        request.session["cart"] = valid_cart
        messages.warning(request, "Unavailable items were removed from your cart.")
    return render(request, "shop/cart.html", {"items": items, "total": total})


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.view_product", raise_exception=True)
def cart_add(request, pk):
    """Add a product to the buyer's session cart after checking stock."""
    if request.method != "POST":
        raise PermissionDenied
    product = get_object_or_404(Product, pk=pk, is_active=True)
    try:
        quantity = int(request.POST.get("quantity", "1"))
    except (TypeError, ValueError):
        quantity = 0
    cart = request.session.get("cart", {})
    product_key = str(product.pk)
    current_quantity = int(cart.get(product_key, 0))
    if quantity < 1 or current_quantity + quantity > product.stock:
        messages.error(request, "Choose a quantity that is available in stock.")
        return redirect("product_detail", pk=product.pk)
    cart[product_key] = current_quantity + quantity
    request.session["cart"] = cart
    messages.success(request, f"{product.name} added to your cart.")
    return redirect("cart_detail")


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.view_product", raise_exception=True)
def cart_update(request, pk):
    """Change a cart quantity after confirming that stock is available."""
    if request.method != "POST":
        raise PermissionDenied
    product = get_object_or_404(Product, pk=pk, is_active=True)
    try:
        quantity = int(request.POST.get("quantity", "0"))
    except (TypeError, ValueError):
        quantity = 0
    cart = request.session.get("cart", {})
    if str(pk) not in cart:
        return redirect("cart_detail")
    if quantity < 1 or quantity > product.stock:
        messages.error(request, "Choose a quantity that is available in stock.")
    else:
        cart[str(pk)] = quantity
        request.session["cart"] = cart
        messages.success(request, "Cart updated.")
    return redirect("cart_detail")


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.view_product", raise_exception=True)
def cart_remove(request, pk):
    """Remove a product from the buyer's cart after a POST request."""
    if request.method != "POST":
        raise PermissionDenied
    cart = request.session.get("cart", {})
    cart.pop(str(pk), None)
    request.session["cart"] = cart
    return redirect("cart_detail")


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.add_order", raise_exception=True)
def checkout(request):
    """Create an order, update stock, clear the cart and email an invoice."""
    if request.method != "POST":
        raise PermissionDenied
    cart = request.session.get("cart", {})
    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect("cart_detail")

    try:
        with transaction.atomic():
            product_ids = [int(product_id) for product_id in cart]
            products = Product.objects.select_for_update().filter(
                pk__in=product_ids,
                is_active=True,
            )
            products_by_id = {product.pk: product for product in products}
            order_lines = []
            total = Decimal("0.00")
            for product_id, cart_quantity in cart.items():
                product = products_by_id.get(int(product_id))
                quantity = int(cart_quantity)
                if product is None or quantity < 1 or quantity > product.stock:
                    raise ValueError("A cart product is no longer available in that quantity.")
                order_lines.append((product, quantity))
                total += product.price * quantity

            order = Order.objects.create(buyer=request.user, total=total)
            for product, quantity in order_lines:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    quantity=quantity,
                    unit_price=product.price,
                )
                product.stock -= quantity
                product.save(update_fields=["stock"])
    except (TypeError, ValueError):
        messages.error(request, "A cart item is unavailable. Review your cart and try again.")
        return redirect("cart_detail")

    request.session.pop("cart", None)
    invoice_lines = [f"Order {order.pk} - Red Devils Market", ""]
    for item in order.items.all():
        invoice_lines.append(
            f"{item.product_name} x {item.quantity} - €{item.unit_price * item.quantity:.2f}"
        )
    invoice_lines.append(f"\nTotal: €{order.total:.2f}")
    try:
        sent = send_mail(
            subject=f"Your Red Devils Market order {order.pk}",
            message="\n".join(invoice_lines),
            from_email=None,
            recipient_list=[request.user.email],
            fail_silently=False,
        )
        if not sent:
            messages.warning(request, "Your order was saved, but the invoice email was not sent.")
        else:
            messages.success(request, "Order placed. An invoice has been emailed to you.")
    except Exception:
        messages.warning(request, "Your order was saved, but the invoice email could not be sent.")
    return redirect("order_detail", pk=order.pk)


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.view_order", raise_exception=True)
def order_detail(request, pk):
    """Display an order belonging to the signed-in buyer."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        pk=pk,
        buyer=request.user,
    )
    return render(request, "shop/order_detail.html", {"order": order})


@login_required
@role_required(Profile.Role.BUYER)
@permission_required("shop.add_review", raise_exception=True)
def review_create(request, pk):
    """Save a buyer's review and mark it verified when they bought the product."""
    if request.method != "POST":
        raise PermissionDenied
    product = get_object_or_404(Product, pk=pk, is_active=True)
    if Review.objects.filter(buyer=request.user, product=product).exists():
        messages.error(request, "You have already reviewed this product.")
        return redirect("product_detail", pk=product.pk)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.buyer = request.user
        review.product = product
        review.verified_purchase = OrderItem.objects.filter(
            order__buyer=request.user,
            product=product,
        ).exists()
        review.save()
        messages.success(request, "Your review has been added.")
        return redirect("product_detail", pk=product.pk)
    reviews = product.reviews.select_related("buyer")
    return render(
        request,
        "shop/product_detail.html",
        {"product": product, "reviews": reviews, "review_form": form},
    )
