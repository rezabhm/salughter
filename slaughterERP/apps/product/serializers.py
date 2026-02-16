from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.product.models import Unit, ProductCategory, Product


class UnitSerializer(serializers.ModelSerializer):
    """
    Serializer for the Unit model.
    Validates name for non-empty and uniqueness.
    """
    name = serializers.CharField(
        validators=[UniqueValidator(queryset=Unit.objects.all(), message=_("Unit name must be unique."))]
    )

    class Meta:
        model = Unit
        fields = ['id', 'name', 'slug']

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(_("Unit name cannot be empty."))
        return value


class ProductCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for the ProductCategory model.
    Validates name for non-empty and uniqueness.
    """
    name = serializers.CharField(
        validators=[UniqueValidator(queryset=ProductCategory.objects.all(), message=_("Category name must be unique."))]
    )

    class Meta:
        model = ProductCategory
        fields = ['id', 'name', 'slug']

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(_("Category name cannot be empty."))
        return value


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for the Product model.
    Uses PrimaryKeyRelatedField for category and units for write operations.
    """
    category = serializers.PrimaryKeyRelatedField(queryset=ProductCategory.objects.all())
    units = serializers.PrimaryKeyRelatedField(queryset=Unit.objects.all(), many=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'code', 'category', 'units', 'slug']

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(_("Product name cannot be empty."))
        return value

    def validate_code(self, value):
        if not value.strip():
            raise serializers.ValidationError(_("Product code cannot be empty."))
        if Product.objects.filter(code=value).exclude(pk=self.instance.pk if self.instance else None).exists():
            raise serializers.ValidationError(_("Product code must be unique."))
        return value


class ProductCategoryWithProductsSerializer(serializers.ModelSerializer):
    """
    Serializer for ProductCategory with limited products listed by nested serializer.
    Fetches only first 5 products for performance.
    """
    products = serializers.SerializerMethodField()

    class Meta:
        model = ProductCategory
        fields = ['id', 'name', 'slug', 'products']

    def get_products(self, obj):
        # Assumes Product model has related_name='products' on category FK
        products = obj.products.all()[:5]
        return ProductSerializer(products, many=True, read_only=True).data


class UnitWithProductsSerializer(serializers.ModelSerializer):
    """
    Serializer for Unit with limited products listed by nested serializer.
    Fetches only first 5 products for performance.
    """
    products = serializers.SerializerMethodField()

    class Meta:
        model = Unit
        fields = ['id', 'name', 'slug', 'products']

    def get_products(self, obj):
        # Assumes Product model has a ManyToManyField 'units' to Unit
        products = Product.objects.filter(units=obj).select_related('category')[:5]
        return ProductSerializer(products, many=True, read_only=True).data
