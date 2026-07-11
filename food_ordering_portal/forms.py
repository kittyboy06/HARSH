from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, FloatField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, NumberRange, Optional
from models import User, Menu

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message="Username is required."),
        Length(min=3, max=50, message="Username must be between 3 and 50 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email address is required."),
        Email(message="Invalid email address format.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required."),
        Length(min=6, message="Password must be at least 6 characters long.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username is already taken. Please choose another one.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email is already registered. Please choose another one.')

class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(message="Email address is required."),
        Email(message="Invalid email address format.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')

class MenuItemForm(FlaskForm):
    food_name = StringField('Food Name', validators=[
        DataRequired(message="Food name is required."),
        Length(max=100, message="Food name cannot exceed 100 characters.")
    ])
    category = SelectField('Category', choices=[
        ('Pizzas', 'Pizzas'),
        ('Burgers', 'Burgers'),
        ('Beverages', 'Beverages'),
        ('Desserts', 'Desserts'),
        ('Sides', 'Sides'),
        ('Main Course', 'Main Course')
    ], validators=[DataRequired(message="Please select a category.")])
    
    price = FloatField('Price ($)', validators=[
        DataRequired(message="Price is required."),
        NumberRange(min=0.01, message="Price must be greater than zero.")
    ])
    description = TextAreaField('Description', validators=[
        Length(max=500, message="Description cannot exceed 500 characters.")
    ])
    image = FileField('Food Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Only image files (jpg, jpeg, png, gif) are allowed!')
    ])
    available = BooleanField('Available', default=True)
    submit = SubmitField('Save Item')

class SearchOrderForm(FlaskForm):
    query = StringField('Search', validators=[Optional()])
    status = SelectField('Status Filter', choices=[
        ('All', 'All Statuses'),
        ('Pending', 'Pending'),
        ('Preparing', 'Preparing'),
        ('Ready', 'Ready'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled')
    ], default='All')
    submit = SubmitField('Search')
