# Register all application routes.
def register_routes(app):

    # Home endpoint.
    # Handles HTTP GET requests to "/".
    @app.route("/", methods=["GET"])
    def home():

        # Return application information as JSON.
        return {
            "message": "Hello! Jenkins CI/CD Pipeline is working.",
            "application": "devops-demo-app",
            "language": "Python",
            "status": "Running"
        }

    # Health-check endpoint.
    # Handles HTTP GET requests to "/health".
    @app.route("/health", methods=["GET"])
    def health():

        # Return application health status.
        return {
            "status": "healthy"
        }


# Allow running the application directly.
if __name__ == "__main__":

    # Import application factory.
    from app import create_app

    # Create Flask application.
    app = create_app()

    # Start development server.
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
