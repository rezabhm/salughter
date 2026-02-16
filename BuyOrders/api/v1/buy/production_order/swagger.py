from apps.buy.documents import ProductionOrder
from apps.core.documents import CheckStatus
from utils.CustomSerializer.custom_serializer import CustomSerializer


class VerifiedActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ['status', 'description']


class ReceivedActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ['status', 'description']


class FinishedActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ['status', 'description']


class DoneActionSwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['status', 'description', 'weight', 'quality', 'price']


class CancelledActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ['status', 'description']


class ChangeCarSwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['car']


class ChangeOrderInformationSwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['order_information']


class ChangeRequiredSwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['required_weight', 'required_number']


class ChangeWeightSwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['weight']


class ChangeQualitySwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['quality']


class ChangePriceSwagger(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['price']