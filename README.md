# 🏢 ProcuraIQ

**Procurement & Inventory Intelligence Platform** built with Python, Django and Microsoft SQL Server.

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.14-blue?logo=python" />
  <img src="https://img.shields.io/badge/Django-6.1-green?logo=django" />
  <img src="https://img.shields.io/badge/Database-Microsoft%20SQL%20Server-red?logo=microsoftsqlserver" />
  <img src="https://img.shields.io/badge/Tests-12%20Passed-brightgreen" />
</p>

ProcuraIQ helps businesses manage suppliers, products, purchase orders and inventory in one place—with traceable stock movements and supplier performance reporting.

## 📸 Application Preview

<!-- Add screenshot: screenshots/01-dashboard.png.png -->
![ProcuraIQ Dashboard](screenshots/01-dashboard.png.png)

## ✨ Key Features

- **Supplier & Product Management** — CRUD operations, supplier-product relationships and unique SKU tracking.
- **Purchase Order Workflow** — Create, approve, order, partially receive and complete purchase orders.
- **Inventory Control** — Track stock levels, reorder thresholds, stock-in and stock-out movements.
- **Partial Receiving** — Update inventory only for newly received quantities and track outstanding quantities.
- **Stock Movement History** — Maintain an audit trail with movement type, quantity, balance, reason and timestamp.
- **Supplier Analytics** — Track procurement value, order counts and eligible on-time delivery performance.
- **CSV Reports** — Export inventory, purchase orders, supplier performance and stock movements.
- **Role-Based Access** — Administrator, Procurement Manager, Inventory Staff and Viewer permissions.

## 🖥️ More Screenshots

| Purchase Orders | Inventory |
|---|---|
| ![Purchase Orders](screenshots/02-purchase-orders.png.png) | ![Inventory](screenshots/03-inventory.png.png) |

| Product History | Supplier Performance |
|---|---|
| ![Product History](screenshots/04-product-history.png.png) | ![Supplier Performance](screenshots/05-supplier-performance.png.png) |

## 🔄 How It Works

```text
Supplier & Product Setup
          ↓
Create Purchase Order
          ↓
Approve and Place Order
          ↓
Receive Goods (Full / Partial)
          ↓
Update Inventory
          ↓
Record Stock Transaction
          ↓
Monitor Performance & Export Reports
```

## 🗄️ Database Design

Built on **Microsoft SQL Server** with Django ORM.

Core models:
- `Supplier`
- `Product`
- `Inventory`
- `PurchaseOrder`
- `PurchaseOrderItem`
- `InventoryTransaction`

Uses relational relationships, constraints, migrations and transactional stock updates to maintain data integrity.

## 🧪 Testing

**12 automated Django tests passed** in the latest recorded test run.

Coverage includes role-based access, stock-out validation, prevention of negative inventory, partial/full order receiving and inventory transaction creation.

Run tests:

```bash
python manage.py test procurement
```

## 🛠️ Tech Stack

| Area | Technologies |
|---|---|
| Backend | Python, Django |
| Database | Microsoft SQL Server, mssql-django, pyodbc |
| Frontend | HTML, CSS, Bootstrap, Django Templates |
| Engineering | Django ORM, RBAC, atomic transactions, row-level locking |
| Reporting & Testing | CSV exports, Django Test Framework |
| Tools | Git, GitHub, VS Code |

## 🚀 Run Locally

```bash
git clone https://github.com/Sanketwali23/ProcuraIQ.git
cd ProcuraIQ
python -m venv venv
```

Activate the environment, then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver
```

Configure your local SQL Server connection and set `DJANGO_SECRET_KEY` in the environment before running. Never commit credentials or secret keys.

## 🎯 Skills Demonstrated

Python • Django • SQL • Microsoft SQL Server • Database Design • Django ORM • CRUD • Business Logic • Inventory Management • Procurement Workflow • RBAC • Transaction Management • Data Integrity • KPI Reporting • CSV Export • Unit Testing • Git

## 👨‍💻 Author

**Sanket Wali** · Computer Science & Engineering

[GitHub](https://github.com/Sanketwali23) · [LinkedIn](https://www.linkedin.com/in/sanketwali/)

---
<p align="center"><b>ProcuraIQ — Bringing control and traceability to procurement and inventory operations.</b></p>
