
from django.contrib import admin
from .models import (
    Supplier,
    Product,
    Inventory,
    PurchaseOrder,
    PurchaseOrderItem,
)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "contact_person", "email", "phone")
    search_fields = ("name", "email")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "sku", "category", "supplier", "unit_price")
    search_fields = ("name", "sku")
    list_filter = ("category",)


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ("product", "quantity_on_hand", "reorder_level")
    list_filter = ("reorder_level",)


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "supplier",
        "order_date",
        "status",
    )
    list_filter = ("status", "order_date")
    search_fields = ("order_number", "supplier__name")
    inlines = [PurchaseOrderItemInline]
