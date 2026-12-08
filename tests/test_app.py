# Import pytest for writing automated tests.
import pytest

# Import our Flask application factory.
from app import create_app


# Create a pytest fixture.
# A fixture prepares reusable resources for test functions.
@pytest.fixture
def client():

    # Create a Flask application instance.
    app = create_app()

    # Enable testing mode.
    app.config["TESTING"] = True

    # Create a test client.
    # It allows us to send HTTP requests without starting a server.
    with app.test_client() as client:

        # Provide the client to test functions.
        yield client


# Test 1: Verify the home endpoint.
def test_home_endpoint(client):

    # Send an HTTP GET request to the home endpoint.
    response = client.get("/")

    # Verify that the HTTP response status is 200.
    assert response.status_code == 200

    # Convert the JSON response into a Python dictionary.
    data = response.get_json()

    # Verify the application name.
    assert data["application"] == "devops-demo-app"

    # Verify the application status.
    assert data["status"] == "Running"


# Test 2: Verify the health endpoint.
def test_health_endpoint(client):

    # Send an HTTP GET request to the health endpoint.
    response = client.get("/health")

    # Verify that the HTTP response status is 200.
    assert response.status_code == 200

    # Convert the JSON response into a Python dictionary.
    data = response.get_json()

    # Verify that the application reports healthy status.
    assert data["status"] == "healthy"
