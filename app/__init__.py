from flask import *
from app.config import DevConfig
from sqlalchemy.orm import DeclarativeBase
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask import Flask, session
from flask_session import Session

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__, template_folder="templates")
    app.config.from_object(DevConfig)
    app.config["SESSION_TYPE"] = "filesystem"
    Session(app)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'
    bcrypt.init_app(app)    
        
    from app.models import User

    with app.app_context(): 
        from app.views import login, register
    
    return app

