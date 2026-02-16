from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.accounts.serializers import ContactSerializer
from apps.core.models.ownership import City, Agriculture, ProductOwner
from apps.core.models.transportation import Driver, Car
from apps.product.serializers import ProductCategorySerializer


# ======================================================
# City Serializer
# ======================================================

class CitySerializer(serializers.ModelSerializer):
    """
    Serializer for City model.

    Handles:
        - Validation for name uniqueness and non-empty value
        - Validation for non-negative car_code
    """

    class Meta:
        model = City
        fields = ["id", "name", "car_code", "slug"]

    def validate_name(self, value):
        """Validate city name (non-empty and unique)."""

        if not value.strip():
            raise serializers.ValidationError(_("City name cannot be empty."))

        if City.objects.filter(name=value).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(_("City name must be unique."))

        return value

    def validate_car_code(self, value):
        """Validate that car code is not negative."""

        if value < 0:
            raise serializers.ValidationError(_("Car code cannot be negative."))

        return value


# ======================================================
# Agriculture Serializer
# ======================================================

class AgricultureSerializer(serializers.ModelSerializer):
    """
    Serializer for Agriculture model.

    Handles:
        - City relation
        - Custom representation for nested city
        - Name validation
    """

    city = serializers.PrimaryKeyRelatedField(queryset=City.objects.all())

    class Meta:
        model = Agriculture
        fields = ["id", "name", "city", "slug"]

    def to_representation(self, instance):
        """Override representation to include nested city object."""

        rep = super().to_representation(instance)
        rep["city"] = CitySerializer(instance.city).data if instance.city else None
        return rep

    def validate_name(self, value):
        """Validate agriculture name (non-empty)."""

        if not value.strip():
            raise serializers.ValidationError(_("Agriculture name cannot be empty."))

        return value


# ======================================================
# Product Owner Serializer
# ======================================================

class ProductOwnerSerializer(serializers.ModelSerializer):
    """
    Serializer for ProductOwner model.

    Handles:
        - Contact relation
        - Nested contact representation
    """

    contact = serializers.PrimaryKeyRelatedField(
        queryset=ContactSerializer.Meta.model.objects.all()
    )

    class Meta:
        model = ProductOwner
        fields = ["id", "contact", "slug"]

    def to_representation(self, instance):
        """Override representation to include nested contact object."""

        rep = super().to_representation(instance)
        rep["contact"] = (
            ContactSerializer(instance.contact).data if instance.contact else None
        )
        return rep


# ======================================================
# Driver Serializer
# ======================================================

class DriverSerializer(serializers.ModelSerializer):
    """
    Serializer for Driver model.

    Handles:
        - Contact relation
        - Nested contact representation
    """

    contact = serializers.PrimaryKeyRelatedField(
        queryset=ContactSerializer.Meta.model.objects.all()
    )

    class Meta:
        model = Driver
        fields = ["id", "contact", "slug"]

    def to_representation(self, instance):
        """Override representation to include nested contact object."""

        rep = super().to_representation(instance)
        rep["contact"] = (
            ContactSerializer(instance.contact).data if instance.contact else None
        )
        return rep


# ======================================================
# Car Serializer
# ======================================================

class CarSerializer(serializers.ModelSerializer):
    """
    Serializer for Car model.

    Handles:
        - Relations (city_code, product_category, driver)
        - Nested representation for related models
        - License plate validation
    """

    city_code = serializers.PrimaryKeyRelatedField(queryset=City.objects.all())
    product_category = serializers.PrimaryKeyRelatedField(
        queryset=ProductCategorySerializer.Meta.model.objects.all()
    )
    driver = serializers.PrimaryKeyRelatedField(queryset=Driver.objects.all())

    class Meta:
        model = Car
        fields = [
            "id",
            "prefix_number",
            "alphabet",
            "postfix_number",
            "city_code",
            "has_refrigerator",
            "product_category",
            "slug",
            "repetitive",
            "driver",
        ]

    def to_representation(self, instance):
        """Override representation to include nested related objects."""

        rep = super().to_representation(instance)

        rep["city_code"] = (
            CitySerializer(instance.city_code).data if instance.city_code else None
        )
        rep["product_category"] = (
            ProductCategorySerializer(instance.product_category).data
            if instance.product_category
            else None
        )
        rep["driver"] = (
            DriverSerializer(instance.driver).data if instance.driver else None
        )

        return rep

    def validate(self, data):
        """Validate license plate components."""

        if data.get("prefix_number", 0) < 0 or data.get("postfix_number", 0) < 0:
            raise serializers.ValidationError(
                _("License plate numbers cannot be negative.")
            )

        if not data.get("alphabet", "").strip():
            raise serializers.ValidationError(_("Alphabet cannot be empty."))

        return data
