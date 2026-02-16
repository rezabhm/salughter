# api/v1/production/import_product/swagger_decorator.py
"""
Swagger decorators for ImportProduct and ImportProductFromWareHouse APIs.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    StatusActionSwagger,
    FirstStepSwagger, SecondStepSwagger, ThirdStepSwagger,
    FourthStepSwagger, FifthStepSwagger, SixthStepSwagger, SeventhStepSwagger,
    WarehouseStartFinishSwagger,
)
from apps.production.serializers.import_product_serializer import (
    ImportProductSerializer, ImportProductSerializerPOST,
    ImportProductFromWareHouseSerializer, ImportProductFromWareHouseSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# ImportProductByCar CRUD
bulk_post_request_decorator = custom_swagger_generator(serializer_class=ImportProductSerializerPOST, method='bulk_post', many=True)
single_post_request_decorator = custom_swagger_generator(serializer_class=ImportProductSerializerPOST, method='single_post', many=False)
bulk_patch_request_decorator = custom_swagger_generator(serializer_class=ImportProductSerializer, method='bulk_patch', many=True)
single_patch_request_decorator = custom_swagger_generator(serializer_class=ImportProductSerializer, method='single_patch', many=False)
bulk_get_decorator = custom_swagger_generator(serializer_class=ImportProductSerializer, method='bulk_get', many=True)
single_get_decorator = custom_swagger_generator(serializer_class=ImportProductSerializer, method='single_get', many=False)
bulk_delete_request_decorator = custom_swagger_generator(serializer_class=ImportProductSerializer, method='bulk_delete', many=True)
single_delete_request_decorator = custom_swagger_generator(serializer_class=ImportProductSerializer, method='single_delete', many=False)

# ImportProductFromWareHouse CRUD
bulk_post_request_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializerPOST, method='bulk_post', many=True)
single_post_request_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializerPOST, method='single_post', many=False)
bulk_patch_request_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializer, method='bulk_patch', many=True)
single_patch_request_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializer, method='single_patch', many=False)
bulk_get_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializer, method='bulk_get', many=True)
single_get_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializer, method='single_get', many=False)
bulk_delete_request_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializer, method='bulk_delete', many=True)
single_delete_request_from_warehouse_decorator = custom_swagger_generator(serializer_class=ImportProductFromWareHouseSerializer, method='single_delete', many=False)


# Common Status Actions
action_planned_decorator = action_swagger_documentation(
    summaries="Plan import",
    action_name="planned",
    description="Mark import as planned",
    serializer_class=StatusActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_cancel_decorator = action_swagger_documentation(
    summaries="Cancel import",
    action_name="cancel",
    description="Cancel the import operation",
    serializer_class=StatusActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_verify_decorator = action_swagger_documentation(
    summaries="Verify import",
    action_name="verify",
    description="Verify the import by quality control",
    serializer_class=StatusActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

# 7-Step Workflow Actions
action_first_step_decorator = action_swagger_documentation(
    summaries="Step 1: Record entrance",
    action_name="first_step",
    description="Record vehicle entrance time",
    serializer_class=FirstStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_second_step_decorator = action_swagger_documentation(
    summaries="Step 2: Gross weighing",
    action_name="second_step",
    description="Record full weight and cage details",
    serializer_class=SecondStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_third_step_decorator = action_swagger_documentation(
    summaries="Step 3: Start production",
    action_name="third_step",
    description="Mark start of slaughter process",
    serializer_class=ThirdStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_fourth_step_decorator = action_swagger_documentation(
    summaries="Step 4: Finish production",
    action_name="fourth_step",
    description="Mark end of slaughter",
    serializer_class=FourthStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_fifth_step_decorator = action_swagger_documentation(
    summaries="Step 5: Empty weighing & losses",
    action_name="fifth_step",
    description="Record empty weight, transit/production losses, fuel",
    serializer_class=FifthStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_sixth_step_decorator = action_swagger_documentation(
    summaries="Step 6: Record exit",
    action_name="sixth_step",
    description="Record vehicle exit time",
    serializer_class=SixthStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_seventh_step_decorator = action_swagger_documentation(
    summaries="Step 7: Final verification",
    action_name="seventh_step",
    description="Record final slaughtered product count",
    serializer_class=SeventhStepSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

# Warehouse Import Actions
action_planned_from_warehouse_decorator = action_planned_decorator  # Reuse
action_cancel_from_warehouse_decorator = action_cancel_decorator
action_verify_from_warehouse_decorator = action_verify_decorator
action_start_from_warehouse_decorator = action_swagger_documentation(
    summaries="Start warehouse production",
    action_name="start",
    description="Mark start of production from warehouse stock",
    serializer_class=WarehouseStartFinishSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)
action_finish_from_warehouse_decorator = action_swagger_documentation(
    summaries="Finish warehouse production",
    action_name="finish",
    description="Mark completion of production from warehouse",
    serializer_class=WarehouseStartFinishSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)