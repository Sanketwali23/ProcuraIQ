
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from .permissions import role_required
from django.db.models import (
    F,
    Q,
    Sum,
    Count,
    Case,
    When,
    Value,
    IntegerField,
    DecimalField,
    ExpressionWrapper,
)
from django.db.models.functions import TruncMonth

from .models import (
    Supplier,
    Product,
    Inventory,
    PurchaseOrder,
    PurchaseOrderItem,
    InventoryTransaction,
)

from .forms import (
    SupplierForm,
    ProductForm,
    InventoryForm,
    PurchaseOrderForm,
    PurchaseOrderItemFormSet,
)
import csv
from django.http import HttpResponse

# ==========================================
# DASHBOARD
# ==========================================

@login_required
def dashboard(request):

    money_field = DecimalField(
        max_digits=14,
        decimal_places=2
    )

    item_total = ExpressionWrapper(
        F("quantity") * F("unit_cost"),
        output_field=money_field
    )

    # Total purchase order value
    total_spending = (
        PurchaseOrderItem.objects.aggregate(
            total=Sum(item_total)
        )["total"] or 0
    )

    # Current inventory valuation
    inventory_value = (
        Inventory.objects.aggregate(
            total=Sum(
                ExpressionWrapper(
                    F("quantity_on_hand") * F("product__unit_price"),
                    output_field=money_field
                )
            )
        )["total"] or 0
    )

    # Total units currently in stock
    total_stock = (
        Inventory.objects.aggregate(
            total=Sum("quantity_on_hand")
        )["total"] or 0
    )

    # Stock movement totals
    movements = InventoryTransaction.objects.aggregate(
        stock_in=Sum(
            Case(
                When(
                    transaction_type="IN",
                    then=F("quantity")
                ),
                default=Value(0),
                output_field=IntegerField()
            )
        ),
        stock_out=Sum(
            Case(
                When(
                    transaction_type="OUT",
                    then=F("quantity")
                ),
                default=Value(0),
                output_field=IntegerField()
            )
        )
    )

    # Monthly purchase order value
    monthly_data = list(
        PurchaseOrderItem.objects
        .annotate(
            month=TruncMonth("purchase_order__order_date")
        )
        .values("month")
        .annotate(total=Sum(item_total))
        .order_by("month")
    )

    monthly_labels = [
        entry["month"].strftime("%b %Y")
        for entry in monthly_data
        if entry["month"]
    ]

    monthly_values = [
        float(entry["total"] or 0)
        for entry in monthly_data
        if entry["month"]
    ]

    # Top five suppliers by purchase order value
    top_suppliers = (
        PurchaseOrderItem.objects
        .values("purchase_order__supplier__name")
        .annotate(
            total_spend=Sum(item_total)
        )
        .order_by("-total_spend")[:5]
    )

    # Low-stock products
    low_stock_products = (
        Inventory.objects
        .filter(
            quantity_on_hand__lte=F("reorder_level")
        )
        .select_related("product")
        .order_by("quantity_on_hand")[:5]
    )

    # Total low-stock product count
    low_stock_count = Inventory.objects.filter(
        quantity_on_hand__lte=F("reorder_level")
    ).count()

    context = {
        # Existing dashboard metrics
        "total_suppliers": Supplier.objects.count(),
        "total_products": Product.objects.count(),
        "total_orders": PurchaseOrder.objects.count(),

        # Procurement and inventory analytics
        "total_spending": total_spending,
        "inventory_value": inventory_value,
        "total_stock": total_stock,

        # Stock movement
        "stock_in": movements["stock_in"] or 0,
        "stock_out": movements["stock_out"] or 0,

        # Chart data
        "monthly_labels": monthly_labels,
        "monthly_values": monthly_values,

        # Supplier and stock intelligence
        "top_suppliers": top_suppliers,
        "low_stock_products": low_stock_products,
        "low_stock": low_stock_count,

        # Recent purchase orders
        "recent_orders": PurchaseOrder.objects.select_related(
            "supplier"
        ).order_by("-created_at")[:5],
    }

    return render(request, "dashboard.html", context)


# ==========================================
# SUPPLIER MANAGEMENT
# ==========================================

@login_required
def supplier_list(request):

    suppliers = Supplier.objects.all().order_by("-created_at")

    search = request.GET.get("search", "")

    if search:
        suppliers = suppliers.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(contact_person__icontains=search)
        )

    return render(request, "suppliers/list.html", {
        "suppliers": suppliers,
        "search": search,
    })


@login_required
def supplier_add(request):

    if request.method == "POST":
        form = SupplierForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added successfully.")
            return redirect("supplier_list")

    else:
        form = SupplierForm()

    return render(request, "suppliers/form.html", {
        "form": form,
        "title": "Add Supplier",
    })


@login_required
def supplier_edit(request, pk):

    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == "POST":
        form = SupplierForm(request.POST, instance=supplier)

        if form.is_valid():
            form.save()
            messages.success(request, "Supplier updated successfully.")
            return redirect("supplier_list")

    else:
        form = SupplierForm(instance=supplier)

    return render(request, "suppliers/form.html", {
        "form": form,
        "title": "Edit Supplier",
    })


@login_required
def supplier_delete(request, pk):

    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == "POST":
        supplier.delete()
        messages.success(request, "Supplier deleted successfully.")
        return redirect("supplier_list")

    return render(request, "suppliers/delete.html", {
        "supplier": supplier,
    })


# ==========================================
# PRODUCT MANAGEMENT
# ==========================================

@login_required
def product_list(request):

    products = Product.objects.select_related(
        "supplier",
        "inventory"
    ).all().order_by("-created_at")

    search = request.GET.get("search", "").strip()

    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(sku__icontains=search) |
            Q(category__icontains=search) |
            Q(supplier__name__icontains=search)
        )

    return render(request, "products/list.html", {
        "products": products,
        "search": search,
    })


@login_required
def product_add(request):

    if request.method == "POST":
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Product added successfully.")
            return redirect("product_list")

    else:
        form = ProductForm()

    return render(request, "products/form.html", {
        "form": form,
        "title": "Add Product",
    })


@login_required
def product_edit(request, pk):

    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully.")
            return redirect("product_list")

    else:
        form = ProductForm(instance=product)

    return render(request, "products/form.html", {
        "form": form,
        "title": "Edit Product",
    })


@login_required
def product_delete(request, pk):

    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted successfully.")
        return redirect("product_list")

    return render(request, "products/delete.html", {
        "product": product,
    })


# ==========================================
# INVENTORY MANAGEMENT
# ==========================================

@login_required
def inventory_list(request):

    inventory = Inventory.objects.select_related(
        "product",
        "product__supplier"
    ).all().order_by("product__name")

    search = request.GET.get("search", "")

    if search:
        inventory = inventory.filter(
            Q(product__name__icontains=search) |
            Q(product__sku__icontains=search)
        )

    return render(request, "inventory/list.html", {
        "inventory": inventory,
        "search": search,
    })


@login_required
def inventory_add(request):
    """Create an inventory record and audit its opening stock."""
    if request.method == "POST":
        form = InventoryForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                item = form.save()
                opening_quantity = item.quantity_on_hand

                if opening_quantity > 0:
                    InventoryTransaction.objects.create(
                        product=item.product,
                        transaction_type="IN",
                        quantity=opening_quantity,
                        balance_after=opening_quantity,
                        reference="OPENING-STOCK",
                        notes="Opening stock recorded when inventory was created.",
                    )

            messages.success(
                request,
                "Inventory added successfully. Opening stock was recorded in movement history."
            )
            return redirect("inventory_list")
    else:
        form = InventoryForm()

    return render(request, "inventory/form.html", {
        "form": form,
        "title": "Add Inventory",
    })


@login_required
def inventory_edit(request, pk):
    """
    Use the existing inventory_edit URL for controlled stock adjustments.
    Every adjustment requires a positive quantity and a reason, and is audited.
    """
    item = get_object_or_404(
        Inventory.objects.select_related("product"),
        pk=pk
    )

    if request.method == "POST":
        adjustment_type = request.POST.get("adjustment_type", "").strip()
        raw_quantity = request.POST.get("quantity", "").strip()
        reason = request.POST.get("reason", "").strip()
        reference = request.POST.get("reference", "").strip()

        errors = []

        if adjustment_type not in ("IN", "OUT"):
            errors.append("Choose whether stock is being increased or decreased.")

        try:
            quantity = int(raw_quantity)
            if quantity <= 0:
                errors.append("Quantity must be greater than zero.")
        except (TypeError, ValueError):
            quantity = 0
            errors.append("Enter a valid whole-number quantity.")

        if not reason:
            errors.append("A reason is required for every stock adjustment.")

        if len(reason) > 1000:
            errors.append("Reason must be 1,000 characters or fewer.")

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, "inventory/adjust.html", {"item": item})

        with transaction.atomic():
            item = Inventory.objects.select_for_update().select_related(
                "product"
            ).get(pk=pk)

            if adjustment_type == "OUT" and quantity > item.quantity_on_hand:
                messages.error(
                    request,
                    f"Cannot remove {quantity} units. Only {item.quantity_on_hand} units are available."
                )
                return render(request, "inventory/adjust.html", {"item": item})

            if adjustment_type == "IN":
                item.quantity_on_hand += quantity
            else:
                item.quantity_on_hand -= quantity

            item.save(update_fields=["quantity_on_hand", "last_updated"])

            InventoryTransaction.objects.create(
                product=item.product,
                transaction_type=adjustment_type,
                quantity=quantity,
                balance_after=item.quantity_on_hand,
                reference=reference or "MANUAL-ADJUSTMENT",
                notes=reason,
            )

        messages.success(
            request,
            f"Stock {('increased' if adjustment_type == 'IN' else 'decreased')} by "
            f"{quantity} for {item.product.name}. New balance: {item.quantity_on_hand}."
        )
        return redirect("inventory_list")

    return render(request, "inventory/adjust.html", {"item": item})


@login_required
def inventory_delete(request, pk):

    item = get_object_or_404(Inventory, pk=pk)

    if request.method == "POST":
        item.delete()
        messages.success(request, "Inventory deleted successfully.")
        return redirect("inventory_list")

    return render(request, "inventory/delete.html", {
        "item": item,
    })


# ==========================================
# PURCHASE ORDER MANAGEMENT
# ==========================================

@login_required
def purchase_order_list(request):

    orders = PurchaseOrder.objects.select_related(
        "supplier"
    ).prefetch_related(
        "items__product"
    ).order_by("-order_date")

    return render(request, "purchase_orders/list.html", {
        "orders": orders,
    })


# CREATE PURCHASE ORDER WITH ITEMS

@login_required
def purchase_order_add(request):

    order = PurchaseOrder()

    if request.method == "POST":
        form = PurchaseOrderForm(request.POST)

        formset = PurchaseOrderItemFormSet(
            request.POST,
            instance=order
        )

        if form.is_valid() and formset.is_valid():

            with transaction.atomic():
                order = form.save()
                formset.instance = order
                formset.save()

            messages.success(
                request,
                "Purchase order and items created successfully."
            )

            return redirect("purchase_order_list")

    else:
        form = PurchaseOrderForm()
        formset = PurchaseOrderItemFormSet(instance=order)

    return render(request, "purchase_orders/form.html", {
        "form": form,
        "formset": formset,
        "title": "Create Purchase Order",
    })


# EDIT PURCHASE ORDER WITH ITEMS

@login_required
def purchase_order_edit(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)

    # Approval locks the purchase order so the approved bill cannot be changed.
    if order.status != "Pending" or order.items.filter(received_quantity__gt=0).exists():
        messages.error(request, "Only pending purchase orders can be edited.")
        return redirect("purchase_order_list")

    if request.method == "POST":
        form = PurchaseOrderForm(request.POST, instance=order)
        formset = PurchaseOrderItemFormSet(request.POST, instance=order)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            messages.success(request, "Purchase order and items updated successfully.")
            return redirect("purchase_order_list")
    else:
        form = PurchaseOrderForm(instance=order)
        formset = PurchaseOrderItemFormSet(instance=order)

    return render(request, "purchase_orders/form.html", {
        "form": form,
        "formset": formset,
        "title": "Edit Purchase Order",
    })


# ==========================================
# PURCHASE ORDER APPROVAL WORKFLOW
# ==========================================

@login_required
@require_POST
def purchase_order_approve(request, pk):
    with transaction.atomic():
        order = get_object_or_404(PurchaseOrder.objects.select_for_update(), pk=pk)
        if order.status != "Pending":
            messages.error(request, "Only pending purchase orders can be approved.")
        elif not order.items.exists():
            messages.error(request, "Add at least one product before approving this order.")
        else:
            order.status = "Approved"
            order.save(update_fields=["status"])
            messages.success(request, f"Purchase order {order.order_number} approved.")
    return redirect("purchase_order_list")


@login_required
@require_POST
def purchase_order_mark_ordered(request, pk):
    with transaction.atomic():
        order = get_object_or_404(PurchaseOrder.objects.select_for_update(), pk=pk)
        if order.status != "Approved":
            messages.error(request, "Only approved purchase orders can be marked as ordered.")
        else:
            order.status = "Ordered"
            order.save(update_fields=["status"])
            messages.success(request, f"Purchase order {order.order_number} marked as ordered.")
    return redirect("purchase_order_list")


@login_required
@require_POST
def purchase_order_cancel(request, pk):
    with transaction.atomic():
        order = get_object_or_404(PurchaseOrder.objects.select_for_update(), pk=pk)
        has_receipts = order.items.filter(received_quantity__gt=0).exists()
        if order.status not in ("Pending", "Approved", "Ordered") or has_receipts:
            messages.error(request, "This purchase order cannot be cancelled after receiving has started or it is closed.")
        else:
            order.status = "Cancelled"
            order.save(update_fields=["status"])
            messages.success(request, f"Purchase order {order.order_number} cancelled.")
    return redirect("purchase_order_list")


# ==========================================
# RECEIVE PURCHASE ORDER AND UPDATE INVENTORY
# ==========================================

@login_required
def purchase_order_receive(request, pk):
    if request.method == "POST":
        with transaction.atomic():
            order = get_object_or_404(PurchaseOrder.objects.select_for_update(), pk=pk)
            if order.status not in ("Ordered", "Partially Received"):
                messages.error(request, "Only ordered purchase orders can receive stock. Approve and mark the order as ordered first.")
                return redirect("purchase_order_list")

            items = list(order.items.select_related("product").order_by("id"))
            if not items:
                messages.error(request, "This purchase order has no items.")
                return redirect("purchase_order_list")

            received_now = 0
            errors = []
            for item in items:
                raw_value = request.POST.get(f"received_{item.pk}", "0").strip()
                try:
                    quantity = int(raw_value or 0)
                except (TypeError, ValueError):
                    errors.append(f"Enter a valid quantity for {item.product.name}.")
                    continue

                remaining = item.quantity - item.received_quantity
                if quantity < 0 or quantity > remaining:
                    errors.append(f"{item.product.name}: maximum receivable quantity is {remaining}.")
                if quantity:
                    received_now += quantity

            if errors:
                for error in errors:
                    messages.error(request, error)
                return redirect("purchase_order_receive", pk=order.pk)
            if received_now == 0:
                messages.warning(request, "Enter at least one quantity to receive.")
                return redirect("purchase_order_receive", pk=order.pk)

            # Apply only the newly received quantities. Each receipt is audited.
            for item in items:
                quantity = int(request.POST.get(f"received_{item.pk}", "0") or 0)
                if not quantity:
                    continue

                inventory, _ = Inventory.objects.get_or_create(
                    product=item.product,
                    defaults={"quantity_on_hand": 0, "reorder_level": 10},
                )
                inventory = Inventory.objects.select_for_update().get(pk=inventory.pk)
                inventory.quantity_on_hand += quantity
                inventory.save(update_fields=["quantity_on_hand", "last_updated"])

                item.received_quantity += quantity
                item.save(update_fields=["received_quantity"])

                InventoryTransaction.objects.create(
                    product=item.product,
                    transaction_type="IN",
                    quantity=quantity,
                    balance_after=inventory.quantity_on_hand,
                    reference=order.order_number,
                    notes="Partial/full stock receipt against purchase order.",
                    purchase_order=order,
                )

            all_received = not order.items.filter(received_quantity__lt=F("quantity")).exists()
            order.status = "Received" if all_received else "Partially Received"
            order.save(update_fields=["status"])

        messages.success(request, f"Received {received_now} unit(s). Inventory and movement history updated.")
        return redirect("purchase_order_list")

    order = get_object_or_404(
        PurchaseOrder.objects.select_related("supplier").prefetch_related("items__product"),
        pk=pk,
    )
    if order.status not in ("Ordered", "Partially Received"):
        messages.warning(request, "This order must be approved and marked as ordered before receiving stock.")
        return redirect("purchase_order_list")
    items = list(order.items.select_related("product").all())
    for item in items:
        item.remaining_quantity = item.quantity - item.received_quantity
    return render(request, "purchase_orders/receive.html", {"order": order, "items": items})


# ==========================================
# STOCK OUT / PRODUCT DISPATCH
# ==========================================

@login_required
def stock_out(request):

    products = Product.objects.select_related(
        "inventory"
    ).all().order_by("name")

    if request.method == "POST":

        product_id = request.POST.get("product")
        quantity_value = request.POST.get("quantity")
        reference = request.POST.get("reference", "").strip()
        notes = request.POST.get("notes", "").strip()

        try:
            quantity = int(quantity_value)

            if quantity <= 0:
                messages.error(
                    request,
                    "Quantity must be greater than zero."
                )
                return redirect("stock_out")

            with transaction.atomic():

                inventory = Inventory.objects.select_for_update().get(
                    product_id=product_id
                )

                available = inventory.quantity_on_hand

                if quantity > available:
                    messages.error(
                        request,
                        f"Insufficient stock! Only {available} units "
                        f"of {inventory.product.name} are available. "
                        f"You requested {quantity}."
                    )
                    return redirect("stock_out")

                inventory.quantity_on_hand -= quantity

                inventory.save(update_fields=["quantity_on_hand"])

                InventoryTransaction.objects.create(
                    product=inventory.product,
                    transaction_type="OUT",
                    quantity=quantity,
                    balance_after=inventory.quantity_on_hand,
                    reference=reference,
                    notes=notes,
                )

            messages.success(
                request,
                f"{quantity} units of {inventory.product.name} issued "
                f"successfully. Remaining stock: "
                f"{inventory.quantity_on_hand}."
            )

            return redirect("stock_out")

        except (ValueError, TypeError):
            messages.error(
                request,
                "Please select a valid product and enter a valid "
                "positive quantity."
            )

        except Inventory.DoesNotExist:
            messages.error(
                request,
                "No inventory record found for the selected product."
            )

    return render(request, "inventory/stock_out.html", {
        "products": products,
    })


# ==========================================
# PRODUCT STOCK MOVEMENT HISTORY
# ==========================================

@login_required
def product_history(request, pk):

    product = get_object_or_404(Product, pk=pk)

    inventory = Inventory.objects.filter(
        product=product
    ).first()

    transactions = InventoryTransaction.objects.filter(
        product=product
    ).select_related(
        "purchase_order"
    ).order_by("-created_at", "-id")

    total_stock_in = sum(
        t.quantity for t in transactions
        if t.transaction_type == "IN"
    )

    total_stock_out = sum(
        t.quantity for t in transactions
        if t.transaction_type == "OUT"
    )

    return render(request, "products/history.html", {
        "product": product,
        "inventory": inventory,
        "transactions": transactions,
        "total_stock_in": total_stock_in,
        "total_stock_out": total_stock_out,
    })


# ==========================================
# SUPPLIER PERFORMANCE ANALYTICS
# ==========================================

@login_required
def supplier_performance(request):
    """
    Supplier scorecard based on purchase-order value, order status,
    and actual receipt timestamps recorded in InventoryTransaction.
    On-time delivery is calculated only for completed orders with
    an expected delivery date and a recorded receipt transaction.
    """
    money_field = DecimalField(max_digits=14, decimal_places=2)
    line_total = ExpressionWrapper(
        F("purchase_orders__items__quantity") *
        F("purchase_orders__items__unit_cost"),
        output_field=money_field,
    )

    suppliers = Supplier.objects.annotate(
        total_orders=Count("purchase_orders", distinct=True),
        total_spend=Sum(line_total),
        received_orders=Count(
            "purchase_orders",
            filter=Q(purchase_orders__status="Received"),
            distinct=True,
        ),
        open_orders=Count(
            "purchase_orders",
            filter=Q(
                purchase_orders__status__in=[
                    "Pending", "Approved", "Ordered", "Partially Received"
                ]
            ),
            distinct=True,
        ),
    ).order_by("-total_spend", "name")

    # The latest linked stock receipt represents the completion receipt
    # for a fully received purchase order.
    latest_receipt_by_order = {}
    receipt_rows = (
        InventoryTransaction.objects
        .filter(purchase_order__isnull=False)
        .order_by("purchase_order_id", "-created_at")
        .values("purchase_order_id", "created_at")
    )
    for row in receipt_rows:
        latest_receipt_by_order.setdefault(
            row["purchase_order_id"], row["created_at"]
        )

    report_rows = []
    total_spend_all = 0
    total_orders_all = 0
    total_received_all = 0
    total_open_all = 0
    eligible_deliveries = 0
    on_time_deliveries = 0

    for supplier in suppliers:
        supplier_orders = supplier.purchase_orders.all()
        supplier_eligible = 0
        supplier_on_time = 0

        for order in supplier_orders.filter(status="Received"):
            receipt_at = latest_receipt_by_order.get(order.pk)
            if order.expected_delivery and receipt_at:
                supplier_eligible += 1
                if receipt_at.date() <= order.expected_delivery:
                    supplier_on_time += 1

        on_time_rate = (
            round((supplier_on_time / supplier_eligible) * 100, 1)
            if supplier_eligible else None
        )

        spend = supplier.total_spend or 0
        total_spend_all += spend
        total_orders_all += supplier.total_orders
        total_received_all += supplier.received_orders
        total_open_all += supplier.open_orders
        eligible_deliveries += supplier_eligible
        on_time_deliveries += supplier_on_time

        report_rows.append({
            "supplier": supplier,
            "total_orders": supplier.total_orders,
            "total_spend": spend,
            "received_orders": supplier.received_orders,
            "open_orders": supplier.open_orders,
            "on_time_deliveries": supplier_on_time,
            "eligible_deliveries": supplier_eligible,
            "on_time_rate": on_time_rate,
        })

    overall_on_time_rate = (
        round((on_time_deliveries / eligible_deliveries) * 100, 1)
        if eligible_deliveries else None
    )

    context = {
        "supplier_rows": report_rows,
        "supplier_count": Supplier.objects.count(),
        "total_spend_all": total_spend_all,
        "total_orders_all": total_orders_all,
        "total_received_all": total_received_all,
        "total_open_all": total_open_all,
        "overall_on_time_rate": overall_on_time_rate,
        "eligible_deliveries": eligible_deliveries,
        "on_time_deliveries": on_time_deliveries,
    }
    return render(request, "suppliers/performance.html", context)

# ==========================================
# CSV REPORT EXPORTS
# ==========================================

@login_required
def export_inventory_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="inventory_report.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow([
        "Product", "SKU", "Category", "Supplier",
        "Quantity On Hand", "Reorder Level", "Stock Status",
        "Unit Price", "Inventory Value", "Last Updated"
    ])

    inventory_items = Inventory.objects.select_related(
        "product", "product__supplier"
    ).order_by("product__name")

    for item in inventory_items:
        product = item.product
        writer.writerow([
            product.name,
            product.sku,
            product.category,
            product.supplier.name,
            item.quantity_on_hand,
            item.reorder_level,
            "Low Stock" if item.is_low_stock else "Normal",
            product.unit_price,
            item.quantity_on_hand * product.unit_price,
            item.last_updated.strftime("%Y-%m-%d %H:%M")
                if item.last_updated else "",
        ])

    return response


@login_required
def export_purchase_orders_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="purchase_orders_report.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow([
        "Order Number", "Supplier", "Order Date",
        "Expected Delivery", "Status", "Product",
        "Ordered Quantity", "Received Quantity",
        "Unit Cost", "Line Total"
    ])

    items = PurchaseOrderItem.objects.select_related(
        "purchase_order", "purchase_order__supplier", "product"
    ).order_by("purchase_order__order_date")

    for item in items:
        writer.writerow([
            item.purchase_order.order_number,
            item.purchase_order.supplier.name,
            item.purchase_order.order_date,
            item.purchase_order.expected_delivery or "",
            item.purchase_order.status,
            item.product.name,
            item.quantity,
            item.received_quantity,
            item.unit_cost,
            item.total_price,
        ])

    return response


@login_required
def export_supplier_performance_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="supplier_performance.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow([
        "Supplier", "Email", "Total Orders",
        "Purchase Value", "Received Orders", "Open Orders"
    ])

    suppliers = Supplier.objects.prefetch_related(
        "purchase_orders__items"
    ).order_by("name")

    for supplier in suppliers:
        orders = list(supplier.purchase_orders.all())

        purchase_value = sum(
            (
                item.quantity * item.unit_cost
                for order in orders
                for item in order.items.all()
            ),
            0
        )

        received = sum(1 for order in orders if order.status == "Received")
        open_orders = sum(
            1 for order in orders
            if order.status in (
                "Pending", "Approved", "Ordered", "Partially Received"
            )
        )

        writer.writerow([
            supplier.name,
            supplier.email,
            len(orders),
            purchase_value,
            received,
            open_orders,
        ])

    return response


@login_required
def export_stock_movements_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="stock_movements.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow([
        "Date", "Product", "SKU", "Transaction Type",
        "Quantity", "Balance After", "Reference",
        "Purchase Order", "Notes"
    ])

    movements = InventoryTransaction.objects.select_related(
        "product", "purchase_order"
    ).order_by("-created_at")

    for movement in movements:
        writer.writerow([
            movement.created_at.strftime("%Y-%m-%d %H:%M"),
            movement.product.name,
            movement.product.sku,
            movement.get_transaction_type_display(),
            movement.quantity,
            movement.balance_after,
            movement.reference,
            movement.purchase_order.order_number
                if movement.purchase_order else "",
            movement.notes,
        ])

    return response


# ==========================================
# ROLE-BASED ACCESS CONTROL
# ==========================================

# Dashboard: all roles
dashboard = role_required(
    "Administrator",
    "Procurement Manager",
    "Inventory Staff",
    "Viewer",
)(dashboard)


# Supplier management
supplier_list = role_required(
    "Administrator", "Procurement Manager", "Viewer"
)(supplier_list)

supplier_add = role_required(
    "Administrator", "Procurement Manager"
)(supplier_add)

supplier_edit = role_required(
    "Administrator", "Procurement Manager"
)(supplier_edit)

supplier_delete = role_required(
    "Administrator", "Procurement Manager"
)(supplier_delete)

supplier_performance = role_required(
    "Administrator", "Procurement Manager", "Viewer"
)(supplier_performance)


# Product management
product_list = role_required(
    "Administrator", "Procurement Manager",
    "Inventory Staff", "Viewer"
)(product_list)

product_add = role_required(
    "Administrator", "Procurement Manager"
)(product_add)

product_edit = role_required(
    "Administrator", "Procurement Manager"
)(product_edit)

product_delete = role_required(
    "Administrator", "Procurement Manager"
)(product_delete)


# Inventory management
inventory_list = role_required(
    "Administrator", "Procurement Manager", "Inventory Staff", "Viewer"
)(inventory_list)

inventory_add = role_required(
    "Administrator", "Inventory Staff"
)(inventory_add)

inventory_edit = role_required(
    "Administrator", "Inventory Staff"
)(inventory_edit)

inventory_delete = role_required(
    "Administrator", "Inventory Staff"
)(inventory_delete)

stock_out = role_required(
    "Administrator", "Inventory Staff"
)(stock_out)


# Purchase orders
purchase_order_list = role_required(
    "Administrator", "Procurement Manager",
    "Inventory Staff", "Viewer"
)(purchase_order_list)

purchase_order_add = role_required(
    "Administrator", "Procurement Manager"
)(purchase_order_add)

purchase_order_edit = role_required(
    "Administrator", "Procurement Manager"
)(purchase_order_edit)

purchase_order_approve = role_required(
    "Administrator", "Procurement Manager"
)(purchase_order_approve)

purchase_order_mark_ordered = role_required(
    "Administrator", "Procurement Manager"
)(purchase_order_mark_ordered)

purchase_order_cancel = role_required(
    "Administrator", "Procurement Manager"
)(purchase_order_cancel)

purchase_order_receive = role_required(
    "Administrator", "Inventory Staff"
)(purchase_order_receive)


# Product history
product_history = role_required(
    "Administrator", "Procurement Manager",
    "Inventory Staff", "Viewer"
)(product_history)


# CSV exports
export_inventory_csv = role_required(
    "Administrator", "Inventory Staff",
    "Procurement Manager", "Viewer"
)(export_inventory_csv)

export_purchase_orders_csv = role_required(
    "Administrator", "Procurement Manager", "Viewer"
)(export_purchase_orders_csv)

export_supplier_performance_csv = role_required(
    "Administrator", "Procurement Manager", "Viewer"
)(export_supplier_performance_csv)

export_stock_movements_csv = role_required(
    "Administrator", "Inventory Staff", "Viewer"
)(export_stock_movements_csv)