from django.contrib.auth import get_user_model
from django.conf import settings

import jwt
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication

User = get_user_model()


class CustomJWTAuthentication(JWTAuthentication):
    """
    Custom JWT authentication class.
    Preserves original authentication logic and behavior.
    Only code quality, structure, and readability improvements applied.
    """

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")

        # If no Authorization header or not Bearer token, fallback to other auth classes
        if not auth_header or not auth_header.startswith("Bearer "):
            return None

        token = auth_header.split(" ")[1]

        try:
            # Load public key (original logic preserved)
            with open("configs/settings/jwt/public_key.pem", "rb") as public_key_file:
                jwt_public_key = public_key_file.read()

            # Decode token (original logic preserved)
            payload = jwt.decode(token, jwt_public_key, algorithms=["RS256"])

            user_id = payload.get("user_id")
            if not user_id:
                raise AuthenticationFailed("Invalid token: no user_id found")

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise AuthenticationFailed("User not found")

            # Attach payload for future use (original behavior preserved)
            request.user_payload = payload

            # DRF expected return format
            return user, token

        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Invalid token")
