from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from app.forms import RegisterForm, LoginForm, ForgotPasswordForm, ResetPasswordForm
from itsdangerous import SignatureExpired, BadSignature
from app.models import User, Task
from flask_mail import Message
from app import db, mail
import re


def is_strong_password(password):
    pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
    return re.match(pattern, password)


auth = Blueprint('auth', __name__)
@auth.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if request.method == 'POST':
        username = request.form['username']

        password = request.form['password']
        email = request.form['email']

        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()

        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return redirect(url_for('auth.register'))
        
        existing_email = User.query.filter_by(email=email).first()

        if existing_email:
            flash('Email is already registered. Please use a different email.', 'error')
            return redirect(url_for('auth.register'))
        

        # Check if password is strong
        if not is_strong_password(password):
            flash('Password must be at least 8 characters long and include an uppercase letter, lowercase letter, number, and special character.', 'error')
            return redirect(url_for('auth.register'))

        hashed_password = generate_password_hash(password)
        user = User(username=username, email=email, password=hashed_password)

        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')

        redirect(url_for('auth.register')) 
    
    return render_template('register.html', form=form)


@auth.route('/login', methods=['GET', 'POST'])
def login():

    form = LoginForm()

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        useremail = User.query.filter_by(username=username).first()

        if useremail == None:
            useremail = User.query.filter_by(email=username).first()

        # check_password_hash(user.password, password)
        if useremail and check_password_hash(useremail.password, password):
            session['user_id'] = useremail.id
            session['user_name'] = useremail.username

            flash('Login successful!', 'success')
            return redirect(url_for('todo.dashboard'))
        
        else:
            print('invalid')
            flash('Invalid username or password.', 'error')

            return redirect(url_for('auth.login'))
        
    return render_template('login.html', form=form)


@auth.route('/forget', methods=['GET', 'POST'])
def forget_password():
    form = ForgotPasswordForm()
    if request.method == 'POST':
        email = request.form['email']
        user = User.query.filter_by(email=email).first()

        if user:

            token = current_app.serializer.dumps(email, salt='email-reset')
            link = url_for('auth.reset_password', token=token, _external=True)

            msg = Message('Password Reset Request', sender='rimshayawar2016@gmail.com', recipients=[email])
            msg.body = f'Click the link to reset your password: {link}'
            mail.send(msg)

            flash('Reset link sent to your email.', 'info')

            return redirect(url_for('auth.forget_password'))
        
        else:
            flash('Email not found.', 'error')
            return redirect(url_for('auth.forget_password'))

    return render_template('forget.html', form=form)


@auth.route('/reset/<token>', methods=['GET', 'POST'])
def reset_password(token):
    form = ResetPasswordForm()
    try:
        email = current_app.serializer.loads(token, salt='email-reset', max_age=3600)  # Link valid for 1 hour

    except (SignatureExpired, BadSignature):
        flash('The reset link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.forget_password'))

    if request.method == 'POST':
        new_password = request.form['new_password']
        user = User.query.filter_by(email=email).first() #ORM
        print(user)

        if user:
            user.password = generate_password_hash(new_password)
            db.session.commit()
            flash('Your password has been updated!', 'success')

            return redirect(url_for('auth.login'))
    
    return render_template('reset.html', token=token, form=form)


# @auth.route('/dashboard')
# def dashboard():

#     if 'user_id' in session:
#         return redirect(url_for('todo.dashboard'))
    
#     return redirect(url_for('auth.login'))


@auth.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('auth.login'))

