# Examples

Code examples demonstrating the four anti-pattern rules. Each shows what LLMs commonly get wrong and the correct approach.

---

## 1. Don't Assume — Surface First

### Hidden Assumptions

**User Request:** "Add a feature to export user data"

**❌ Silently Assumes**

```python
def export_users(format='json'):
    """Export all users to a file."""
    users = User.query.all()

    if format == 'json':
        with open('users.json', 'w') as f:
            json.dump([u.to_dict() for u in users], f)
    elif format == 'csv':
        with open('users.csv', 'w') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'email', 'name'])
            writer.writeheader()
            writer.writerows([u.to_dict() for u in users])

    return f"Exported {len(users)} users"
```

**Silently assumed:** export ALL users (privacy?), file location, field names, CSV structure.

**✅ Surface First**

```
Before implementing, I need to clarify:

1. Scope: Export all users or filtered subset? (privacy implications)
2. Format: Download in browser? Background job? API endpoint?
3. Fields: Which user fields? (some might be sensitive)
4. Volume: How many users? (affects approach)

Simplest approach: API endpoint returning paginated JSON.
What's your preference?
```

### Feature Drift

**User Request:** "Show a loading spinner while data is fetching"

**❌ Builds X+Y+Z When Asked For X**

```jsx
function DataLoader({ url }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [retryCount, setRetryCount] = useState(0);

  // Added retry logic nobody asked for
  // Added error state with custom UI nobody asked for
  // Added exponential backoff nobody asked for

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await fetch(url);
      if (!res.ok) throw new Error(res.statusText);
      setData(await res.json());
    } catch (e) {
      setError(e);
      if (retryCount < 3) {
        setTimeout(() => setRetryCount(c => c + 1), 1000 * Math.pow(2, retryCount));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, [url, retryCount]);

  if (loading) return <Spinner />;
  if (error) return <ErrorBanner message={error.message} onRetry={fetchData} />;
  return <DataView data={data} />;
}
```

**User asked for:** A spinner while loading. That's 3 lines.

**✅ Only What Was Asked**

```jsx
function DataLoader({ url }) {
  const { data, isLoading } = useFetch(url);
  if (isLoading) return <Spinner />;
  return <DataView data={data} />;
}
```

Retry, error UI, exponential backoff are speculative. Add them when the requirement actually comes up.

---

## 2. Don't Overbuild — Minimum Viable Code

### Over-abstraction

**User Request:** "Add a function to calculate discount"

**❌ Overengineered**

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

class DiscountStrategy(ABC):
    @abstractmethod
    def calculate(self, amount: float) -> float: pass

class PercentageDiscount(DiscountStrategy):
    def __init__(self, percentage: float):
        self.percentage = percentage
    def calculate(self, amount: float) -> float:
        return amount * (self.percentage / 100)

class FixedDiscount(DiscountStrategy):
    def __init__(self, fixed_amount: float):
        self.fixed_amount = fixed_amount
    def calculate(self, amount: float) -> float:
        return min(self.fixed_amount, amount)

@dataclass
class DiscountConfig:
    strategy: DiscountStrategy
    min_purchase: float = 0.0
    max_discount: float = float('inf')

class DiscountCalculator:
    def __init__(self, config: DiscountConfig):
        self.config = config
    def apply_discount(self, amount: float) -> float:
        if amount < self.config.min_purchase: return 0
        discount = self.config.strategy.calculate(amount)
        return min(discount, self.config.max_discount)

# 30+ lines of setup for a simple multiplication
```

**✅ Plain Function**

```python
def calculate_discount(amount: float, percent: float) -> float:
    """Calculate discount. percent: 0-100."""
    return amount * (percent / 100)

discount = calculate_discount(100.0, 10.0)  # $10 off
```

When to add complexity: Only when you actually need multiple discount types. Refactor then.

---

## 3. Don't Touch Unrelated Code — Surgical Edits Only

### Drive-by Refactoring

**User Request:** "Fix the bug where empty emails crash the validator"

**❌ Changes Too Much**

```diff
  def validate_user(user_data):
-     # Check email format
-     if not user_data.get('email'):
+     """Validate user data."""
+     email = user_data.get('email', '').strip()
+     
+     # Validate email
+     if not email:
          raise ValueError("Email required")
-     
-     # Basic email validation
-     if '@' not in user_data['email']:
+     if '@' not in email or '.' not in email.split('@')[1]:
          raise ValueError("Invalid email")
      
-     # Check username
-     if not user_data.get('username'):
+     # Validate username
+     username = user_data.get('username', '').strip()
+     if not username:
          raise ValueError("Username required")
+     if len(username) < 3:
+         raise ValueError("Username too short")
+     if not username.isalnum():
+         raise ValueError("Username must be alphanumeric")
      
      return True
```

Changed beyond the fix: email validation logic, comments, docstring, added username validation — all unrequested.

**✅ Only Fix the Bug**

```diff
  def validate_user(user_data):
      # Check email format
-     if not user_data.get('email'):
+     email = user_data.get('email', '')
+     if not email or not email.strip():
          raise ValueError("Email required")
      
      # Basic email validation
-     if '@' not in user_data['email']:
+     if '@' not in email:
          raise ValueError("Invalid email")
      
      # Check username
      if not user_data.get('username'):
          raise ValueError("Username required")
      
      return True
```

Only changed: the specific lines that fix empty email handling.

### Dead Code Orphan Check

After any refactor that removes imports or functions, verify no orphan references:

```bash
rg "import.*validateEmail" src/ --files-with-matches
# No other consumers → safe to delete
# Other consumers exist → leave them alone, only clean up YOUR changes
```

---

## 4. Don't Skip Verification — Test-Driven Loop

### Test-First Bug Fix

**User Request:** "The sorting breaks when there are duplicate scores"

**❌ Fixes Without Reproducing**

```python
# Immediately changes sort logic without confirming the bug
def sort_scores(scores):
    return sorted(scores, key=lambda x: (-x['score'], x['name']))
```

**✅ Reproduce First, Then Fix**

```python
# 1. Write a test that reproduces the issue
def test_sort_with_duplicate_scores():
    scores = [
        {'name': 'Alice', 'score': 100},
        {'name': 'Bob', 'score': 100},
        {'name': 'Charlie', 'score': 90},
    ]
    result = sort_scores(scores)
    assert result[0]['score'] == 100
    assert result[1]['score'] == 100
    assert result[2]['score'] == 90

# Verify: Run test 10 times → fails with inconsistent ordering

# 2. Fix with stable sort
def sort_scores(scores):
    return sorted(scores, key=lambda x: (-x['score'], x['name']))

# Verify: Test passes consistently across multiple runs
```

### Verification Commands

For every task completion claim:

```bash
npm test && npm run build
```

For refactors — capture before/after:

```bash
npm test > before.txt 2>&1
# ... refactor ...
npm test > after.txt 2>&1
diff before.txt after.txt  # should only show timing, not test results
```
