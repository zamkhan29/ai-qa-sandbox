---
applyTo: "tests/api/**/*.py"
---

# API Testing Standards

- Always validate both the HTTP status code AND the JSON response schema.
- Mask or parameterize authentication tokens; never hardcode bearer tokens in test files.
- Include negative test cases (400, 401, 404) alongside happy-path 200 checks.
