from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Product, Profile, Review, Store
from .roles import assign_role_group


User = get_user_model()


class RegistrationForm(UserCreationForm):
    """Collect the details and role for a new shop account."""

    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=Profile.Role.choices)

    class Meta:
        """Set the user fields shown on the registration form."""

        model = User
        fields = ["username", "email", "role", "password1", "password2"]

    def save(self, commit=True):
        """Create the user, role profile and matching permission group."""
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            role = self.cleaned_data["role"]
            Profile.objects.create(user=user, role=role)
            assign_role_group(user, role)
        return user


class StoreForm(forms.ModelForm):
    """Collect editable store details."""

    class Meta:
        """Choose fields vendors can edit for their stores."""

        model = Store
        fields = ["name", "description"]


class ProductForm(forms.ModelForm):
    """Collect product details for a vendor's store."""

    price = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)

    class Meta:
        """Choose the product fields shown to vendors."""

        model = Product
        fields = ["name", "description", "price", "stock", "is_active"]


class ReviewForm(forms.ModelForm):
    """Collect a product rating and comment from a buyer."""

    rating = forms.IntegerField(min_value=1, max_value=5)

    class Meta:
        """Choose the review fields a buyer can submit."""

        model = Review
        fields = ["rating", "comment"]
