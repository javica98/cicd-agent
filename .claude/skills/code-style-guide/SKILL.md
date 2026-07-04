---
name: code-style-guide
description: |
  Code style and formatting review. Verify adherence to language-specific 
  standards (PEP 8 for Python, ESLint for JavaScript, etc.). Review naming 
  conventions, code organization, and readability.
---

# Code Style Guide

## Overview

Code style matters because:
- **Consistency**: Same style across codebase
- **Readability**: New team members understand code faster
- **Maintainability**: Easier to modify code later
- **Professionalism**: Shows attention to detail

**Most style issues should be automatically fixed** by linters/formatters 
(Black, Prettier, ESLint). Human review focuses on logical organization.

## Language-Specific Standards

### Python: PEP 8

**Use these tools to enforce PEP 8:**
- `black` - Automatic code formatter
- `flake8` - Style checker
- `pylint` - Code analyzer

#### File and Function Naming

```python
# ✅ GOOD: Lowercase with underscores
def calculate_user_age():
    pass

class UserProfile:  # Classes are PascalCase
    pass

MAXIMUM_RETRIES = 3  # Constants are UPPER_CASE

# ❌ BAD
def CalculateUserAge():  # Wrong case
    pass

def calculate_userAge():  # Mixed case
    pass
```

#### Line Length and Spacing

```python
# ✅ GOOD: Lines under 88 characters (Black standard)
def calculate_total_price(items, tax_rate, discount=0):
    """Calculate total with tax and discount."""
    subtotal = sum(item['price'] for item in items)
    return (subtotal - discount) * (1 + tax_rate)

# ❌ BAD: Line too long
def calculate_total_price(items, tax_rate, discount=0):
    subtotal = sum(item['price'] for item in items); return (subtotal - discount) * (1 + tax_rate)
```

#### Spacing Around Operators

```python
# ✅ GOOD: Space around operators
x = 1
y = x + 2
result = x == 3

# ❌ BAD: No spaces
x=1
y=x+2
result=x==3
```

#### Imports Organization

```python
# ✅ GOOD: Organized in order (stdlib, third-party, local)
import os
import sys
from typing import List, Dict

import flask
import requests

from myapp.models import User
from myapp.utils import format_date
```

---

### JavaScript/TypeScript: ESLint + Prettier

**Use these tools:**
- `eslint` - Linting
- `prettier` - Automatic formatting
- `typescript` - Type checking

#### Naming Conventions

```javascript
// ✅ GOOD: camelCase for variables/functions
const userName = "John";
function getUserById(id) {
  return user;
}

// ✅ GOOD: PascalCase for classes/components
class UserManager {
  constructor() {}
}

const MyComponent = () => {
  return <div>Hello</div>;
};

// ✅ GOOD: UPPER_CASE for constants
const MAX_ATTEMPTS = 5;
const API_URL = "https://api.example.com";

// ❌ BAD: Inconsistent naming
const UserName = "John";  // Should be camelCase
function get_user_by_id(id) {  // Should be camelCase
  return user;
}
```

#### Semicolons and Quotes

```javascript
// Use Prettier to auto-fix these
// ✅ GOOD (Prettier style)
const name = "John";
const age = 30;
const email = 'john@example.com';

// Prettier will normalize to single style automatically
```

#### Spacing and Indentation

```javascript
// ✅ GOOD: 2-space indentation, proper spacing
const user = {
  name: "John",
  age: 30,
  email: "john@example.com"
};

function calculate(x, y) {
  const result = x + y;
  return result;
}

// ❌ BAD: Inconsistent indentation
const user = {
name: "John",
    age: 30,
  email: "john@example.com"
};
```

---

## General Principles (All Languages)

### 1. Meaningful Names

```python
# ❌ BAD: Cryptic names
def f(x):
    return x * 0.08

u = get_data()
for i in u:
    print(i)

# ✅ GOOD: Clear, descriptive names
def calculate_sales_tax(price):
    return price * 0.08

users = get_all_users()
for user in users:
    print(user.name)
```

### 2. Functions Should Be Small

```python
# ❌ BAD: Function does multiple things (200 lines)
def process_user_data(user_data, db, cache, email_service):
    # Validate user
    # Transform data
    # Save to database
    # Update cache
    # Send email
    # Log everything
    # ... 200 lines total

# ✅ GOOD: Single responsibility
def validate_user_data(user_data):
    """Validate user data format."""
    if not user_data.get('email'):
        raise ValueError("Email required")
    return True

def save_user(user_data, db):
    """Save user to database."""
    return db.users.insert(user_data)

def notify_user_created(user, email_service):
    """Send welcome email."""
    email_service.send_welcome(user.email)
```

### 3. Comments Explain WHY, Not WHAT

```python
# ❌ BAD: Comments state the obvious
def calculate_age(birth_year):
    # Calculate current year minus birth year
    return 2024 - birth_year  # Obvious from code

# ✅ GOOD: Comments explain non-obvious decisions
def calculate_age(birth_year):
    """
    Calculate age in years.
    
    Note: Assumes current year is 2024. Use datetime.now().year 
    in production for accuracy.
    """
    return 2024 - birth_year  # TODO: Fix hardcoded year

# ✅ GOOD: Explain complex business logic
def apply_discount(price, customer_type):
    """Apply appropriate discount based on customer type."""
    # Per business requirement (Jira-1234), VIP gets 20% discount
    # to encourage retention, while regular customers get 5%
    if customer_type == "vip":
        return price * 0.8
    return price * 0.95
```

### 4. DRY: Don't Repeat Yourself

```python
# ❌ BAD: Duplicated logic
def get_user_name(user_id):
    user = database.query("SELECT * FROM users WHERE id = ?", [user_id])
    return user['name'] if user else None

def get_user_email(user_id):
    user = database.query("SELECT * FROM users WHERE id = ?", [user_id])
    return user['email'] if user else None

def get_user_phone(user_id):
    user = database.query("SELECT * FROM users WHERE id = ?", [user_id])
    return user['phone'] if user else None

# ✅ GOOD: Extract common logic
def get_user(user_id):
    """Fetch user from database."""
    return database.query("SELECT * FROM users WHERE id = ?", [user_id])

def get_user_name(user_id):
    user = get_user(user_id)
    return user['name'] if user else None

def get_user_email(user_id):
    user = get_user(user_id)
    return user['email'] if user else None
```

### 5. Error Handling

```python
# ❌ BAD: Silently fails
def parse_json(data):
    try:
        return json.loads(data)
    except:
        pass  # What happened?

# ✅ GOOD: Handles specific errors
def parse_json(data):
    """Parse JSON string, raise on invalid input."""
    try:
        return json.loads(data)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON: {e}")
        raise ValueError(f"Invalid JSON format: {str(e)}")
```

## Automated Tools (Use These!)

### Python

```bash
# Format code automatically
pip install black
black myapp/

# Check style
pip install flake8
flake8 myapp/

# Analyze code quality
pip install pylint
pylint myapp/
```

### JavaScript/TypeScript

```bash
# Format code automatically
npm install prettier
npx prettier --write .

# Lint code
npm install eslint
npx eslint .

# Fix issues automatically
npx eslint --fix .
```

## When to Override Style

Sometimes breaking style rules is justified:

```python
# Generally don't do this:
line = "This is a very long line that exceeds 88 characters and is hard to read and should be split"

# But if it's a URL or string literal, it's OK:
DOCUMENTATION_URL = "https://docs.example.com/very/long/path/to/documentation"

# If it improves readability:
users = [
    User(name="Alice", role="admin", email="alice@example.com"),
    User(name="Bob", role="user", email="bob@example.com"),
    User(name="Charlie", role="user", email="charlie@example.com"),
]
```

**When you override, comment why:**
```python
# Line too long (120 chars) but breaking it would reduce readability
COMPLEX_REGEX = r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
```

## Code Review Style Checklist

When reviewing, check:

### Readability
- [ ] Variable/function names are clear
- [ ] Functions are reasonably sized (<100 lines)
- [ ] Consistent naming throughout (camelCase, snake_case)
- [ ] No magic numbers without explanation
- [ ] Comments explain WHY, not WHAT

### Organization
- [ ] Imports organized correctly
- [ ] Related code is grouped together
- [ ] Class methods organized logically (getters, setters, helpers)
- [ ] No duplicate code

### Standards Compliance
- [ ] Follows language conventions (PEP 8, ESLint, etc.)
- [ ] Line length reasonable
- [ ] Proper spacing and indentation
- [ ] Consistent formatting

### Quality
- [ ] No commented-out code left behind
- [ ] No debug print/console.log statements
- [ ] Error messages are clear
- [ ] No hardcoded values that should be config

## Automation First

> **Automate style checking, human review logic**
>
> Don't waste time in code review arguing about spacing or tabs vs spaces.
> Use tools (Black, Prettier, ESLint) to enforce automatically.
> Focus human review on whether the code makes sense.
