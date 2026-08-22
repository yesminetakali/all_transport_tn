"""
Serializers for registration, authentication, profile management.
"""
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.core.constants import UserRole, OrganisationType
from apps.users.models import CustomUser, DriverProfile, OperatorProfile, Subscription


class UserSerializer(serializers.ModelSerializer):
    driver_profile_id = serializers.SerializerMethodField()
    operator_profile_id = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = [
            "id", "email", "first_name", "last_name", "phone", "cin",
            "role", "governorate", "date_of_birth", "avatar",
            "is_verified", "date_joined",
            "driver_profile_id", "operator_profile_id",
        ]
        read_only_fields = ["id", "role", "is_verified", "date_joined"]

    def get_driver_profile_id(self, obj):
        profile = getattr(obj, "driver_profile", None)
        return str(profile.id) if profile else None

    def get_operator_profile_id(self, obj):
        profile = getattr(obj, "operator_profile", None)
        return str(profile.id) if profile else None
    def get_driver_profile_id(self, obj):
        profile = getattr(obj, "driver_profile", None)
        return str(profile.id) if profile else None

    def get_operator_profile_id(self, obj):
        profile = getattr(obj, "operator_profile", None)
        return str(profile.id) if profile else None


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = [
            "email", "first_name", "last_name", "phone", "cin",
            "governorate", "date_of_birth", "password", "password_confirm",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError(
                {"password_confirm": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        return CustomUser.objects.create_user(role=UserRole.PASSENGER, **validated_data)


class DriverRegisterSerializer(RegisterSerializer):
    license_number = serializers.CharField(write_only=True)
    license_expiry = serializers.DateField(write_only=True)
    years_of_experience = serializers.IntegerField(write_only=True, required=False, default=0)

    class Meta(RegisterSerializer.Meta):
        fields = RegisterSerializer.Meta.fields + [
            "license_number", "license_expiry", "years_of_experience",
        ]

    def create(self, validated_data):
        license_number = validated_data.pop("license_number")
        license_expiry = validated_data.pop("license_expiry")
        years_of_experience = validated_data.pop("years_of_experience", 0)

        user = CustomUser.objects.create_user(role=UserRole.DRIVER, **validated_data)
        DriverProfile.objects.create(
            user=user,
            license_number=license_number,
            license_expiry=license_expiry,
            years_of_experience=years_of_experience,
        )
        return user


class OperatorRegisterSerializer(RegisterSerializer):
    organisation_name = serializers.CharField(write_only=True)
    organisation_type = serializers.ChoiceField(choices=OrganisationType.choices, write_only=True)
    matricule_fiscal = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta(RegisterSerializer.Meta):
        fields = RegisterSerializer.Meta.fields + [
            "organisation_name", "organisation_type", "matricule_fiscal",
        ]

    def create(self, validated_data):
        organisation_name = validated_data.pop("organisation_name")
        organisation_type = validated_data.pop("organisation_type")
        matricule_fiscal = validated_data.pop("matricule_fiscal", None)

        user = CustomUser.objects.create_user(role=UserRole.OPERATOR, **validated_data)
        OperatorProfile.objects.create(
            user=user,
            organisation_name=organisation_name,
            organisation_type=organisation_type,
            matricule_fiscal=matricule_fiscal or None,
        )
        return user


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "phone", "governorate", "date_of_birth", "avatar"]


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Ancien mot de passe incorrect.")
        return value


class DriverProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = DriverProfile
        fields = [
            "id", "user", "license_number", "license_expiry",
            "years_of_experience", "is_available", "rating", "operator",
        ]
        read_only_fields = ["id", "rating"]


class OperatorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = OperatorProfile
        fields = [
            "id", "user", "organisation_name", "organisation_type",
            "matricule_fiscal", "is_verified_operator",
        ]
        read_only_fields = ["id", "is_verified_operator"]


class SubscriptionSerializer(serializers.ModelSerializer):
    is_valid = serializers.BooleanField(read_only=True)

    class Meta:
        model = Subscription
        fields = ["id", "type", "status", "date_debut", "date_fin", "montant", "is_valid", "created_at"]
        read_only_fields = ["id", "status", "is_valid", "created_at"]
