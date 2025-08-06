import os
from dotenv import load_dotenv

load_dotenv()

class Config:

    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'database', 'users.db')

    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_key')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Mail configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.getenv('MAIL_USERNAME') # email address you want to use to send emails
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD') #not use your normal Gmail password (Google will block it). Use a Gmail App Password instead:
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_USERNAME')

