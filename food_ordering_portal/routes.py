import csv
import random
import string
import os
from datetime import datetime, timedelta
from io import StringIO
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app, Response
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
from models import db, User, Menu, Order, OrderItem
from forms import MenuItemForm, SearchOrderForm

routes = Blueprint('routes', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def generate_order_id():
    timestamp = datetime.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"ORD-{timestamp}-{random_str}"

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@routes.route('/')
def index():
    # Fetch a few available items to display on landing page
    featured_items = Menu.query.filter_by(available=True).limit(6).all()
    return render_template('index.html', featured_items=featured_items)

@routes.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        # Admin statistics
        total_menu_items = Menu.query.count()
        total_orders = Order.query.count()
        pending_orders = Order.query.filter_by(status='Pending').count()
        completed_orders = Order.query.filter_by(status='Delivered').count()
        preparing_orders = Order.query.filter_by(status='Preparing').count()
        ready_orders = Order.query.filter_by(status='Ready').count()
        cancelled_orders = Order.query.filter_by(status='Cancelled').count()
        
        # Calculate revenue of completed/delivered/preparing/ready orders
        delivered_sales = db.session.query(db.func.sum(Order.total_amount))\
            .filter(Order.status == 'Delivered').scalar() or 0.0
            
        recent_orders = Order.query.order_by(Order.order_date.desc()).limit(5).all()
        
        # Chart 1: Order Status counts for PIE chart
        status_chart_labels = ['Pending', 'Preparing', 'Ready', 'Delivered', 'Cancelled']
        status_chart_data = [pending_orders, preparing_orders, ready_orders, completed_orders, cancelled_orders]
        
        # Chart 2: Sales by Category
        sales_by_category = db.session.query(Menu.category, db.func.sum(OrderItem.subtotal))\
            .join(OrderItem, Menu.id == OrderItem.menu_id)\
            .join(Order, OrderItem.order_id == Order.id)\
            .filter(Order.status != 'Cancelled')\
            .group_by(Menu.category).all()
            
        category_chart_labels = [item[0] for item in sales_by_category]
        category_chart_data = [item[1] for item in sales_by_category]
        
        # Chart 3: Order counts last 7 days
        today = datetime.utcnow()
        dates_list = [(today - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(6, -1, -1)]
        order_trends_data = []
        for date_str in dates_list:
            start_d = datetime.strptime(date_str, '%Y-%m-%d')
            end_d = start_d + timedelta(days=1)
            count = Order.query.filter(Order.order_date >= start_d, Order.order_date < end_d).count()
            order_trends_data.append(count)
            
        return render_template(
            'dashboard.html',
            total_menu_items=total_menu_items,
            total_orders=total_orders,
            pending_orders=pending_orders,
            completed_orders=completed_orders,
            recent_orders=recent_orders,
            revenue=delivered_sales,
            status_chart_labels=status_chart_labels,
            status_chart_data=status_chart_data,
            category_chart_labels=category_chart_labels,
            category_chart_data=category_chart_data,
            dates_list=dates_list,
            order_trends_data=order_trends_data
        )
    else:
        # Customer statistics
        total_orders = Order.query.filter_by(user_id=current_user.id).count()
        pending_orders = Order.query.filter_by(user_id=current_user.id, status='Pending').count()
        completed_orders = Order.query.filter_by(user_id=current_user.id, status='Delivered').count()
        recent_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.order_date.desc()).limit(5).all()
        
        return render_template(
            'dashboard.html',
            total_orders=total_orders,
            pending_orders=pending_orders,
            completed_orders=completed_orders,
            recent_orders=recent_orders
        )

@routes.route('/menu')
def menu():
    category_filter = request.args.get('category', 'All')
    search_query = request.args.get('search', '')
    
    query = Menu.query.filter_by(available=True)
    
    if category_filter != 'All':
        query = query.filter_by(category=category_filter)
        
    if search_query:
        query = query.filter(Menu.food_name.like(f'%{search_query}%') | Menu.description.like(f'%{search_query}%'))
        
    menu_items = query.all()
    categories = ['All', 'Pizzas', 'Burgers', 'Beverages', 'Desserts', 'Sides', 'Main Course']
    
    return render_template(
        'menu.html',
        menu_items=menu_items,
        categories=categories,
        selected_category=category_filter,
        search_query=search_query
    )

@routes.route('/place_order', methods=['GET', 'POST'])
@login_required
def place_order():
    if current_user.role == 'admin':
        flash('Admins cannot place customer orders. Log in as a customer.', 'warning')
        return redirect(url_for('routes.dashboard'))
        
    if request.method == 'POST':
        menu_items = Menu.query.filter_by(available=True).all()
        order_items_to_create = []
        total_amount = 0.0
        
        for item in menu_items:
            qty_field = f'quantity_{item.id}'
            qty_val = request.form.get(qty_field, '0')
            try:
                quantity = int(qty_val)
            except ValueError:
                quantity = 0
                
            if quantity > 0:
                subtotal = item.price * quantity
                total_amount += subtotal
                order_items_to_create.append((item.id, quantity, subtotal))
                
        if not order_items_to_create:
            flash('Please select at least one item with a valid quantity.', 'danger')
            return redirect(url_for('routes.place_order'))
            
        # Create Order
        order_id = generate_order_id()
        new_order = Order(
            order_id=order_id,
            user_id=current_user.id,
            total_amount=total_amount,
            status='Pending'
        )
        
        try:
            db.session.add(new_order)
            db.session.flush() # Flushes order to generate id for foreign keys
            
            for menu_id, quantity, subtotal in order_items_to_create:
                order_item = OrderItem(
                    order_id=new_order.id,
                    menu_id=menu_id,
                    quantity=quantity,
                    subtotal=subtotal
                )
                db.session.add(order_item)
                
            db.session.commit()
            flash(f'Order placed successfully! Order ID: {order_id}', 'success')
            return redirect(url_for('routes.order_detail', order_id=order_id))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')
            return redirect(url_for('routes.place_order'))
            
    menu_items = Menu.query.filter_by(available=True).all()
    return render_template('place_order.html', menu_items=menu_items)

@routes.route('/orders/history')
@login_required
def order_history():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    if current_user.role == 'admin':
        # Admin sees all orders
        orders_pagination = Order.query.order_by(Order.order_date.desc()).paginate(page=page, per_page=per_page, error_out=False)
    else:
        # Customer sees their own orders
        orders_pagination = Order.query.filter_by(user_id=current_user.id).order_by(Order.order_date.desc()).paginate(page=page, per_page=per_page, error_out=False)
        
    return render_template('order_history.html', orders=orders_pagination.items, pagination=orders_pagination)

@routes.route('/orders/<order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.filter_by(order_id=order_id).first_or_404()
    
    # Restrict customers from viewing other users' orders
    if current_user.role != 'admin' and order.user_id != current_user.id:
        abort(403)
        
    # GST calculation: e.g., 18% of total_amount
    gst_percentage = 18.0
    gst_amount = round(order.total_amount * (gst_percentage / 100), 2)
    grand_total = round(order.total_amount + gst_amount, 2)
    
    return render_template('invoice.html', order=order, gst_amount=gst_amount, gst_percentage=gst_percentage, grand_total=grand_total)

@routes.route('/orders/<order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    order = Order.query.filter_by(order_id=order_id).first_or_404()
    
    # Customers can only cancel their own orders, Admins can cancel any
    if current_user.role != 'admin' and order.user_id != current_user.id:
        abort(403)
        
    if order.status != 'Pending':
        flash('Only Pending orders can be cancelled.', 'warning')
        return redirect(request.referrer or url_for('routes.dashboard'))
        
    order.status = 'Cancelled'
    try:
        db.session.commit()
        flash('Order cancelled successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred. Could not cancel order.', 'danger')
        
    return redirect(request.referrer or url_for('routes.dashboard'))

@routes.route('/orders/search', methods=['GET', 'POST'])
@login_required
def search_order():
    form = SearchOrderForm()
    orders = []
    has_searched = False
    
    # Read query params for GET requests (for pagination or deep links)
    search_query = request.args.get('query', '')
    status_filter = request.args.get('status', 'All')
    date_filter = request.args.get('date', '')
    
    if request.method == 'POST' and form.validate_on_submit():
        search_query = form.query.data or ''
        status_filter = form.status.data or 'All'
        has_searched = True
    elif request.args:
        form.query.data = search_query
        form.status.data = status_filter
        has_searched = True

    if has_searched:
        # Base query depends on role
        if current_user.role == 'admin':
            q = Order.query.join(User, Order.user_id == User.id)
        else:
            q = Order.query.filter(Order.user_id == current_user.id)
            
        # Filter by status
        if status_filter != 'All':
            q = q.filter(Order.status == status_filter)
            
        # Filter by search string
        if search_query:
            if current_user.role == 'admin':
                q = q.filter(
                    Order.order_id.like(f'%{search_query}%') | 
                    User.username.like(f'%{search_query}%') |
                    User.email.like(f'%{search_query}%')
                )
            else:
                q = q.filter(Order.order_id.like(f'%{search_query}%'))
                
        # Filter by date if valid
        if date_filter:
            try:
                target_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
                q = q.filter(db.func.date(Order.order_date) == target_date)
            except ValueError:
                pass
                
        orders = q.order_by(Order.order_date.desc()).all()
        
    return render_template('search_order.html', form=form, orders=orders, has_searched=has_searched, date_filter=date_filter)

# ==================== ADMIN PORTALS ====================

@routes.route('/admin/menu')
@login_required
@admin_required
def admin_menu():
    menu_items = Menu.query.all()
    return render_template('admin.html', active_tab='menu', menu_items=menu_items)

@routes.route('/admin/menu/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_menu_item():
    form = MenuItemForm()
    if form.validate_on_submit():
        image_file = form.image.data
        filename = 'default_food.jpg'
        
        # Check if food name is duplicate
        existing = Menu.query.filter_by(food_name=form.food_name.data).first()
        if existing:
            form.food_name.errors.append("A menu item with this name already exists.")
            return render_template('add_menu.html', form=form)
            
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            # Add timestamp to prevent overwrite duplicates
            filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
            # Ensure upload folder exists
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            image_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            
        new_item = Menu(
            food_name=form.food_name.data,
            category=form.category.data,
            price=form.price.data,
            description=form.description.data,
            image=filename,
            available=form.available.data
        )
        
        try:
            db.session.add(new_item)
            db.session.commit()
            flash(f'Menu item "{new_item.food_name}" added successfully!', 'success')
            return redirect(url_for('routes.admin_menu'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')
            
    return render_template('add_menu.html', form=form)

@routes.route('/admin/menu/edit/<int:item_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_menu_item(item_id):
    item = Menu.query.get_or_404(item_id)
    form = MenuItemForm(obj=item)
    
    if form.validate_on_submit():
        # Check if name changed and is duplicate
        if form.food_name.data != item.food_name:
            existing = Menu.query.filter_by(food_name=form.food_name.data).first()
            if existing:
                form.food_name.errors.append("A menu item with this name already exists.")
                return render_template('edit_menu.html', form=form, item=item)
                
        image_file = form.image.data
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            image_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            # Delete old image if it's not the default image
            if item.image and item.image != 'default_food.jpg':
                old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], item.image)
                if os.path.exists(old_path):
                    try:
                        os.remove(old_path)
                    except OSError:
                        pass
            item.image = filename
            
        item.food_name = form.food_name.data
        item.category = form.category.data
        item.price = form.price.data
        item.description = form.description.data
        item.available = form.available.data
        
        try:
            db.session.commit()
            flash(f'Menu item "{item.food_name}" updated successfully!', 'success')
            return redirect(url_for('routes.admin_menu'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')
            
    return render_template('edit_menu.html', form=form, item=item)

@routes.route('/admin/menu/delete/<int:item_id>', methods=['POST'])
@login_required
@admin_required
def delete_menu_item(item_id):
    item = Menu.query.get_or_404(item_id)
    # Check if there are orders referencing it
    has_orders = OrderItem.query.filter_by(menu_id=item_id).first()
    if has_orders:
        # Mark as unavailable instead of delete to preserve order history
        item.available = False
        db.session.commit()
        flash(f'Item "{item.food_name}" has existing orders and cannot be deleted. It has been marked as Unavailable instead.', 'warning')
    else:
        # Delete image file if not default
        if item.image and item.image != 'default_food.jpg':
            img_path = os.path.join(current_app.config['UPLOAD_FOLDER'], item.image)
            if os.path.exists(img_path):
                try:
                    os.remove(img_path)
                except OSError:
                    pass
        db.session.delete(item)
        db.session.commit()
        flash(f'Menu item "{item.food_name}" deleted successfully.', 'success')
        
    return redirect(url_for('routes.admin_menu'))

@routes.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    orders = Order.query.order_by(Order.order_date.desc()).all()
    return render_template('admin.html', active_tab='orders', orders=orders)

@routes.route('/admin/orders/<int:order_db_id>/status', methods=['POST'])
@login_required
@admin_required
def update_order_status(order_db_id):
    order = Order.query.get_or_404(order_db_id)
    new_status = request.form.get('status')
    
    if new_status not in ['Pending', 'Preparing', 'Ready', 'Delivered', 'Cancelled']:
        flash('Invalid status value.', 'danger')
        return redirect(url_for('routes.admin_orders'))
        
    order.status = new_status
    try:
        db.session.commit()
        flash(f'Order {order.order_id} status updated to "{new_status}"!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred: {str(e)}', 'danger')
        
    return redirect(request.referrer or url_for('routes.admin_orders'))

@routes.route('/admin/orders/<int:order_db_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_order(order_db_id):
    order = Order.query.get_or_404(order_db_id)
    try:
        db.session.delete(order)
        db.session.commit()
        flash(f'Order {order.order_id} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Could not delete order. Database error occurred.', 'danger')
        
    return redirect(url_for('routes.admin_orders'))

@routes.route('/admin/users')
@login_required
@admin_required
def admin_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin.html', active_tab='users', users=users)

@routes.route('/admin/orders/export')
@login_required
@admin_required
def export_orders_csv():
    # Fetch all orders
    orders = Order.query.order_by(Order.order_date.desc()).all()
    
    # Create CSV in-memory
    si = StringIO()
    cw = csv.writer(si)
    
    # Write header
    cw.writerow(['ID', 'Order ID', 'Customer Name', 'Email', 'Total Amount', 'Status', 'Date'])
    
    # Write details
    for order in orders:
        cw.writerow([
            order.id,
            order.order_id,
            order.customer.username,
            order.customer.email,
            f"${order.total_amount:.2f}",
            order.status,
            order.order_date.strftime('%Y-%m-%d %H:%M:%S')
        ])
        
    response = Response(si.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=orders_export.csv'
    return response
