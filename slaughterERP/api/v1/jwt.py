from django.conf import settings
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


def get_user_roles_data(user):
    """Helper to serialize user roles with their units."""
    return [
        {
            'role_name': role.role_name,
            'role': role.role_slug,
            'units': [{'name': unit.name, 'slug': unit.slug} for unit in role.units.all().only('name', 'slug')]
        }
        for role in user.roles.all()
    ]


def get_user_data(user):
    """Helper to get user details payload for token and response."""
    return {
        'user_id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_admin': user.is_staff,
        'roles': get_user_roles_data(user)
    }


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT serializer adding user details and roles."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data.update(get_user_data(self.user))
        return data

    def get_token(self, user):
        token = super().get_token(user)
        token.update(get_user_data(user))
        return token


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT obtain view setting tokens in HttpOnly cookies."""
    serializer_class = CustomTokenObtainPairSerializer

    def finalize_response(self, request, response, *args, **kwargs):
        if response.status_code == 200 and isinstance(response, Response):
            access = response.data.get('access')
            refresh = response.data.get('refresh')

            if access and refresh:
                self.set_cookie(response, 'access_token', access, settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds())
                self.set_cookie(response, 'refresh_token', refresh, settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds())
                response.data.pop('access', None)
                response.data.pop('refresh', None)

        return super().finalize_response(request, response, *args, **kwargs)

    @staticmethod
    def set_cookie(response, key, value, max_age):
        response.set_cookie(
            key=key,
            value=value,
            max_age=max_age,
            httponly=True,
            secure=getattr(settings.SIMPLE_JWT, 'AUTH_COOKIE_SECURE', True),
            samesite=getattr(settings.SIMPLE_JWT, 'AUTH_COOKIE_SAMESITE', 'Strict'),
            path=getattr(settings.SIMPLE_JWT, 'AUTH_COOKIE_PATH', '/'),
        )


class CustomTokenRefreshView(TokenRefreshView):
    """Custom JWT refresh view using refresh token from cookie."""

    def post(self, request, *args, **kwargs):
        if 'refresh' not in request.data:
            cookie_refresh = request.COOKIES.get('refresh_token')
            if cookie_refresh:
                request.data['refresh'] = cookie_refresh
        return super().post(request, *args, **kwargs)

    def finalize_response(self, request, response, *args, **kwargs):
        if response.status_code == 200 and isinstance(response, Response):
            access = response.data.get('access')
            if access:
                CustomTokenObtainPairView.set_cookie(
                    response,
                    'access_token',
                    access,
                    settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()
                )
                response.data.pop('access', None)
        return super().finalize_response(request, response, *args, **kwargs)
