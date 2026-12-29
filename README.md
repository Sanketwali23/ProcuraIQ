# 🏢 ProcuraIQ — Procurement & Inventory Intelligence Platform

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white" />
  <img src="https://img.shields.io/badge/Microsoft_SQL_Server-Database-CC2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white" />
  <img src="https://img.shields.io/badge/HTML5-CSS3-Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white" />
  <img src="https://img.shields.io/badge/Testing-12_Passing_Tests-success?style=for-the-badge" />
</p>

<p align="center">
  <b>An end-to-end procurement and inventory management application built to streamline purchasing operations, inventory control, supplier management, and operational analytics.</b>
</p>

<p align="center">
  <a href="https://github.com/Sanketwali23/ProcuraIQ">GitHub Repository</a>
</p>

---

## 📌 1. Project Overview

**ProcuraIQ** is a full-stack Procurement and Inventory Intelligence Platform developed using Python, Django, and Microsoft SQL Server.

The application centralizes essential business procurement operations, allowing organizations to manage suppliers, products, purchase orders, inventory levels, stock movements, and supplier performance through a unified interface.

Traditional procurement workflows often involve disconnected spreadsheets, manual stock updates, inconsistent purchase records, and limited visibility into supplier performance.

ProcuraIQ addresses these operational challenges through structured database modelling, automated business workflows, controlled inventory updates, audit trails, and reporting capabilities.

The platform is designed around a core principle:

**Every purchase, delivery, and inventory movement should be traceable, validated, and reflected accurately in the system.**

### 🎯 Project Objectives

- Develop a centralized procurement and inventory management solution.
- Design a relational database using Microsoft SQL Server.
- Implement end-to-end purchase order lifecycle management.
- Support partial and complete purchase order receiving.
- Maintain accurate stock quantities through controlled transactions.
- Implement role-based authentication and authorization.
- Build supplier performance and inventory analytics.
- Generate downloadable operational reports.
- Apply automated testing to validate critical business rules.

---

## 🖥️ 2. Application Dashboard

The dashboard provides a centralized overview of procurement and inventory operations.

It brings important business indicators together, helping users understand purchasing activity, inventory position, supplier contributions, and stock requirements.

### Dashboard Capabilities

- Total procurement value.
- Purchase order overview.
- Inventory valuation.
- Total products and suppliers.
- Low-stock monitoring.
- Stock-in and stock-out summaries.
- Monthly purchasing trends.
- Top supplier insights.
- Operational KPI tracking.

### 📸 Dashboard Screenshot

**[SCREENSHOT 01 — MAIN DASHBOARD]**

*Insert the screenshot of your ProcuraIQ home dashboard here.*

`Suggested filename: 01-dashboard.png`

---

## ⚙️ 3. Core Features & Functional Modules

### 3.1 Supplier Management

The supplier management module maintains centralized supplier information.

**Implemented functionality:**
- Add, view, update, and delete supplier records.
- Maintain supplier name and contact information.
- Store email, phone number, and address.
- Associate suppliers with products and purchase orders.
- Search and manage supplier records.

**Technical concepts demonstrated:**
- Django ModelForms.
- CRUD operations.
- Foreign-key relationships.
- Form validation.
- Database constraints.

### 📸 Supplier Management Screenshot

**[SCREENSHOT 02 — SUPPLIER LIST]**

*Insert the supplier management page showing supplier records and available actions.*

`Suggested filename: 02-suppliers.png`

### 3.2 Product Management

The product module manages the product catalogue and its relationship with suppliers.

**Implemented functionality:**
- Create and manage product records.
- Maintain unique SKU identifiers.
- Store product categories and unit prices.
- Associate products with suppliers.
- View individual product information.
- Access product-specific inventory movement history.

**Technical concepts demonstrated:**
- Relational database modelling.
- One-to-many relationships.
- Unique constraints.
- Django ORM.
- Data validation.

### 📸 Product Management Screenshot

**[SCREENSHOT 03 — PRODUCT CATALOGUE]**

*Insert the product listing page showing SKU, product, supplier, category, and pricing information.*

`Suggested filename: 03-products.png`

### 3.3 Inventory Management

The inventory module tracks current stock levels and helps identify products that require replenishment.

**Implemented functionality:**
- Maintain quantity on hand.
- Configure reorder-level thresholds.
- Identify low-stock products.
- Update inventory through controlled operations.
- Track inventory changes.
- Maintain stock balance information.

**Technical concepts demonstrated:**
- One-to-one database relationships.
- Conditional business logic.
- Inventory threshold calculations.
- Database persistence.
- Data integrity enforcement.

### 📸 Inventory Management Screenshot

**[SCREENSHOT 04 — INVENTORY OVERVIEW]**

*Insert the inventory page showing product quantities, reorder levels, and stock status.*

`Suggested filename: 04-inventory.png`

### 3.4 Purchase Order Management

The purchase order module manages the purchasing lifecycle from order creation to delivery.

Each purchase order contains supplier information, order dates, expected delivery details, status, and associated product line items.

**Implemented functionality:**
- Create purchase orders.
- Add multiple product line items.
- Maintain ordered quantities and unit costs.
- Calculate line-item totals.
- Approve or cancel purchase orders.
- Mark approved orders as ordered.
- Track order status.
- Receive purchased goods.

**Purchase Order Lifecycle**

`Pending → Approved → Ordered → Partially Received → Received`

Cancelled orders are handled through a separate cancellation state.

**Technical concepts demonstrated:**
- Workflow management.
- State transitions.
- Parent-child database relationships.
- Business-rule validation.
- Django ORM.
- Server-side processing.

### 📸 Purchase Order Screenshot

**[SCREENSHOT 05 — PURCHASE ORDER LIST]**

*Insert the purchase order listing page showing order numbers, suppliers, dates, amounts, and statuses.*

`Suggested filename: 05-purchase-orders.png`

**[SCREENSHOT 06 — PURCHASE ORDER CREATION]**

*Insert the purchase order creation page showing supplier selection, order details, and product line items.*

`Suggested filename: 06-create-purchase-order.png`

### 3.5 Partial Purchase Order Receiving

One of the important business workflows implemented in ProcuraIQ is partial purchase order receiving.

In real procurement operations, suppliers may deliver only part of an order initially. The application therefore tracks ordered quantities separately from received quantities.

**Example:**

| Metric | Quantity |
|---|---:|
| Ordered quantity | 100 |
| Previously received | 40 |
| Newly received | 30 |
| Total received | 70 |
| Remaining quantity | 30 |

**Business logic:**

- Only newly received quantities are added to inventory.
- Previously received quantities are not counted again.
- The order remains partially received until all ordered quantities are received.
- The order status changes to Received when the full quantity has arrived.
- Each receipt creates an inventory transaction record.

**Technical concepts demonstrated:**
- Incremental inventory updates.
- Transaction processing.
- Quantity reconciliation.
- State management.
- Data consistency.

### 📸 Receiving Workflow Screenshot

**[SCREENSHOT 07 — PARTIAL ORDER RECEIVING]**

*Insert the receiving screen showing ordered quantity, previously received quantity, and quantity being received.*

`Suggested filename: 07-partial-receiving.png`

### 3.6 Inventory Adjustment & Stock-Out Management

ProcuraIQ supports controlled manual stock movements in addition to purchase order receipts.

**Implemented functionality:**
- Record incoming stock adjustments.
- Record outgoing stock adjustments.
- Require a reason for manual adjustments.
- Support optional reference information.
- Prevent stock from becoming negative.
- Update inventory balances.
- Automatically create inventory transaction records.

**Technical concepts demonstrated:**
- Input validation.
- Atomic database operations.
- Row-level locking.
- Business-rule enforcement.
- Audit logging.

### 📸 Inventory Adjustment Screenshots

**[SCREENSHOT 08 — STOCK ADJUSTMENT]**

*Insert the stock adjustment form showing movement type, quantity, reason, and reference.*

`Suggested filename: 08-stock-adjustment.png`

**[SCREENSHOT 09 — STOCK-OUT]**

*Insert the stock-out form showing the outgoing quantity and required reason.*

`Suggested filename: 09-stock-out.png`

### 3.7 Inventory Transaction Audit Trail

Every stock movement is recorded to maintain a traceable inventory history.

The transaction record includes:

- Product reference.
- Transaction type: IN or OUT.
- Transaction quantity.
- Balance after the movement.
- Reference information.
- Notes and reason.
- Associated purchase order, when applicable.
- Transaction timestamp.

This provides visibility into how inventory balances change over time.

### 📸 Transaction History Screenshot

**[SCREENSHOT 10 — INVENTORY TRANSACTION HISTORY]**

*Insert the stock movement history showing IN/OUT transactions and resulting balances.*

`Suggested filename: 10-stock-transactions.png`

### 3.8 Product History

The product history module provides a product-specific view of inventory movements.

It helps users understand when stock was added, when stock was removed, and how the current balance evolved.

**Technical concepts demonstrated:**
- Related-object queries.
- Transaction history retrieval.
- Chronological record presentation.
- Inventory auditability.

### 📸 Product History Screenshot

**[SCREENSHOT 11 — PRODUCT MOVEMENT HISTORY]**

*Insert an individual product's history page showing stock-in and stock-out records.*

`Suggested filename: 11-product-history.png`

### 3.9 Supplier Performance Analytics

ProcuraIQ includes supplier performance reporting to provide visibility into procurement activity and delivery performance.

**Implemented metrics:**
- Total purchase value by supplier.
- Number of purchase orders.
- Received purchase orders.
- Open purchase orders.
- On-time delivery rate.
- Eligible delivery count.
- On-time delivery count.

The on-time delivery rate is calculated from completed deliveries with the necessary expected-delivery and actual receipt information. Insufficient data is treated as unavailable rather than being presented as a misleading performance percentage.

**Technical concepts demonstrated:**
- ORM aggregation.
- Conditional calculations.
- KPI development.
- Business performance analysis.
- Data-driven reporting.

### 📸 Supplier Analytics Screenshot

**[SCREENSHOT 12 — SUPPLIER PERFORMANCE ANALYTICS]**

*Insert the supplier performance page showing procurement value, order counts, and delivery performance.*

`Suggested filename: 12-supplier-performance.png`

### 3.10 CSV Reporting & Data Export

The platform supports downloadable CSV reports for operational analysis and external reporting.

**Available exports:**
- Inventory report.
- Purchase order report.
- Supplier performance report.
- Stock movement report.

**Technical concepts demonstrated:**
- Python CSV processing.
- Django HTTP responses.
- Structured data extraction.
- Report generation.
- Operational data reporting.

### 📸 CSV Export Screenshot

**[SCREENSHOT 13 — REPORT EXPORTS]**

*Insert a screenshot showing the available export actions or a downloaded CSV opened in Excel.*

`Suggested filename: 13-csv-exports.png`

### 3.11 Authentication & Role-Based Access Control

ProcuraIQ implements authentication and role-based authorization to separate responsibilities across application users.

**Supported roles:**

| Role | Responsibility |
|---|---|
| Administrator | Administrative and system-level access |
| Procurement Manager | Supplier, product, and purchase order operations |
| Inventory Staff | Inventory operations and stock management |
| Viewer | Read-only access to permitted application pages |

Access is controlled through Django authentication, role/group membership, and permission checks.

**Technical concepts demonstrated:**
- Authentication.
- Authorization.
- Role-Based Access Control (RBAC).
- Django groups and permissions.
- Custom permission decorators.
- Template-level access handling.

### 📸 Security Screenshots

**[SCREENSHOT 14 — LOGIN PAGE]**

*Insert the application login screen.*

`Suggested filename: 14-login.png`

**[SCREENSHOT 15 — ROLE-BASED ACCESS]**

*Insert a screenshot showing the application interface with the user's role displayed, or a permitted-versus-restricted action.*

`Suggested filename: 15-role-access.png`

---

## 🗄️ 4. Database Architecture & Data Modelling

ProcuraIQ uses Microsoft SQL Server as its primary relational database.

The database schema is implemented through Django models and managed using Django migrations.

### Core Database Entities

| Model | Description |
|---|---|
| Supplier | Supplier master records |
| Product | Product catalogue and supplier association |
| Inventory | Current stock quantity and reorder level |
| PurchaseOrder | Purchase order header and lifecycle status |
| PurchaseOrderItem | Product-level order details and receiving quantities |
| InventoryTransaction | Auditable stock movement records |

### Entity Relationships

- One Supplier can be associated with multiple Products.
- One Supplier can have multiple Purchase Orders.
- One Product has one Inventory record.
- One Purchase Order contains multiple Purchase Order Items.
- One Product can appear in multiple Purchase Order Items.
- One Product can have multiple Inventory Transactions.
- An Inventory Transaction can optionally reference a Purchase Order.

### Data Integrity & Database Design

The implementation uses:

- Primary keys and foreign keys.
- Unique constraints for important identifiers.
- One-to-one and one-to-many relationships.
- Decimal fields for monetary values.
- Quantity validation.
- Protected supplier references where deletion could affect linked records.
- Database migrations for schema evolution.

### 📸 Database Screenshot

**[SCREENSHOT 16 — SQL SERVER DATABASE TABLES]**

*Insert an SSMS screenshot showing the ProcuraIQ database and its core tables.*

`Suggested filename: 16-sql-server-schema.png`

---

## 🔄 5. How ProcuraIQ Works — End-to-End Workflow

The platform connects purchasing activity with inventory updates through a structured business process.

1. **Supplier Setup:** Add suppliers and maintain their information.
2. **Product Registration:** Create products and associate them with suppliers.
3. **Inventory Configuration:** Set opening stock and reorder thresholds.
4. **Purchase Order Creation:** Select a supplier and add product line items.
5. **Approval:** Move the purchase order through its approval workflow.
6. **Order Dispatch:** Mark approved purchase orders as ordered.
7. **Goods Receiving:** Record actual quantities received, including partial deliveries.
8. **Inventory Update:** Increase stock only by the newly received quantity.
9. **Audit Recording:** Create an inventory transaction for each stock movement.
10. **Performance Analysis:** Review supplier delivery performance and purchasing activity.
11. **Reporting:** Export operational records into CSV files.

### Business Workflow Diagram

\`\`\`text
Supplier Management
        |
        v
Product Registration
        |
        v
Inventory Configuration
        |
        v
Purchase Order Creation
        |
        v
Approval Workflow
        |
        v
Order Placement
        |
        v
Goods Receiving
        |
        +------ Partial Delivery
        |              |
        |              v
        |       Update Received Quantity
        |              |
        |              v
        |       Await Remaining Goods
        |
        v
Update Inventory Balance
        |
        v
Create Inventory Transaction
        |
        v
Supplier Analytics & CSV Reports
\`\`\`

---

## 🧠 6. Technical Implementation & Engineering Concepts

This project demonstrates practical application of several software engineering and data management concepts.

| Engineering Concept | Implementation |
|---|---|
| CRUD Development | Supplier, product, inventory, and purchase order management |
| ORM | Django ORM for querying and updating relational data |
| Relational Modelling | ForeignKey, OneToOneField, and related models |
| State Management | Purchase order status transitions |
| Atomic Transactions | Protecting stock-changing operations |
| Concurrency Control | Row-level locking during relevant inventory updates |
| Data Validation | Form and model-level business validation |
| Audit Trail | InventoryTransaction records |
| RBAC | Group-based user roles and permission checks |
| KPI Calculation | Supplier performance and inventory metrics |
| CSV Generation | Downloadable operational reports |
| Automated Testing | Django test cases for critical workflows |

### Why Transaction Safety Matters

Inventory is a business-critical value. If two operations update the same stock record, or if a transaction fails halfway through, the stored balance must remain consistent.

ProcuraIQ uses atomic database operations and row-level locking in relevant stock-changing workflows to reduce the risk of inconsistent updates.

The application also checks stock availability before outgoing movements, preventing negative inventory balances.

---

## 🧪 7. Testing & Validation

The application includes an automated Django test suite.

**Latest recorded test result:**

- Total tests: 12
- Passed: 12
- Failed: 0

Test coverage includes:

- Authentication and role-based access.
- Inventory stock-out operations.
- Prevention of negative inventory.
- Partial purchase order receiving.
- Full purchase order receiving.
- Inventory transaction creation during receiving.

Run the tests:

\`\`\`bash
python manage.py test procurement
\`\`\`

> Test results above reflect the test run completed during development. Run the command again after making further changes.

---

## 🛠️ 8. Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| Database | Microsoft SQL Server |
| Database Integration | mssql-django, pyodbc |
| ORM | Django ORM |
| Frontend | HTML5, CSS3, Bootstrap |
| Templating | Django Template Language |
| Reporting | Python CSV |
| Testing | Django Test Framework |
| Version Control | Git and GitHub |
| Development Environment | Visual Studio Code |

---

## 📂 9. Project Structure

\`\`\`text
ProcuraIQ/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── procurement/
│   ├── management/
│   │   └── commands/
│   │       └── setup_roles.py
│   ├── migrations/
│   ├── templatetags/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── permissions.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── static/
│   └── css/
│       └── style.css
│
├── templates/
│   ├── inventory/
│   ├── products/
│   ├── purchase_orders/
│   ├── registration/
│   ├── suppliers/
│   └── dashboard.html
│
├── manage.py
├── requirements.txt
└── README.md
\`\`\`

---

## 🚀 10. Installation & Setup

### Prerequisites

- Python installed.
- Microsoft SQL Server installed and running.
- ODBC Driver 18 for SQL Server.
- Git installed.
- A SQL Server database named \`ProcuraIQ\`.

### Step 1 — Clone the Repository

\`\`\`bash
git clone https://github.com/Sanketwali23/ProcuraIQ.git
cd ProcuraIQ
\`\`\`

### Step 2 — Create and Activate Virtual Environment

\`\`\`powershell
python -m venv venv
venv\\Scripts\\activate
\`\`\`

### Step 3 — Install Dependencies

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### Step 4 — Configure Environment Variables

Set a secure Django secret key:

\`\`\`powershell
$env:DJANGO_SECRET_KEY="your-generated-secret-key"
\`\`\`

Configure the SQL Server connection in \`config/settings.py\` for your local environment. Do not commit database credentials or secret keys.

### Step 5 — Apply Migrations

\`\`\`bash
python manage.py migrate
\`\`\`

### Step 6 — Configure Roles

\`\`\`bash
python manage.py setup_roles
\`\`\`

### Step 7 — Create Administrator Account

\`\`\`bash
python manage.py createsuperuser
\`\`\`

### Step 8 — Start the Application

\`\`\`bash
python manage.py runserver
\`\`\`

Open the application at:

\`http://127.0.0.1:8000/\`

---

## 💼 11. Skills Demonstrated & Resume-Relevant Keywords

ProcuraIQ provides practical evidence of the following skills:

**Programming & Backend Development**
- Python
- Django Framework
- Django ORM
- Backend Development
- CRUD Operations
- Business Logic Implementation
- Server-Side Validation

**Database & SQL**
- Microsoft SQL Server
- SQL
- Relational Database Management Systems (RDBMS)
- Database Design
- Database Normalization Concepts
- Primary Keys and Foreign Keys
- Database Migrations
- Data Integrity
- Querying and Aggregation

**Software Engineering**
- Model-View-Template (MVT) Architecture
- REST-independent server-rendered web application development
- Authentication and Authorization
- Role-Based Access Control (RBAC)
- Atomic Transactions
- Concurrency Control
- Row-Level Locking
- Workflow Automation
- Audit Trail Implementation
- Error Handling

**Data Analytics & Reporting**
- KPI Development
- Supplier Performance Analysis
- Inventory Analytics
- Procurement Reporting
- Business Process Analysis
- CSV Data Export
- Operational Reporting
- Data Aggregation

**Frontend Development**
- HTML5
- CSS3
- Bootstrap
- Responsive Web Design
- Django Templates

**Testing & Tools**
- Unit Testing
- Django Test Framework
- Git
- GitHub
- Visual Studio Code
- Debugging

---

## 🔮 12. Future Enhancements

Potential next steps for the platform include:

- Advanced demand forecasting and inventory optimization.
- Automated low-stock email notifications.
- Purchase approval notifications.
- Advanced analytics dashboards.
- REST API integration.
- Cloud deployment and production monitoring.
- More comprehensive audit and reporting capabilities.

---

## 👨‍💻 13. Author

**Sanket Wali**

Computer Science & Engineering | Python | SQL | Django | Data Analytics

- GitHub: [Sanketwali23](https://github.com/Sanketwali23)
- LinkedIn: [Sanket Wali](https://www.linkedin.com/in/sanketwali/)

---

<p align="center">
  <b>ProcuraIQ — Bringing Intelligence, Control, and Traceability to Procurement & Inventory Operations.</b>
</p>
`;

const r=await tools.mcp__GitHub__create_file({repository_full_name:"Sanketwali23/ProcuraIQ",path:"README.md",content,message:"Add comprehensive ProcuraIQ project README"});
text(r);
