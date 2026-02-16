from rest_framework.views import APIView


class BaseAPIView(APIView):
    """
    Base API view class.

    This class acts as a common base for all API views.
    Currently, it only overrides `dispatch` to allow future
    request/response interception, logging, tracing, or hooks.

    Note:
        Logic is intentionally preserved.
        This is a structural and readability refactor only.
    """

    def dispatch(self, request, *args, **kwargs):
        """
        Dispatches the request to the appropriate handler method.

        This override currently does not change the behavior of DRF's dispatch.
        It exists as a hook point for future extensions such as:
            - request preprocessing
            - logging
            - tracing
            - auditing
            - metrics
            - debugging
        """

        # Hook point for pre-processing logic (intentionally empty)
        return super().dispatch(request, *args, **kwargs)
