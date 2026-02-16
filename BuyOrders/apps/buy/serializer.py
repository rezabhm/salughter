# apps/buy/serializer.py
from apps.buy.documents import ProductionOrder
from utils.CustomSerializer.custom_serializer import CustomSerializer


class ProductionOrderSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = '__all__'


class ProductionOrderSerializerPOST(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['car', 'order_information', 'required_weight', 'required_number']


class StatusActionSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['status', 'description']


class DoneActionSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['status', 'description', 'weight', 'quality', 'price']


# New serializers for additional actions
class ChangeCarSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['car']


class ChangeOrderInformationSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['order_information']


class ChangeRequiredSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['required_weight', 'required_number']


class ChangeWeightSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['weight']


class ChangeQualitySerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['quality']


class ChangePriceSerializer(CustomSerializer):
    class Meta:
        model = ProductionOrder
        fields = ['price']