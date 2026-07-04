---
name: documentation-requirements
description: |
  Documentation review checklist. Verify docstrings are present, README is 
  updated, comments explain complex logic, and API documentation is accurate.
---

# Documentation Requirements

## Overview

Good documentation is as important as good code because:
- **Onboarding**: Helps new developers understand codebase
- **Maintenance**: Future you will thank present you
- **API Usage**: Users know how to use your code
- **Debugging**: Comments help understand non-obvious decisions

## Types of Documentation

```
1. Code Comments       ← Explain WHY decisions
2. Docstrings         ← Function/class descriptions
3. README             ← Project overview
4. API Docs           ← How to use functions
5. Architecture Docs  ← How pieces fit together
```

## Code Comments - The Right Way

### Rule 1: Comments Explain WHY, Not WHAT

```python
# ❌ BAD: Comment states the obvious
count = 0
for user in users:
    count += 1  # Increment count

# ✅ GOOD: Comment explains intent
count = 0
# Count active users only (inactive deleted after 90 days)
for user in users:
    if user.is_active:
        count += 1
```

### Rule 2: Complex Logic Needs Comments

```python
# ❌ BAD: No explanation of cryptic logic
def clean_data(records):
    return [r for r in records if r[3] > 100 and r[7] != 'X']

# ✅ GOOD: Comment explains what we're filtering
def clean_data(records):
    """Remove records with insufficient data or special flags."""
    # Keep records where:
    # - Column 3 (value) is > 100 (minimum threshold)
    # - Column 7 (flag) is not 'X' (exclusion marker)
    return [r for r in records if r[3] > 100 and r[7] != 'X']
```

### Rule 3: Non-Obvious Decisions Get Comments

```python
def calculate_discount(price, region):
    # Europe requires 20% VAT, so base discount excludes VAT
    # (This was changed per GDPR compliance requirement, ticket #4521)
    if region == 'EU':
        return price * 0.85
    return price * 0.9
```

### Rule 4: Don't Comment Commented-Out Code

```python
# ❌ BAD: Dead code left in
# def old_approach(x):
#     return x * 2
# 
# y = old_approach(5)
# 
# def new_approach(x):
#     return x + x

# ✅ GOOD: Remove it (it's in git history anyway)
def new_approach(x):
    return x + x
```

---

## Docstrings - Documenting Functions and Classes

### Python: Docstring Formats

**Google Style (Recommended):**
```python
def calculate_compound_interest(principal, rate, years):
    """
    Calculate compound interest on an investment.
    
    Args:
        principal: Starting investment amount in dollars
        rate: Annual interest rate as decimal (e.g., 0.05 for 5%)
        years: Number of years to compound
    
    Returns:
        Final amount after compound interest
    
    Raises:
        ValueError: If principal, rate, or years is negative
    
    Example:
        >>> calculate_compound_interest(1000, 0.05, 10)
        1628.89
    """
    if principal < 0 or rate < 0 or years < 0:
        raise ValueError("principal, rate, and years must be non-negative")
    
    return principal * ((1 + rate) ** years)


class UserManager:
    """Manage user accounts and permissions.
    
    This class handles creating, updating, and deleting user accounts,
    as well as managing their roles and permissions.
    
    Attributes:
        database: Connection to user database
        cache: Redis cache for frequently accessed users
        logger: Logger instance for audit trail
    
    Example:
        >>> manager = UserManager(db, cache)
        >>> user = manager.create_user("john@example.com", "John")
        >>> manager.assign_role(user, "admin")
    """
    
    def __init__(self, database, cache, logger):
        self.database = database
        self.cache = cache
        self.logger = logger
    
    def create_user(self, email, name):
        """
        Create a new user account.
        
        Args:
            email: Email address (must be valid)
            name: Full name
        
        Returns:
            User object
        
        Raises:
            ValueError: If email invalid or already exists
            DatabaseError: If database write fails
        """
        pass
```

**NumPy Style (Alternative):**
```python
def process_array(data, operation):
    """
    Process array data with specified operation.
    
    Parameters
    ----------
    data : ndarray
        Input array of shape (n, m)
    operation : str
        Operation to apply: 'normalize', 'scale', 'center'
    
    Returns
    -------
    ndarray
        Processed array of same shape as input
    
    Raises
    ------
    ValueError
        If operation not in ['normalize', 'scale', 'center']
    
    Examples
    --------
    >>> data = np.array([[1, 2], [3, 4]])
    >>> process_array(data, 'normalize')
    """
    pass
```

### JavaScript: JSDoc Format

```javascript
/**
 * Calculate the area of a rectangle.
 * 
 * @param {number} width - The width in pixels
 * @param {number} height - The height in pixels
 * @returns {number} The area in square pixels
 * @throws {Error} If width or height is negative
 * @example
 * const area = calculateArea(10, 20);
 * console.log(area); // 200
 */
function calculateArea(width, height) {
  if (width < 0 || height < 0) {
    throw new Error('Dimensions must be positive');
  }
  return width * height;
}

/**
 * User management class.
 * @class
 * @param {Database} db - Database connection
 */
class UserManager {
  /**
   * Create a new user.
   * @param {string} email - User email
   * @param {string} name - Full name
   * @returns {Promise<User>} Created user object
   */
  async createUser(email, name) {
    // Implementation
  }
}
```

---

## Docstring Checklist

When reviewing, verify docstrings include:

### For Functions

- [ ] **Summary line**: One-line description (under 80 chars)
- [ ] **Extended description** (if complex): More detail
- [ ] **Args/Parameters**: What inputs are needed
- [ ] **Returns**: What is returned
- [ ] **Raises/Throws**: What exceptions can be raised
- [ ] **Example**: Usage example (if not obvious)

### For Classes

- [ ] **Summary**: What the class does
- [ ] **Attributes**: Important class variables
- [ ] **Methods**: Listed or obvious
- [ ] **Example**: How to use the class

### Missing Docstrings ❌

```python
# BAD: No docstring
def process_user_data(data):
    x = sum([int(d['value']) for d in data])
    return x / len(data)

# GOOD: Documented
def calculate_average_value(user_data):
    """
    Calculate average value from user data records.
    
    Args:
        user_data: List of dicts with 'value' key containing numeric strings
    
    Returns:
        Average value as float
    
    Example:
        >>> data = [{'value': '10'}, {'value': '20'}]
        >>> calculate_average_value(data)
        15.0
    """
    values = [int(d['value']) for d in user_data]
    return sum(values) / len(values)
```

---

## README Documentation

Every project needs a README.md at the root level.

### Required Sections

```markdown
# Project Name

## Overview
[1-2 paragraphs explaining what this is]

## Features
- Feature 1
- Feature 2
- Feature 3

## Quick Start

### Installation
```bash
pip install myproject  # or npm install, etc.
```

### Basic Usage
```python
from myproject import create_app
app = create_app()
app.run()
```

## API Documentation
[Link to API docs or example of key endpoints]

## Configuration
[How to configure the project]

## Testing
```bash
pytest  # or npm test
```

## Contributing
[Link to CONTRIBUTING.md or guidelines]

## License
[License information]
```

### Full README Example

```markdown
# User Management API

User Management API is a REST API for creating and managing user accounts 
with role-based access control.

## Features

- Create, read, update, delete users
- Role-based access control (admin, editor, viewer)
- Email verification
- Password reset flow
- Rate limiting on auth endpoints
- Audit logging

## Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/company/user-api.git
cd user-api

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

### Example Usage

```python
import requests

# Create user
response = requests.post('http://localhost:8000/api/users', json={
    'email': 'john@example.com',
    'name': 'John Doe',
    'role': 'editor'
})
user = response.json()

# Get user
user = requests.get(f'http://localhost:8000/api/users/{user["id"]}').json()

# Update user
requests.patch(
    f'http://localhost:8000/api/users/{user["id"]}',
    json={'role': 'admin'}
)
```

## API Documentation

### Create User

```
POST /api/users

Request:
{
    "email": "user@example.com",
    "name": "Full Name",
    "role": "editor"  // admin, editor, or viewer
}

Response (201):
{
    "id": "uuid",
    "email": "user@example.com",
    "name": "Full Name",
    "role": "editor",
    "created_at": "2024-01-15T10:30:00Z"
}
```

[More endpoints documented...]

## Configuration

See .env.example for all options:

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: Django secret key
- `DEBUG`: Enable debug mode (false in production)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_users.py::test_create_user
```

## Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

See CONTRIBUTING.md for detailed guidelines.

## License

MIT License - see LICENSE file
```

---

## API Documentation

For APIs, document every endpoint:

```python
@app.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """
    Retrieve a user by ID.
    
    GET /api/users/{user_id}
    
    Path Parameters:
        user_id (string): The user's unique ID
    
    Returns (200):
        {
            "id": "uuid",
            "email": "user@example.com",
            "name": "Full Name",
            "role": "editor"
        }
    
    Errors:
        404: User not found
        401: Not authenticated
        403: Insufficient permissions
    
    Example:
        GET /api/users/550e8400-e29b-41d4-a716-446655440000
    """
    pass
```

---

## Changelog Documentation

Keep CHANGELOG.md to document changes:

```markdown
# Changelog

All notable changes documented here.

## [1.2.0] - 2024-01-15

### Added
- User roles and permissions
- Email verification flow
- Rate limiting on auth endpoints

### Changed
- Updated password requirements (12+ chars)
- Refactored user database schema

### Fixed
- Fixed bug where inactive users appeared in listings
- Fixed typos in error messages

### Deprecated
- Old authentication API (will be removed in 2.0)

## [1.1.0] - 2024-01-01

### Added
- Basic user CRUD operations
- Password reset flow
```

---

## Documentation Review Checklist

When reviewing code, check:

### Docstrings
- [ ] All public functions have docstrings
- [ ] Docstrings include purpose, args, return value
- [ ] Examples provided for complex functions
- [ ] Docstrings explain WHY, not just WHAT

### Comments
- [ ] Complex logic has comments explaining decisions
- [ ] No commented-out code left behind
- [ ] Comments explain non-obvious business logic
- [ ] Comments are up-to-date with code changes

### README
- [ ] Updated if dependencies changed
- [ ] Updated if setup instructions changed
- [ ] Updated if API changed
- [ ] Has clear quick-start section

### API Changes
- [ ] New endpoints documented
- [ ] Request/response examples provided
- [ ] Error responses documented
- [ ] Breaking changes noted

---

## Tools for Documentation

| Tool | Purpose | Language |
|------|---------|----------|
| Sphinx | Generate docs from docstrings | Python |
| pdoc | Quick API docs generator | Python |
| JSDoc | Document JavaScript code | JavaScript |
| TypeDoc | Generate docs from TypeScript | TypeScript |
| MkDocs | Build documentation websites | All |
| Swagger/OpenAPI | Document REST APIs | All |

---

## Key Principle

> **Documentation should be as important as tests**
>
> Good documentation:
> - Reduces onboarding time
> - Prevents bugs from misuse
> - Makes refactoring safer
> - Helps future maintainers
> - Is often the only reference users have
