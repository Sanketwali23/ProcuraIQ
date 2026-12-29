
from django import forms
from django.forms import inlineformset_factory

from .models import (
    Supplier,
    Product,
    Inventory,
    PurchaseOrder,
    PurchaseOrderItem,
)


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = [
            "name",
            "contact_person",
            "email",
            "phone",
            "address",
        ]

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "contact_person": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3
            }),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name",
            "sku",
            "category",
            "supplier",
            "unit_price",
        ]

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "sku": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.TextInput(attrs={"class": "form-control"}),
            "supplier": forms.Select(attrs={"class": "form-select"}),
            "unit_price": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01"
            }),
        }


class InventoryForm(forms.ModelForm):
    class Meta:
        model = Inventory
        fields = [
            "product",
            "quantity_on_hand",
            "reorder_level",
        ]

        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity_on_hand": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0"
            }),
            "reorder_level": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0"
            }),
        }


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = [
            "order_number",
            "supplier",
            "order_date",
            "expected_delivery",
        ]

        widgets = {
            "order_number": forms.TextInput(attrs={
                "class": "form-control"
            }),
            "supplier": forms.Select(attrs={
                "class": "form-select"
            }),
            "order_date": forms.DateInput(attrs={
                "type": "date",
                "class": "form-control"
            }),
            "expected_delivery": forms.DateInput(attrs={
                "type": "date",
                "class": "form-control"
            }),
            "status": forms.Select(attrs={
                "class": "form-select"
            }),
        }


PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder,
    PurchaseOrderItem,
    fields=[
        "product",
        "quantity",
        "unit_cost",
    ],
    extra=1,
    can_delete=True,
    widgets={
        "product": forms.Select(attrs={
            "class": "form-select"
        }),
        "quantity": forms.NumberInput(attrs={
            "class": "form-control",
            "min": "1"
        }),
        "unit_cost": forms.NumberInput(attrs={
            "class": "form-control",
            "min": "0",
            "step": "0.01"
        }),
    }
)
