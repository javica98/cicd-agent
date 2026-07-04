---
name: testing-standards
description: |
  Testing review checklist. Verify test coverage (minimum 75%), test quality,
  edge case handling, and testing patterns. Ensure code changes are covered 
  by automated tests.
---

# Testing Standards

## Overview

Testing is essential for reliable code. Use this checklist to assess whether 
code changes are adequately tested and follow testing best practices.

## Testing Pyramid 🔺

Understanding the testing pyramid helps prioritize different test types:

```
         /\
        /  \  UI Tests (Few)
       /    \ - Selenium, Cypress, Playwright
      /______\

     /\
    /  \      Integration Tests (Some)
   /    \     - API tests, database interaction
  /______\

 /\
/  \        Unit Tests (Many)
/    \      - Individual function tests
/______\
```

**Why this matters:**
- Unit tests are fast and cheap ✅
- Integration tests verify components work together ✅
- UI tests are slow and flaky, use sparingly ✅

## Test Coverage Requirements

### Minimum Coverage: 75%

```
✅ ACCEPTABLE: 75-85% coverage
✅ GOOD: 85-95% coverage
⚠️  CONCERNING: Below 75% coverage
🔴 CRITICAL: Below 60% coverage (request changes)
```

**What coverage means:**
- **Line coverage**: % of code lines executed
- **Branch coverage**: % of conditional paths tested
- **Function coverage**: % of functions tested

**Example:**
```python
def discount(price, customer_type):
    if customer_type == "vip":      # Branch 1
        return price * 0.8
    elif customer_type == "member": # Branch 2
        return price * 0.9
    else:                            # Branch 3
        return price

# To have 100% coverage, you need:
# - Test VIP path
# - Test member path
# - Test default path
```

### Checking Coverage

**Python:**
```bash
pip install pytest-cov
pytest --cov=myapp --cov-report=html
# Open htmlcov/index.html to see detailed report
```

**JavaScript:**
```bash
npm install jest-coverage
jest --coverage
```

## Testing Patterns

### Pattern 1: Unit Tests (Most Important)

**What to test:** Individual functions in isolation

```python
# ✅ GOOD: Clear unit test
def test_calculate_discount():
    """Test discount calculation for VIP customers"""
    result = discount(100, "vip")
    assert result == 80  # 100 * 0.8
    
def test_discount_member():
    """Test discount for regular members"""
    result = discount(100, "member")
    assert result == 90  # 100 * 0.9
    
def test_discount_regular_customer():
    """Test no discount for regular customers"""
    result = discount(100, "regular")
    assert result == 100  # No discount
```

**✅ Good unit test characteristics:**
- Tests ONE thing
- Clear, descriptive name
- Uses assertions to verify behavior
- Independent (doesn't depend on other tests)
- Fast (runs in milliseconds)

---

### Pattern 2: Edge Cases

**What to test:** Boundary conditions, empty inputs, null values

```python
def process_numbers(numbers):
    """Return sum of positive numbers only"""
    return sum(n for n in numbers if n > 0)

# ✅ Good: Test edge cases
def test_empty_list():
    """Edge case: empty input"""
    assert process_numbers([]) == 0

def test_all_negative():
    """Edge case: no positive numbers"""
    assert process_numbers([-1, -2, -3]) == 0

def test_mixed_values():
    """Normal case: mixed positive and negative"""
    assert process_numbers([-2, 5, 3, -1]) == 8

def test_none_value():
    """Edge case: None in list"""
    with pytest.raises(TypeError):
        process_numbers([1, None, 3])

def test_large_numbers():
    """Edge case: very large numbers"""
    large_num = 10**100
    assert process_numbers([large_num]) == large_num
```

---

### Pattern 3: Mocking External Dependencies

**What to test:** Code that depends on external services (APIs, databases)

```python
# ❌ BAD: Real API call in test
def test_get_user_profile():
    profile = get_user_from_api(123)  # Slow, unreliable, may fail
    assert profile["name"] == "John"

# ✅ GOOD: Mock the API
from unittest.mock import patch, MagicMock

def test_get_user_profile():
    """Test function, not the API"""
    with patch('requests.get') as mock_get:
        # Mock the API response
        mock_get.return_value.json.return_value = {
            "name": "John",
            "email": "john@example.com"
        }
        
        # Call function
        profile = get_user_from_api(123)
        
        # Verify
        assert profile["name"] == "John"
        mock_get.assert_called_once()
```

---

### Pattern 4: Integration Tests

**What to test:** Multiple components working together

```python
# Database integration test
import pytest
from app import create_app, db
from models import User

@pytest.fixture
def client():
    """Create test database and app"""
    app = create_app(testing=True)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

def test_user_creation_and_retrieval(client):
    """Test user can be created and retrieved"""
    # Create user via API
    response = client.post('/users', json={
        'name': 'John',
        'email': 'john@example.com'
    })
    assert response.status_code == 201
    user_id = response.json['id']
    
    # Retrieve user
    response = client.get(f'/users/{user_id}')
    assert response.status_code == 200
    assert response.json['name'] == 'John'
```

---

## Common Testing Mistakes ❌

### Mistake 1: Testing Implementation Instead of Behavior

```python
# ❌ BAD: Tests implementation
def test_calculate_discount():
    assert isinstance(calculate_discount(100, "vip"), float)  # Tests type, not value
    
# ✅ GOOD: Tests behavior
def test_calculate_discount():
    assert calculate_discount(100, "vip") == 80.0  # Tests actual result
```

### Mistake 2: Tests That Are Too Coupled

```python
# ❌ BAD: Changes to internal structure break test
def test_user_creation():
    user = User("John", "john@example.com")
    assert user._attributes["_name"] == "John"  # Depends on internal structure
    
# ✅ GOOD: Tests public interface
def test_user_creation():
    user = User("John", "john@example.com")
    assert user.name == "John"  # Uses public property
```

### Mistake 3: No Edge Cases

```python
# ❌ BAD: Only tests happy path
def test_age_group():
    assert age_group(25) == "adult"
    
# ✅ GOOD: Tests boundaries and edge cases
def test_age_group():
    assert age_group(0) == "child"      # Boundary
    assert age_group(13) == "teen"      # Boundary
    assert age_group(18) == "adult"     # Boundary
    assert age_group(65) == "senior"    # Boundary
    assert age_group(-1) == None        # Invalid input
```

### Mistake 4: Slow Tests

```python
# ❌ BAD: Real API calls in unit test (slow)
def test_user_creation():
    user = create_user_via_real_api("John")  # Takes 5 seconds
    assert user.name == "John"

# ✅ GOOD: Mock the API (fast)
def test_user_creation():
    with patch('api.create_user') as mock:
        mock.return_value = {"name": "John"}
        user = create_user_via_real_api("John")
        assert user.name == "John"  # Takes milliseconds
```

## Code Review Testing Checklist

When reviewing code, check:

### New Functions
- [ ] Has unit tests covering main logic
- [ ] Has tests for edge cases (empty, null, invalid)
- [ ] Test coverage at least 75%

### Changed Functions
- [ ] Tests updated to match new behavior
- [ ] All branches tested
- [ ] Edge cases covered

### Bug Fixes
- [ ] Includes test that reproduces the bug
- [ ] Test verifies the fix works
- [ ] Test would fail with old code

### External Dependencies
- [ ] External calls are mocked
- [ ] Tests don't depend on external services
- [ ] Tests run offline

### API Endpoints
- [ ] Happy path tested
- [ ] Error cases tested (400, 401, 403, 404, 500)
- [ ] Input validation tested
- [ ] Authorization tested

### Database Operations
- [ ] Queries tested with test database
- [ ] Transaction handling tested
- [ ] Edge cases tested (empty table, invalid ID)

## Test Quality Assessment

```
✅ EXCELLENT
- 85%+ coverage
- Tests edge cases
- Mocks external dependencies
- Tests are fast
- Clear test names

✅ GOOD
- 75-85% coverage
- Most edge cases tested
- Some mocking
- Reasonably fast

⚠️  NEEDS IMPROVEMENT
- 60-75% coverage
- Only happy path tested
- No mocking (tests real APIs)
- Tests are slow

🔴 CRITICAL
- Below 60% coverage
- No tests for new code
- Many failing tests
- Tests take minutes to run
```

## Running Tests

**Python:**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=myapp

# Run specific test
pytest tests/test_user.py::test_creation

# Run with verbose output
pytest -v
```

**JavaScript:**
```bash
# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test
npm test -- test/user.test.js
```

## Tools Mentioned

| Tool | Language | Purpose |
|------|----------|---------|
| pytest | Python | Testing framework |
| unittest | Python | Built-in testing |
| jest | JavaScript | Testing framework |
| mocha | JavaScript | Testing framework |
| pytest-cov | Python | Coverage reporting |
| mock/unittest.mock | Python | Mocking library |
| jest.mock() | JavaScript | Mocking |

## Key Principle

> **Good tests are investment, not cost**
>
> Tests take time to write initially, but save time long-term by:
> - Preventing bugs from reaching production
> - Making refactoring safe
> - Documenting expected behavior
> - Enabling confident deployments
