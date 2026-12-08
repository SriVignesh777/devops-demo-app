# Import Flask class.
from flask import Flask


# Application factory function.
def create_app():

    # Create Flask application instance.
    app = Flask(__name__)

    # Register application routes.
    # Import routes after creating the Flask instance.
    from app.main import register_routes

    # Attach routes to the Flask application.
    register_routes(app)

    # Return configured Flask application.
    return app
