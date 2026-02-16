from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from apps.accounts.models import CustomUser, Role, Contact
from apps.product.models import Unit
from apps.product.serializers import UnitSerializer


# ======================================================
# Role Serializer
# ======================================================

class RoleSerializer(serializers.ModelSerializer):
    """
    Serializer for Role model.

    Handles:
        - Role basic fields
        - Unit relations (read + write)
        - Validation for role_name uniqueness and emptiness
    """

    units = UnitSerializer(many=True, read_only=True)
    unit_ids = serializers.PrimaryKeyRelatedField(
        queryset=Unit.objects.all(),
        many=True,
        write_only=True,
        required=False,
    )

    class Meta:
        model = Role
        fields = ["id", "role_name", "role_slug", "units", "unit_ids"]
        read_only_fields = ["role_slug"]

    def validate_role_name(self, value):
        """Validate role name (non-empty and unique)."""

        if not value.strip():
            raise serializers.ValidationError(_("Role name cannot be empty."))

        if Role.objects.filter(role_name=value).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(_("Role name must be unique."))

        return value

    def create(self, validated_data):
        """Create role and assign related units."""

        unit_ids = validated_data.pop("unit_ids", [])
        role = Role.objects.create(**validated_data)
        role.units.set(unit_ids)
        return role

    def update(self, instance, validated_data):
        """Update role and its related units."""

        unit_ids = validated_data.pop("unit_ids", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if unit_ids is not None:
            instance.units.set(unit_ids)

        return instance


# ======================================================
# Custom User Serializer
# ======================================================

class CustomUserSerializer(serializers.ModelSerializer):
    """
    Serializer for CustomUser model.

    Handles:
        - Role assignment
        - Password hashing
        - Role read/write separation
    """

    roles = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        many=True,
        write_only=True,
    )
    roles_detail = RoleSerializer(source="roles", many=True, read_only=True)
    password = serializers.CharField(write_only=True, required=False, min_length=6)

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "roles",
            "roles_detail",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):
        """Create user, hash password, and assign roles."""

        roles = validated_data.pop("roles", [])
        password = validated_data.pop("password", None)

        user = CustomUser(**validated_data)

        if password:
            user.set_password(password)
        else:
            # Original behavior preserved
            user.set_password("default-password")

        user.save()
        user.roles.set(roles)

        return user

    def update(self, instance, validated_data):
        """Update user, password, and roles."""

        roles = validated_data.pop("roles", None)
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()

        if roles is not None:
            instance.roles.set(roles)

        return instance


# ======================================================
# Contact Serializer
# ======================================================

class ContactSerializer(serializers.ModelSerializer):
    """
    Serializer for Contact model.

    Handles:
        - Unit relations
        - Name validation
        - Slug read-only protection
    """

    units = UnitSerializer(many=True, read_only=True)
    unit_ids = serializers.PrimaryKeyRelatedField(
        queryset=Unit.objects.all(),
        many=True,
        write_only=True,
        required=False,
    )

    class Meta:
        model = Contact
        fields = ["id", "name", "slug", "units", "unit_ids"]
        read_only_fields = ["slug"]

    def validate_name(self, value):
        """Validate contact name (non-empty and unique)."""

        if not value.strip():
            raise serializers.ValidationError(_("Contact name cannot be empty."))

        if Contact.objects.filter(name=value).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(_("Contact name must be unique."))

        return value

    def create(self, validated_data):
        """Create contact and assign related units."""

        unit_ids = validated_data.pop("unit_ids", [])
        contact = Contact.objects.create(**validated_data)
        contact.units.set(unit_ids)
        return contact

    def update(self, instance, validated_data):
        """Update contact and its related units."""

        unit_ids = validated_data.pop("unit_ids", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if unit_ids is not None:
            instance.units.set(unit_ids)

        return instance
