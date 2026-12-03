# Global QA & Automation Standards

- Never use hard sleeps (`time.sleep()` or `Thread.sleep()`). Always rely on Playwright's built-in auto-waiting and web-first assertions (`expect()`).
- Follow the Page Object Model (POM). Keep all locators inside `pages/` classes and all assertions inside `tests/` files.
- Prefer user-facing locators (`get_by_role`, `get_by_test_id`, `get_by_label`) over brittle XPath or CSS selectors.
