# Testing Patterns Reference

## Arrange-Act-Assert (AAA) Pattern

The most fundamental testing pattern. Every test should have three sections:

```python
def test_user_discount():
    # ARRANGE: Set up test data and conditions
    user = User(type="vip", account_age_days=365)
    product = Product(price=100.0)
    
    # ACT: Execute the thing being tested
    final_price = calculate_price(product, user)
    
    # ASSERT: Verify the result
    assert final_price == 80.0  # VIP gets 20% off
```

**Why AAA matters:**
- Makes tests readable at a glance
- Separates setup from verification
- Easier to spot what is actually being tested

---

## Given-When-Then (BDD Style)

Alternative to AAA, more common in behavior-driven development:

```python
def test_login_with_valid_credentials():
    # GIVEN: A registered user
    user = create_user(email="test@example.com", password="secure123")
    
    # WHEN: They attempt to login
    response = client.post("/login", json={
        "email": "test@example.com",
        "password": "secure123"
    })
    
    # THEN: They receive a valid session token
    assert response.status_code == 200
    assert "token" in response.json()
    assert response.json()["token"] is not None
```

---

## Test Fixtures Pattern

Reusable setup and teardown using pytest fixtures:

```python
import pytest
from app import create_app, db
from models import User

@pytest.fixture(scope="module")
def app():
    """Create application for testing."""
    app = create_app({"TESTING": True, "DATABASE": ":memory:"})
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()

@pytest.fixture
def admin_user(app):
    """Create an admin user for tests that need one."""
    with app.app_context():
        user = User(email="admin@test.com", role="admin")
        user.set_password("admin_password")
        db.session.add(user)
        db.session.commit()
        yield user
        db.session.delete(user)
        db.session.commit()

# Usage in tests:
def test_admin_can_delete_users(client, admin_user):
    token = login(client, admin_user)
    response = client.delete("/users/123", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
```

**Fixture scopes:**
- `scope="function"` (default) — new fixture per test
- `scope="class"` — shared within a test class
- `scope="module"` — shared within a test file
- `scope="session"` — shared across entire test session

---

## Parametrize Pattern

Run the same test with multiple inputs:

```python
import pytest

@pytest.mark.parametrize("age,expected_group", [
    (0, "child"),
    (12, "child"),
    (13, "teen"),
    (17, "teen"),
    (18, "adult"),
    (64, "adult"),
    (65, "senior"),
    (100, "senior"),
])
def test_age_group(age, expected_group):
    assert get_age_group(age) == expected_group

# Tests negative inputs too
@pytest.mark.parametrize("invalid_age", [-1, -100, None])
def test_age_group_invalid(invalid_age):
    with pytest.raises((ValueError, TypeError)):
        get_age_group(invalid_age)
```

---

## Mock Pattern

Isolate units under test from external dependencies:

```python
from unittest.mock import patch, MagicMock, call

# Pattern 1: Mock a function
def test_send_welcome_email():
    with patch('myapp.email.send_email') as mock_send:
        create_user("john@example.com", "John")
        mock_send.assert_called_once_with(
            to="john@example.com",
            subject="Welcome!",
            template="welcome"
        )

# Pattern 2: Mock a class method
def test_get_user_from_cache():
    with patch.object(UserCache, 'get') as mock_cache:
        mock_cache.return_value = {"id": 1, "name": "John"}
        user = get_user(1)
        assert user["name"] == "John"
        mock_cache.assert_called_once_with(1)

# Pattern 3: Mock with side_effect for exceptions
def test_handles_database_error():
    with patch('myapp.db.query') as mock_query:
        mock_query.side_effect = DatabaseConnectionError("Connection lost")
        with pytest.raises(ServiceUnavailableError):
            get_user(1)

# Pattern 4: Mock returning different values on successive calls
def test_retry_on_failure():
    with patch('myapp.api.fetch') as mock_fetch:
        mock_fetch.side_effect = [
            ConnectionError(),  # First call fails
            ConnectionError(),  # Second call fails
            {"data": "success"} # Third call succeeds
        ]
        result = fetch_with_retry(max_retries=3)
        assert result == {"data": "success"}
        assert mock_fetch.call_count == 3
```

---

## Factory Pattern for Test Data

Create test objects consistently:

```python
# factories.py
import factory
from factory.faker import Faker
from models import User, Order, Product

class UserFactory(factory.Factory):
    class Meta:
        model = User
    
    id = factory.Sequence(lambda n: n)
    email = factory.LazyAttribute(lambda obj: f"user{obj.id}@example.com")
    name = Faker("name")
    role = "user"
    is_active = True

class AdminUserFactory(UserFactory):
    role = "admin"

class ProductFactory(factory.Factory):
    class Meta:
        model = Product
    
    name = Faker("product_name")
    price = factory.Faker("pyfloat", min_value=1, max_value=1000, right_digits=2)
    stock = factory.Faker("random_int", min=0, max=100)

# Usage:
def test_order_requires_active_user():
    inactive_user = UserFactory(is_active=False)
    product = ProductFactory(price=50.0)
    
    with pytest.raises(ValueError, match="User must be active"):
        create_order(user=inactive_user, product=product, quantity=1)
```

---

## Snapshot Testing

Verify complex outputs don't change unexpectedly:

```python
# Python: using syrupy
def test_user_serialization(snapshot):
    user = User(id=1, name="John", email="john@example.com", role="admin")
    assert serialize_user(user) == snapshot

# JavaScript: using Jest snapshots
test('renders user card correctly', () => {
    const user = { id: 1, name: 'John', email: 'john@example.com' };
    const component = render(<UserCard user={user} />);
    expect(component).toMatchSnapshot();
});
```

**When to use snapshots:**
- Complex data transformations
- Serialization output
- UI component rendering
- API response structure

**When NOT to use snapshots:**
- Simple value assertions (use `assertEqual`)
- When output changes frequently
- As a substitute for meaningful assertions

---

## Property-Based Testing

Generate random inputs to find edge cases automatically:

```python
from hypothesis import given, strategies as st

@given(st.integers(min_value=0, max_value=200))
def test_age_group_always_returns_valid_group(age):
    """Property: any valid age should return a recognized group."""
    result = get_age_group(age)
    assert result in ["child", "teen", "adult", "senior"]

@given(st.lists(st.integers()))
def test_sum_always_equals_sum_of_parts(numbers):
    """Property: splitting and summing should equal total sum."""
    total = calculate_sum(numbers)
    
    if len(numbers) >= 2:
        mid = len(numbers) // 2
        first_half = calculate_sum(numbers[:mid])
        second_half = calculate_sum(numbers[mid:])
        assert total == first_half + second_half
```

---

## Test Coverage Targets by Component Type

| Component | Minimum | Target |
|-----------|---------|--------|
| Core business logic | 90% | 95%+ |
| API endpoints | 85% | 90%+ |
| Data models | 80% | 85%+ |
| Utility functions | 85% | 90%+ |
| CLI commands | 70% | 80%+ |
| Configuration | 60% | 70%+ |
| Overall project | 75% | 85%+ |
