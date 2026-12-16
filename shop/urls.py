from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("external-posts/", views.external_posts, name="external_posts"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="shop/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("stores/", views.store_list, name="store_list"),
    path("stores/<int:pk>/", views.store_detail, name="store_detail"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:pk>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:pk>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("products/<int:pk>/review/", views.review_create, name="review_create"),
    path("vendor/", views.vendor_dashboard, name="vendor_dashboard"),
    path("vendor/stores/add/", views.store_create, name="store_create"),
    path("vendor/stores/<int:pk>/edit/", views.store_edit, name="store_edit"),
    path("vendor/stores/<int:pk>/delete/", views.store_delete, name="store_delete"),
    path("vendor/stores/<int:store_pk>/products/add/", views.product_create, name="product_create"),
    path("vendor/products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("vendor/products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="shop/registration/password_reset_form.html",
            email_template_name="shop/registration/password_reset_email.html",
            subject_template_name="shop/registration/password_reset_subject.txt",
            success_url=reverse_lazy("shop_password_reset_done"),
        ),
        name="shop_password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="shop/registration/password_reset_done.html",
        ),
        name="shop_password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="shop/registration/password_reset_confirm.html",
            success_url=reverse_lazy("shop_password_reset_complete"),
        ),
        name="shop_password_reset_confirm",
    ),
    path(
        "reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="shop/registration/password_reset_complete.html",
        ),
        name="shop_password_reset_complete",
    ),
]
