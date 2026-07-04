---
name: code-review-checklist
description: |
  Comprehensive code review checklist following industry-standard best practices.
  Assess pull requests for functionality, maintainability, and adherence to 
  general coding standards. Use this as the primary review framework.
---

# Code Review Checklist

## Overview

This skill provides a structured approach to reviewing code changes. It covers:
- **Functionality**: Does the code work as intended?
- **Maintainability**: Is it readable and easy to maintain?
- **Standards Compliance**: Does it follow industry conventions?
- **Risk Assessment**: Are there security or performance concerns?

## Review Process

### Step 1: Understand the Context
Before diving into code, answer:
- What is the PR trying to accomplish?
- What files are changed? (Few changes = easier review)
- Does the PR title/description match the code changes?
- Are there any related PRs or issues?

### Step 2: Code Review Assessment

#### Functionality Review
Assess whether the code does what it claims:

| Check | Question | Pass/Fail |
|-------|----------|-----------|
| **Correctness** | Does the logic correctly implement the requirements? | ✅/❌ |
| **Edge Cases** | Are edge cases handled? (empty inputs, null values, etc.) | ✅/❌ |
| **Error Handling** | Are errors caught and handled gracefully? | ✅/❌ |
| **Performance** | Is there any obvious performance issue? (O(n²) loops, memory leaks) | ✅/❌ |
| **Integration** | Does it integrate well with existing code? | ✅/❌ |

#### Code Quality Review
Assess readability and maintainability:

| Check | Question | Pass/Fail |
|-------|----------|-----------|
| **Naming** | Are variable/function names clear and descriptive? | ✅/❌ |
| **Complexity** | Is the code overly complex? Can it be simplified? | ✅/❌ |
| **Duplication** | Is there duplicated code that should be refactored? | ✅/❌ |
| **Size** | Are functions reasonably sized? (not >100 lines) | ✅/❌ |
| **Readability** | Would a new team member understand this code? | ✅/❌ |

#### Standards Compliance
Evaluate against language/framework standards (see dedicated skills for details):

| Area | Standard | Status |
|------|----------|--------|
| **Style** | Language-specific (PEP 8, ESLint, etc.) | ✅/❌/⚠️ |
| **Testing** | Adequate test coverage (>75% minimum) | ✅/❌/⚠️ |
| **Security** | No obvious vulnerabilities | ✅/❌/⚠️ |
| **Documentation** | Docstrings, comments where needed | ✅/❌/⚠️ |

### Step 3: Severity Classification

After review, classify issues by severity:

#### 🔴 CRITICAL (Must Fix Before Merge)
- Security vulnerabilities
- Code will crash/error in production
- Breaks existing functionality
- Data loss risk

#### 🟠 MAJOR (Should Fix Before Merge)
- Test coverage below 75%
- Missing critical documentation
- Significant performance issues
- Complex code without explanation

#### 🟡 MINOR (Nice to Have)
- Style inconsistencies
- Minor naming improvements
- Non-critical refactoring suggestions
- Documentation improvements

#### 🟢 INFO (FYI)
- Compliments on good code
- Alternative approaches (not necessarily better)
- Questions for clarification

### Step 4: Generate Feedback

Structure your feedback as:

```
## Code Review Result

### Summary
[1-2 sentences on overall quality]

### Critical Issues (Must Fix)
- [ ] Issue 1: Description and how to fix
- [ ] Issue 2: Description and how to fix

### Major Issues (Should Fix)
- [ ] Issue 1: Description and reasoning

### Minor Issues (Nice to Have)
- [ ] Issue 1: Suggestion

### Positive Notes
- ✨ Well-structured approach to...
- ✨ Good error handling in...

### Recommendation
[ ] Approve (all critical/major fixed)
[ ] Request Changes (fix critical items)
[ ] Comment (for discussion)
```

## Common Patterns & Standards

### Good Code Example ✅
```python
def calculate_total_price(items: list[dict], tax_rate: float) -> float:
    """
    Calculate total price including tax.
    
    Args:
        items: List of dicts with 'price' and 'quantity' keys
        tax_rate: Tax percentage as decimal (e.g., 0.08 for 8%)
    
    Returns:
        Total price including tax
    
    Raises:
        ValueError: If tax_rate is negative
    """
    if tax_rate < 0:
        raise ValueError("Tax rate cannot be negative")
    
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    return subtotal * (1 + tax_rate)
```

**Why it's good:**
- ✅ Clear function name (verb + noun)
- ✅ Type hints included
- ✅ Docstring explains purpose, args, return, errors
- ✅ Input validation
- ✅ No unnecessary complexity

### Problematic Code Example ❌
```python
def calc(i, t):
    s = 0
    for x in i:
        s = s + x['p'] * x['q']
    return s * (1 + t)
```

**Issues:**
- ❌ Unclear variable names (i, t, s, x, p, q)
- ❌ No type hints
- ❌ No docstring
- ❌ No input validation
- ❌ No error handling

## When to Approve vs Request Changes

### Approve When:
- All critical issues resolved
- Major issues addressed (or have good reason to defer)
- Code is maintainable and understandable
- Tests cover the changes
- Documentation is adequate

### Request Changes When:
- Any critical issues remain
- Test coverage below 75% (unless legacy code)
- Security concerns present
- Code is significantly harder to understand than it should be

### Comment (Don't Block) When:
- Suggesting nice-to-have improvements
- Alternative approaches for future
- Questions for learning purposes
- Complimenting good code

## Tips for Effective Reviews

1. **Be constructive**: Focus on the code, not the person
2. **Explain the why**: Don't just say "change this", explain why
3. **Acknowledge difficulty**: If code is complex, acknowledge the effort
4. **Suggest, don't demand**: Use "consider" and "what about"
5. **Be consistent**: Apply same standards to all reviewers
6. **Be timely**: Review PRs within 24 hours when possible

## Red Flags to Watch For

- ⚠️ Files changed that seem unrelated to PR description
- ⚠️ Large PR (>500 lines) that should be split
- ⚠️ Commented-out code left behind
- ⚠️ Console.log/print statements left in production code
- ⚠️ Magic numbers without explanation
- ⚠️ No tests for new functionality
- ⚠️ Dependencies added without explanation
- ⚠️ Sensitive information in code/comments
