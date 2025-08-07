from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
import os

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # Configuration
    app.config.from_mapping(
        SECRET_KEY='dev',
        SQLALCHEMY_DATABASE_URI='sqlite:///' + os.path.join(app.instance_path, 'school.db'),
        JWT_SECRET_KEY=os.environ.get('JWT_SECRET_KEY', 'a-super-secret-jwt-key')
    )

    # Ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    with app.app_context():
        from . import routes
        from .models import User, Filiere, Grade, BulletinStructure, Report, Session, AuditLog

        app.register_blueprint(routes.main_bp)
        app.register_blueprint(routes.auth_bp)

        # Create database tables for our data models
        db.create_all()

    return app
