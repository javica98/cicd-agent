# Documentation Standards Reference

## Docstring Style Guides

### Python: Google Style (Recommended)
Full guide: https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings

```python
def fetch_user_data(user_id: int, include_inactive: bool = False) -> dict:
    """Fetch user data from the database.

    Retrieves a user record by ID, optionally including users marked
    as inactive. Returns a dictionary with user fields.

    Args:
        user_id: The unique identifier of the user.
        include_inactive: If True, also return inactive users.
            Defaults to False.

    Returns:
        A dict containing user data with keys:
            id (int): User identifier.
            name (str): Full display name.
            email (str): Primary email address.
            is_active (bool): Whether account is active.

    Raises:
        ValueError: If user_id is not a positive integer.
        UserNotFoundError: If no user exists with the given ID.
        DatabaseConnectionError: If database is unreachable.

    Example:
        >>> user = fetch_user_data(42)
        >>> print(user['name'])
        'John Doe'

        >>> fetch_user_data(-1)
        Raises ValueError: user_id must be a positive integer
    """
```

### Python: NumPy Style
Used primarily in scientific Python (numpy, pandas, scipy):

```python
def compute_statistics(data, axis=None):
    """
    Compute descriptive statistics of an array.

    Parameters
    ----------
    data : array_like
        Input data. Must be numeric.
    axis : int or None, optional
        Axis along which statistics are computed.
        If None (default), compute over flattened array.

    Returns
    -------
    stats : dict
        Dictionary containing:
        - 'mean' : float
        - 'std' : float
        - 'min' : float
        - 'max' : float

    Raises
    ------
    ValueError
        If `data` is empty.
    TypeError
        If `data` contains non-numeric values.

    See Also
    --------
    numpy.mean : Mean along axis.
    numpy.std : Standard deviation.

    Examples
    --------
    >>> import numpy as np
    >>> compute_statistics([1, 2, 3, 4, 5])
    {'mean': 3.0, 'std': 1.41, 'min': 1, 'max': 5}
    """
```

### JavaScript: JSDoc
Full reference: https://jsdoc.app/

```javascript
/**
 * Fetches user data from the API.
 *
 * @async
 * @param {number} userId - The unique user identifier.
 * @param {Object} [options={}] - Optional configuration.
 * @param {boolean} [options.includeInactive=false] - Include inactive users.
 * @param {string} [options.fields='id,name,email'] - Comma-separated fields.
 * @returns {Promise<UserData>} Resolves with user data object.
 * @throws {NotFoundError} If user does not exist.
 * @throws {AuthorizationError} If caller lacks read permissions.
 *
 * @example
 * // Basic usage
 * const user = await fetchUser(42);
 * console.log(user.name);
 *
 * @example
 * // With options
 * const user = await fetchUser(42, { includeInactive: true });
 */
async function fetchUser(userId, options = {}) { ... }
```

---

## README Template

```markdown
# Project Name

One-sentence description of what this project does.

## Table of Contents
- [Overview](#overview)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Contributing](#contributing)
- [License](#license)

## Overview

2-3 paragraphs explaining:
1. What problem this solves
2. How it solves it
3. Who it's for

## Quick Start

Minimal example to get running in < 5 minutes:

```bash
git clone https://github.com/org/project.git
cd project
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Installation

### Prerequisites
- Python 3.10+
- PostgreSQL 14+
- Redis 7+

### Steps
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
cp .env.example .env
# Edit .env with your values

# 3. Initialize database
python manage.py migrate

# 4. (Optional) Load sample data
python manage.py seed
```

## Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DATABASE_URL | Yes | — | PostgreSQL connection string |
| SECRET_KEY | Yes | — | App secret key (min 32 chars) |
| DEBUG | No | false | Enable debug mode |
| LOG_LEVEL | No | INFO | Logging level (DEBUG/INFO/WARNING/ERROR) |
| REDIS_URL | No | redis://localhost:6379 | Redis connection |

## Usage

### Basic Usage
```python
from myproject import Client

client = Client(api_key="your-key")
result = client.do_something(param="value")
```

### Advanced Usage
[More complex examples...]

## API Reference

[Link to generated docs OR inline documentation of key endpoints]

## Testing

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=myapp --cov-report=html

# Run specific test file
pytest tests/test_users.py

# Run only fast tests (skip integration)
pytest -m "not integration"
```

## Contributing

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/JIRA-123-my-feature`
3. Make your changes
4. Add tests for new functionality
5. Run tests: `pytest`
6. Commit: `git commit -m 'feat(scope): description'`
7. Push: `git push origin feature/JIRA-123-my-feature`
8. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## License

MIT License — see [LICENSE](LICENSE) file.
```

---

## CHANGELOG Format (Keep a Changelog)

Standard: https://keepachangelog.com/

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- New feature coming in next release

## [2.1.0] - 2024-03-15

### Added
- User role management API (#234)
- Email verification on signup (#201)
- Rate limiting on auth endpoints (#198)

### Changed
- Password minimum length increased from 8 to 12 characters
- API response format standardized to JSON:API spec

### Deprecated
- `/api/v1/users` endpoint — use `/api/v2/users` instead (remove in v3.0)

### Fixed
- Fixed null pointer error when user has no profile (#245)
- Fixed race condition in concurrent login requests (#239)

### Security
- Upgraded cryptography library to fix CVE-2024-XXXXX

## [2.0.0] - 2024-01-01

### Breaking Changes
- Removed `/api/v0/` endpoints
- Changed authentication from API key to JWT
- User ID type changed from integer to UUID

[Unreleased]: https://github.com/org/repo/compare/v2.1.0...HEAD
[2.1.0]: https://github.com/org/repo/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/org/repo/releases/tag/v2.0.0
```

---

## API Documentation (OpenAPI / Swagger)

```yaml
openapi: 3.0.3
info:
  title: User Management API
  description: API for managing user accounts and permissions
  version: 2.1.0
  contact:
    name: API Support
    email: api-support@example.com

paths:
  /users/{userId}:
    get:
      summary: Get user by ID
      description: |
        Retrieves a single user by their unique identifier.
        Requires authentication. Users can only access their own data
        unless they have admin role.
      operationId: getUserById
      tags:
        - Users
      parameters:
        - name: userId
          in: path
          required: true
          schema:
            type: string
            format: uuid
          example: "550e8400-e29b-41d4-a716-446655440000"
      responses:
        '200':
          description: User found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/User'
        '401':
          description: Not authenticated
        '403':
          description: Not authorized to access this user
        '404':
          description: User not found
      security:
        - BearerAuth: []

components:
  schemas:
    User:
      type: object
      required: [id, email, name, role]
      properties:
        id:
          type: string
          format: uuid
        email:
          type: string
          format: email
        name:
          type: string
        role:
          type: string
          enum: [admin, editor, viewer]
        createdAt:
          type: string
          format: date-time
```

---

## Documentation Tools

| Tool | Language | What it does | Output |
|------|----------|-------------|--------|
| Sphinx | Python | Generates docs from docstrings | HTML, PDF |
| pdoc | Python | Simple auto docs | HTML |
| MkDocs | Any | Static site from Markdown | HTML |
| JSDoc | JavaScript | Generates from JSDoc comments | HTML |
| TypeDoc | TypeScript | Generates from TSDoc comments | HTML |
| Swagger UI | Any (OpenAPI) | Interactive API explorer | Web UI |
| Redoc | Any (OpenAPI) | Clean API reference | HTML |
| Storybook | React/Vue | Component documentation | Web UI |
