# Language Standards Reference

## Python

### Official Standard: PEP 8
Full reference: https://peps.python.org/pep-0008/

### Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Functions | snake_case | `calculate_total_price()` |
| Variables | snake_case | `user_count` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| Classes | PascalCase | `UserProfileManager` |
| Modules | snake_case | `user_service.py` |
| Packages | lowercase | `mypackage/` |
| Private | _leading_underscore | `_internal_method()` |
| "Very private" | __double_leading | `__private_var` |

### Line Length
- Max 79 chars for code (PEP 8 standard)
- Max 88 chars with Black formatter (recommended)
- Max 72 chars for docstrings and comments

### Indentation
- 4 spaces (never tabs)
- Continuation lines aligned with opening delimiter:

```python
# Aligned with opening delimiter
foo = long_function_name(var_one, var_two,
                         var_three, var_four)

# Hanging indent (4 spaces extra)
foo = long_function_name(
    var_one, var_two,
    var_three, var_four,
)
```

### Imports Order (isort standard)
```python
# 1. Standard library
import os
import sys
from datetime import datetime
from typing import List, Optional

# 2. Third-party libraries
import flask
import requests
from sqlalchemy import Column, Integer

# 3. Local application imports
from myapp.models import User
from myapp.utils import format_date
```

### Type Hints (Python 3.5+)
```python
# Basic types
def greet(name: str) -> str:
    return f"Hello, {name}"

# Optional
from typing import Optional
def find_user(user_id: int) -> Optional[User]:
    return db.get(user_id)

# Collections
from typing import List, Dict, Tuple
def process_items(items: List[str]) -> Dict[str, int]:
    return {item: len(item) for item in items}

# Python 3.10+ shorthand
def find_user(user_id: int) -> User | None:
    return db.get(user_id)
```

### Blank Lines
- 2 blank lines around top-level function/class definitions
- 1 blank line around method definitions inside a class
- Extra blank lines may be used (sparingly) to separate logical sections

### String Formatting
```python
# Preferred: f-strings (Python 3.6+)
name = "World"
message = f"Hello, {name}!"

# Avoid: % formatting (old)
message = "Hello, %s!" % name  # outdated

# Avoid: .format() when f-string works
message = "Hello, {}!".format(name)  # verbose
```

---

## JavaScript / TypeScript

### Official Style Guides
- Airbnb: https://airbnb.io/javascript/
- Google: https://google.github.io/styleguide/jsguide.html
- StandardJS: https://standardjs.com/

### Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Variables | camelCase | `userName` |
| Functions | camelCase | `getUserById()` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| Classes | PascalCase | `UserProfileManager` |
| React Components | PascalCase | `UserCard` |
| Files (modules) | kebab-case | `user-service.js` |
| Files (components) | PascalCase | `UserCard.tsx` |
| Interfaces (TS) | PascalCase | `UserProfile` |
| Types (TS) | PascalCase | `ApiResponse` |
| Enums (TS) | PascalCase | `UserRole` |

### var vs let vs const
```javascript
// NEVER use var (function-scoped, hoisted)
var count = 0;  // Avoid

// Use const by default (immutable binding)
const MAX_SIZE = 100;
const user = { name: "John" };  // Object can mutate, binding cannot

// Use let only when reassignment is needed
let counter = 0;
counter++;  // Reassignment needed
```

### Arrow Functions vs Regular Functions
```javascript
// Arrow functions: for callbacks and short functions
const numbers = [1, 2, 3];
const doubled = numbers.map(n => n * 2);
const filtered = numbers.filter(n => n > 1);

// Regular functions: for methods that use 'this', generators
class UserService {
    constructor() {
        this.users = [];
    }
    
    // Regular function preserves 'this' context
    getUser(id) {
        return this.users.find(u => u.id === id);
    }
}

// Avoid: arrow functions as class methods (cannot be overridden)
class Bad {
    getUser = (id) => { ... }  // Avoid
}
```

### Async/Await vs Promises
```javascript
// Prefer async/await for readability
async function fetchUser(id) {
    try {
        const response = await fetch(`/api/users/${id}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error("Failed to fetch user:", error);
        throw error;
    }
}

// Promise chaining: acceptable but less readable
function fetchUser(id) {
    return fetch(`/api/users/${id}`)
        .then(r => r.json())
        .catch(error => { throw error; });
}
```

### TypeScript Specifics

```typescript
// Prefer interfaces over type aliases for objects
interface User {
    id: number;
    name: string;
    email: string;
    role: "admin" | "user" | "viewer";
}

// Use type for unions, intersections, primitives
type UserId = string | number;
type AdminUser = User & { permissions: string[] };

// Avoid 'any' — use 'unknown' if type is truly unknown
function processData(data: unknown) {
    if (typeof data === "string") {
        return data.toUpperCase();
    }
}

// Use enums for fixed sets of values
enum UserRole {
    Admin = "admin",
    User = "user",
    Viewer = "viewer"
}
```

---

## Go

### Official Standard
- Effective Go: https://go.dev/doc/effective_go
- Go Code Review Comments: https://github.com/golang/go/wiki/CodeReviewComments

### Naming Conventions
```go
// Exported (public): PascalCase
func GetUser(id int) (*User, error) { ... }
type UserService struct { ... }

// Unexported (private): camelCase
func getUser(id int) (*User, error) { ... }
type userCache struct { ... }

// Constants: PascalCase (exported) or camelCase (unexported)
const MaxRetryCount = 3
const defaultTimeout = 30

// Acronyms: all caps or all lower
type HTTPClient struct { ... }  // not HttpClient
type userID int                 // not userId
```

### Error Handling
```go
// Always check errors immediately
user, err := GetUser(id)
if err != nil {
    return fmt.Errorf("getting user %d: %w", id, err)
}

// Custom errors
type NotFoundError struct {
    Resource string
    ID       int
}

func (e *NotFoundError) Error() string {
    return fmt.Sprintf("%s with ID %d not found", e.Resource, e.ID)
}
```

---

## Java

### Official Standards
- Google Java Style Guide: https://google.github.io/styleguide/javaguide.html
- Oracle Code Conventions: https://www.oracle.com/java/technologies/javase/codeconventions-introduction.html

### Naming Conventions
```java
// Classes: PascalCase
public class UserProfileManager { }

// Methods: camelCase (verb)
public User getUserById(int id) { }
public boolean isUserActive(User user) { }

// Variables: camelCase
int userCount = 0;
String firstName = "John";

// Constants: UPPER_SNAKE_CASE
static final int MAX_RETRY_COUNT = 3;
static final String DEFAULT_ROLE = "user";

// Packages: lowercase
package com.company.userservice;
```

---

## Linter / Formatter Quick Reference

| Language | Formatter | Linter | Config File |
|----------|-----------|--------|-------------|
| Python | black | flake8/pylint | pyproject.toml |
| JavaScript | prettier | eslint | .eslintrc.js |
| TypeScript | prettier | eslint + typescript-eslint | .eslintrc.js |
| Go | gofmt (built-in) | golangci-lint | .golangci.yml |
| Java | google-java-format | checkstyle | checkstyle.xml |
| Rust | rustfmt (built-in) | clippy (built-in) | rustfmt.toml |
