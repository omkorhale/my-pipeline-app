import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import app, registrations


@pytest.fixture
def client():
    """Create a test client for each test and clear registrations."""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        registrations.clear()
        yield client


# ── Test 1: Health check endpoint ─────────────────────────────────────────────
def test_health_check(client):
    """GET /health should return status ok with HTTP 200."""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'


# ── Test 2: Homepage loads ─────────────────────────────────────────────────────
def test_homepage_loads(client):
    """GET / should return the registration form with HTTP 200."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Event Registration' in response.data


# ── Test 3: Successful registration ───────────────────────────────────────────
def test_successful_registration(client):
    """POST / with all fields filled should register the user."""
    response = client.post('/', data={
        'name': 'Alice Kumar',
        'email': 'alice@example.com',
        'event': 'DevOps Bootcamp'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Successfully registered' in response.data
    assert len(registrations) == 1
    assert registrations[0]['name'] == 'Alice Kumar'
    assert registrations[0]['email'] == 'alice@example.com'
    assert registrations[0]['event'] == 'DevOps Bootcamp'


# ── Test 4: Missing fields validation ─────────────────────────────────────────
def test_missing_fields_shows_error(client):
    """POST / with missing fields should show an error and not register."""
    response = client.post('/', data={
        'name': 'Bob',
        'email': '',
        'event': ''
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'All fields are required' in response.data
    assert len(registrations) == 0


# ── Test 5: Multiple registrations ────────────────────────────────────────────
def test_multiple_registrations(client):
    """POST / multiple times should store all registrations."""
    client.post('/', data={
        'name': 'Alice', 'email': 'alice@example.com', 'event': 'Tech Conference 2025'
    }, follow_redirects=True)

    client.post('/', data={
        'name': 'Bob', 'email': 'bob@example.com', 'event': 'AI and ML Workshop'
    }, follow_redirects=True)

    assert len(registrations) == 2
    assert registrations[1]['name'] == 'Bob'


# ── Test 6: Registered participants appear in response ────────────────────────
def test_registrations_displayed_on_page(client):
    """After registering, participant name should appear in the table."""
    client.post('/', data={
        'name': 'Charlie', 'email': 'charlie@example.com', 'event': 'Cloud Fundamentals'
    }, follow_redirects=True)

    response = client.get('/')
    assert b'Charlie' in response.data
    assert b'Cloud Fundamentals' in response.data


# ── FAIL CASES ─────────────────────────────────────────────────────────────────

# ── Test 7: Only name provided ────────────────────────────────────────────────
def test_only_name_provided(client):
    """POST / with only name should fail and show error."""
    response = client.post('/', data={
        'name': 'David',
        'email': '',
        'event': ''
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'All fields are required' in response.data
    assert len(registrations) == 0


# ── Test 8: Only email provided ───────────────────────────────────────────────
def test_only_email_provided(client):
    """POST / with only email should fail and not register."""
    response = client.post('/', data={
        'name': '',
        'email': 'david@example.com',
        'event': ''
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'All fields are required' in response.data
    assert len(registrations) == 0


# ── Test 9: All fields empty ───────────────────────────────────────────────────
def test_all_fields_empty(client):
    """POST / with all fields empty should fail."""
    response = client.post('/', data={
        'name': '',
        'email': '',
        'event': ''
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'All fields are required' in response.data
    assert len(registrations) == 0


# ── Test 10: Whitespace-only fields ───────────────────────────────────────────
def test_whitespace_only_fields(client):
    """POST / with only spaces in fields should fail (fields are stripped)."""
    response = client.post('/', data={
        'name': '   ',
        'email': '   ',
        'event': '   '
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'All fields are required' in response.data
    assert len(registrations) == 0


# ── Test 11: Invalid route returns 404 ────────────────────────────────────────
def test_invalid_route_returns_404(client):
    """GET on a non-existent route should return HTTP 404."""
    response = client.get('/nonexistent-page')
    assert response.status_code == 404


# ── Test 12: Unregistered user not in table ───────────────────────────────────
def test_unregistered_user_not_in_table(client):
    """A name never submitted should not appear on the homepage."""
    response = client.get('/')
    assert b'Ghost User' not in response.data
