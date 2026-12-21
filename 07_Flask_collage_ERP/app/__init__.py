from flask import Flask
from app.config import Config


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY is not configured")

    from app.routes.auth_routes import auth_bp

    app.register_blueprint(auth_bp)

    return app


# module 3 is completed 
