
from datetime import date

from django.contrib.auth.models import User, Group
from django.test import TestCase
from django.urls import reverse

from .models import (
    Supplier,
    Product,
    Inventory,
    PurchaseOrder,
    PurchaseOrderItem,
    InventoryTransaction,
)


class ProcuraIQTestCase(TestCase):

    def setUp(self):
        # Create roles
        self.admin_group = Group.objects.create(name="Administrator")
        self.manager_group = Group.objects.create(name="Procurement Manager")
        self.staff_group = Group.objects.create(name="Inventory Staff")
        self.viewer_group = Group.objects.create(name="Viewer")

        # Create users
        self.admin = User.objects.create_user(
            username="test_admin",
            password="test123"
        )
        self.admin.groups.add(self.admin_group)

        self.manager = User.objects.create_user(
            username="test_manager",
            password="test123"
        )
        self.manager.groups.add(self.manager_group)

        self.staff = User.objects.create_user(
            username="test_staff",
            password="test123"
        )
        self.staff.groups.add(self.staff_group)

        self.viewer = User.objects.create_user(
            username="test_viewer",
            password="test123"
        )
        self.viewer.groups.add(self.viewer_group)

        # Create supplier
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            contact_person="Test Contact",
            email="supplier@test.com",
            phone="9876543210",
            address="Bengaluru"
        )

        # Create product
        self.product = Product.objects.create(
            name="Test Laptop",
            sku="TEST001",
            category="Electronics",
            supplier=self.supplier,
            unit_price="50000.00"
        )

        # Create inventory
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity_on_hand=20,
            reorder_level=5
        )

        # Create purchase order
        self.order = PurchaseOrder.objects.create(
            order_number="PO-TEST-001",
            supplier=self.supplier,
            order_date=date.today(),
            expected_delivery=date.today(),
            status="Ordered"
        )

        self.order_item = PurchaseOrderItem.objects.create(
            purchase_order=self.order,
            product=self.product,
            quantity=10,
            received_quantity=0,
            unit_cost="45000.00"
        )

    # ----------------------------------
    # AUTHENTICATION AND ROLE TESTS
    # ----------------------------------

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 302)

    def test_viewer_can_access_dashboard(self):
        self.client.force_login(self.viewer)

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)

    def test_viewer_cannot_add_supplier(self):
        self.client.force_login(self.viewer)

        response = self.client.get(reverse("supplier_add"))

        self.assertEqual(response.status_code, 403)

    def test_manager_can_view_inventory(self):
        self.client.force_login(self.manager)

        response = self.client.get(reverse("inventory_list"))

        self.assertEqual(response.status_code, 200)

    def test_manager_cannot_adjust_inventory(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse("inventory_edit", args=[self.inventory.pk])
        )

        self.assertEqual(response.status_code, 403)

    def test_inventory_staff_can_access_stock_out(self):
        self.client.force_login(self.staff)

        response = self.client.get(reverse("stock_out"))

        self.assertEqual(response.status_code, 200)

    # ----------------------------------
    # STOCK MOVEMENT TESTS
    # ----------------------------------

    def test_stock_out_updates_inventory(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("stock_out"),
            {
                "product": self.product.pk,
                "quantity": 5,
                "reference": "TEST-OUT",
                "notes": "Automated test"
            }
        )

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity_on_hand, 15)

        movement = InventoryTransaction.objects.get(
            reference="TEST-OUT"
        )

        self.assertEqual(movement.transaction_type, "OUT")
        self.assertEqual(movement.quantity, 5)
        self.assertEqual(movement.balance_after, 15)

    def test_stock_out_prevents_negative_inventory(self):
        self.client.force_login(self.staff)

        self.client.post(
            reverse("stock_out"),
            {
                "product": self.product.pk,
                "quantity": 25,
                "reference": "TEST-INVALID",
                "notes": "Insufficient stock test"
            }
        )

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity_on_hand, 20)

        self.assertFalse(
            InventoryTransaction.objects.filter(
                reference="TEST-INVALID"
            ).exists()
        )

    # ----------------------------------
    # PARTIAL PURCHASE ORDER RECEIVING
    # ----------------------------------

    def test_partial_purchase_order_receiving(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("purchase_order_receive", args=[self.order.pk]),
            {
                f"received_{self.order_item.pk}": 4
            }
        )

        self.inventory.refresh_from_db()
        self.order.refresh_from_db()
        self.order_item.refresh_from_db()

        self.assertEqual(self.inventory.quantity_on_hand, 24)
        self.assertEqual(self.order_item.received_quantity, 4)
        self.assertEqual(self.order.status, "Partially Received")

        movement = InventoryTransaction.objects.get(
            purchase_order=self.order
        )

        self.assertEqual(movement.quantity, 4)
        self.assertEqual(movement.transaction_type, "IN")
        self.assertEqual(movement.balance_after, 24)

    def test_remaining_purchase_order_quantity_can_be_received(self):
        self.order_item.received_quantity = 4
        self.order_item.save()

        self.order.status = "Partially Received"
        self.order.save()

        self.client.force_login(self.staff)

        self.client.post(
            reverse("purchase_order_receive", args=[self.order.pk]),
            {
                f"received_{self.order_item.pk}": 6
            }
        )

        self.inventory.refresh_from_db()
        self.order.refresh_from_db()
        self.order_item.refresh_from_db()

        self.assertEqual(self.inventory.quantity_on_hand, 26)
        self.assertEqual(self.order_item.received_quantity, 10)
        self.assertEqual(self.order.status, "Received")

    def test_viewer_cannot_receive_purchase_order(self):
        self.client.force_login(self.viewer)

        response = self.client.post(
            reverse("purchase_order_receive", args=[self.order.pk]),
            {
                f"received_{self.order_item.pk}": 4
            }
        )

        self.assertEqual(response.status_code, 403)

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity_on_hand, 20)

    # ----------------------------------
    # INVENTORY TRANSACTION MODEL TEST
    # ----------------------------------

    def test_inventory_transaction_creation(self):
        movement = InventoryTransaction.objects.create(
            product=self.product,
            transaction_type="IN",
            quantity=10,
            balance_after=30,
            reference="TEST-IN",
            notes="Opening stock test"
        )

        self.assertEqual(movement.product, self.product)
        self.assertEqual(movement.quantity, 10)
        self.assertEqual(movement.balance_after, 30)
