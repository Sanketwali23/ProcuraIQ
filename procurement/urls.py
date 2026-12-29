from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path("", views.dashboard, name="dashboard"),

    # Suppliers
    path("suppliers/", views.supplier_list, name="supplier_list"),
    path("suppliers/add/", views.supplier_add, name="supplier_add"),
    path("suppliers/edit/<int:pk>/", views.supplier_edit, name="supplier_edit"),
    path("suppliers/delete/<int:pk>/", views.supplier_delete, name="supplier_delete"),
    path("suppliers/performance/", views.supplier_performance, name="supplier_performance"),

    # Products
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_add, name="product_add"),
    path("products/edit/<int:pk>/", views.product_edit, name="product_edit"),
    path("products/delete/<int:pk>/", views.product_delete, name="product_delete"),

    # Inventory
    path("inventory/", views.inventory_list, name="inventory_list"),
    path("inventory/add/", views.inventory_add, name="inventory_add"),
    path("inventory/edit/<int:pk>/", views.inventory_edit, name="inventory_edit"),
    path("inventory/delete/<int:pk>/", views.inventory_delete, name="inventory_delete"),

    # Purchase orders and workflow
    path("purchase-orders/", views.purchase_order_list, name="purchase_order_list"),
    path("purchase-orders/add/", views.purchase_order_add, name="purchase_order_add"),
    path("purchase-orders/edit/<int:pk>/", views.purchase_order_edit, name="purchase_order_edit"),
    path("purchase-orders/<int:pk>/receive/", views.purchase_order_receive, name="purchase_order_receive"),
    path("purchase-orders/<int:pk>/approve/", views.purchase_order_approve, name="purchase_order_approve"),
    path("purchase-orders/<int:pk>/mark-ordered/", views.purchase_order_mark_ordered, name="purchase_order_mark_ordered"),
    path("purchase-orders/<int:pk>/cancel/", views.purchase_order_cancel, name="purchase_order_cancel"),

    # Stock movement and product history
    path("inventory/stock-out/", views.stock_out, name="stock_out"),
    path("products/<int:pk>/history/", views.product_history, name="product_history"),
    
        # CSV Report Exports
    path("exports/inventory/", views.export_inventory_csv, name="export_inventory_csv"),
    path("exports/purchase-orders/", views.export_purchase_orders_csv, name="export_purchase_orders_csv"),
    path("exports/suppliers/", views.export_supplier_performance_csv, name="export_supplier_performance_csv"),
    path("exports/stock-movements/", views.export_stock_movements_csv, name="export_stock_movements_csv"),
]
