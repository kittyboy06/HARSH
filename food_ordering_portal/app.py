import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import Config
from models import db, User, Menu

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize Extensions
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
        
    # Register Blueprints
    from auth import auth as auth_blueprint
    from routes import routes as routes_blueprint
    
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(routes_blueprint)
    
    # Custom Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404
        
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('500.html'), 500
        
    # Database Initialization & Seeding
    with app.app_context():
        # Ensure instances path exists
        os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)
        db.create_all()
        
        # Seed users if empty
        if not User.query.filter_by(role='admin').first():
            admin_user = User(username='admin', email='admin@cafeteria.com', role='admin')
            admin_user.set_password('AdminPass123!')
            db.session.add(admin_user)
            
        if not User.query.filter_by(role='customer').first():
            customer_user = User(username='customer', email='customer@cafeteria.com', role='customer')
            customer_user.set_password('CustomerPass123!')
            db.session.add(customer_user)
            
        # Seed menu items if empty
        if Menu.query.count() == 0:
            sample_dishes = [
                # Pizzas
                Menu(
                    food_name='Margherita Pizza',
                    category='Pizzas',
                    price=12.99,
                    description='Classic sourdough pizza topped with rich tomato sauce, fresh mozzarella, fresh basil leaves, and a drizzle of olive oil.',
                    image='default_food.jpg',
                    available=True
                ),
                Menu(
                    food_name='Pepperoni Feast',
                    category='Pizzas',
                    price=14.99,
                    description='Loaded with premium pepperoni slices, bubbly mozzarella, and our signature herbed tomato sauce.',
                    image='default_food.jpg',
                    available=True
                ),
                # Burgers
                Menu(
                    food_name='Classic Cheeseburger',
                    category='Burgers',
                    price=8.99,
                    description='Juicy flame-grilled beef patty with melted cheddar cheese, crisp lettuce, ripe tomato slices, pickles, and our special house sauce on a brioche bun.',
                    image='default_food.jpg',
                    available=True
                ),
                Menu(
                    food_name='Spicy Chicken Zinger',
                    category='Burgers',
                    price=9.49,
                    description='Crispy golden fried chicken breast fillets coated in spicy seasoning, lettuce, and cool ranch dressing on a sesame seed bun.',
                    image='default_food.jpg',
                    available=True
                ),
                # Beverages
                Menu(
                    food_name='Iced Vanilla Latte',
                    category='Beverages',
                    price=4.49,
                    description='Double shot of espresso, chilled milk, and premium sweet vanilla syrup, served over crystal clear ice.',
                    image='default_food.jpg',
                    available=True
                ),
                Menu(
                    food_name='Mango Passionfruit Smoothie',
                    category='Beverages',
                    price=5.49,
                    description='Refreshing blend of sweet fresh mangoes, passionfruit syrup, creamy yogurt, and crushed ice.',
                    image='default_food.jpg',
                    available=True
                ),
                # Desserts
                Menu(
                    food_name='Chocolate Lava Cake',
                    category='Desserts',
                    price=6.99,
                    description='Decadent warm chocolate cake featuring a perfectly gooey, molten liquid chocolate core. Served warm.',
                    image='default_food.jpg',
                    available=True
                ),
                Menu(
                    food_name='New York Cheesecake',
                    category='Desserts',
                    price=7.49,
                    description='Rich, dense, and creamy classic New York-style baked cheesecake served on a sweet graham cracker crust with strawberry compote.',
                    image='default_food.jpg',
                    available=True
                ),
                # Sides
                Menu(
                    food_name='Crispy French Fries',
                    category='Sides',
                    price=3.99,
                    description='Thick-cut golden potato wedges lightly salted and served crispy with a side of classic tomato ketchup.',
                    image='default_food.jpg',
                    available=True
                )
            ]
            for dish in sample_dishes:
                db.session.add(dish)
                
        db.session.commit()
        
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='127.0.0.1', port=5000)
