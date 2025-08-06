from itsdangerous import URLSafeTimedSerializer
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_wtf import CSRFProtect
from config import Config

db = SQLAlchemy()
mail = Mail()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)


    from app.routes.auth import auth
    from app.routes.todo import todo

    app.register_blueprint(auth)
    app.register_blueprint(todo)

    
    # Add URLSafeTimedSerializer
    s = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    app.serializer = s

    return app