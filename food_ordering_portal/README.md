# Food Ordering Portal (Cafeteria Hub)

A complete, responsive, and professional Cafeteria Food Ordering Portal built using Python Flask, SQLite, SQLAlchemy ORM, and Bootstrap 5. It features dual role-based access (Customers and Admins), interactive graphs via Chart.js, real-time cart pricing, print-ready invoices, and exportable CSV reports.

## Key Features

1. **User Authentication**: Register, login, and logout routines with secure password hashing (Werkzeug) and session persistence.
2. **Interactive Dashboard**:
   - **Customers**: Quick view of active orders and total history with direct shortcut action buttons.
   - **Admins**: Dynamic visualizations via Chart.js (order status ratio, sales by food categories, weekly order volumes), key count indicators, and recent operations.
3. **Menu Management (CRUD)**: Admins can add, edit, and delete food items, manage availability switches, and upload dish images.
4. **Interactive Shopping Cart**: Customers can select multiple quantities with immediate subtotal and grand total updates powered by JavaScript.
5. **Billing and Invoices**: Generates clean, print-optimized PDF/paper invoices automatically, with calculated GST (18%) tax brackets and total bills.
6. **Order History and Search**: Paginated records, searchable by Order ID, Customer, Date, or Status filters.
7. **CSV Exporting**: Admins can export order history instantly into spreadsheet CSV format.
8. **Dark Mode Toggle**: Fluid dark mode toggle that caches user preferences across page updates.
9. **Custom Error Templates**: Branded 404 and 500 error pages.

## Technologies Used

* **Backend**: Python 3, Flask, SQLAlchemy ORM (SQLite DB), Flask-Login, Flask-WTF (WTForms validation)
* **Frontend**: HTML5, CSS3 (Variables, print layout, transitions), JavaScript (live cart calculation, theme settings)
* **Design & Utilities**: Bootstrap 5, FontAwesome 6 icons, Chart.js, Unsplash assets

## Installation and Setup

Follow these steps to run the application locally:

### 1. Clone the repository / Copy files
Navigate to the directory containing the project:
```bash
cd food_ordering_portal
```

### 2. Set up virtual environment (Recommended)
Create and activate a python virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
Install required python packages listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Run the Application
Start the Flask development server:
```bash
python app.py
```

The application will run on [http://127.0.0.1:5000/](http://127.0.0.1:5000/). The SQLite database file (`instance/database.db`) will be automatically initialized and pre-seeded with sample food items on the first run.

## Test Credentials

To ease local testing, the application seeds the following default users:

### Admin Credentials
* **Email**: `admin@cafeteria.com`
* **Password**: `AdminPass123!`
* **Capabilities**: Access the admin panel, manage menu (CRUD), modify order statuses (Pending $\rightarrow$ Preparing $\rightarrow$ Ready $\rightarrow$ Delivered), delete records, check user lists, and export reports.

### Customer Credentials
* **Email**: `customer@cafeteria.com`
* **Password**: `CustomerPass123!`
* **Capabilities**: Browse items, place orders, cancel pending requests, view order history, search orders, and view/print invoices.
