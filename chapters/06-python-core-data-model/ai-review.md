# Spot the AI mistake · Python core and the data model

Each snippet is the kind of code an AI assistant produces when asked for something simple. It runs, and a quick manual test passes. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 3 minutes per snippet. Write your findings down before you open the answer.

## Snippet 1 · "Write functions to add an item to a shopping cart and to compute the total"

```python
DEFAULT_DISCOUNT_PERCENT = 5


def add_item(name, price_cents, quantity=1, cart=[]):
    """Adds an item to the cart, or increases its quantity if it is already there."""
    for item in cart:
        if item["name"] is name:
            item["quantity"] += quantity
            return cart
    cart.append({"name": name, "price_cents": price_cents, "quantity": quantity})
    return cart


def cart_total(cart, discount_percent=None):
    """Total in cents after the discount, rounded down to a whole cent."""
    if not discount_percent:
        discount_percent = DEFAULT_DISCOUNT_PERCENT
    total = sum(item["price_cents"] * item["quantity"] for item in cart)
    return total * (100 - discount_percent) // 100
```

<details>
<summary>Answer</summary>

1. **Mutable default argument.** `cart=[]` is created once. Every call without a cart uses the same list, so `add_item("pen", 150)` for Ana and `add_item("book", 1200)` for Ben return the same cart with both items. In a web service this means customers see each other's items.
2. **`is` instead of `==`.** `item["name"] is name` compares identity. It passes a test written with literals, because CPython reuses equal string literals. With a name built at run time (`" PEN ".strip().lower()`, a value from a request or a database) it is false, and the cart gets a second "pen" line instead of a higher quantity.
3. **Truthiness check on a number.** `if not discount_percent` is true for `None` and also for `0`. A caller who passes `discount_percent=0` to say "no discount" silently gets the default 5 % off.

Fix: `cart=None` and `if cart is None: cart = []`; compare with `==`; test `if discount_percent is None`.

What to say in the interview: "The happy path works, but I would test three things first: two calls without a cart, a name that comes from user input, and a discount of zero. All three fail."

</details>

## Snippet 2 · "Load settings from a JSON file and fall back to the defaults"

```python
import json

DEFAULTS = {"debug": False, "db": {"host": "localhost", "port": 5432}}


def load_settings(path):
    settings = DEFAULTS.copy()
    try:
        f = open(path, encoding="utf-8")
        user = json.load(f)
        for key in user:
            if type(user[key]) == dict:
                settings[key].update(user[key])
            else:
                settings[key] = user[key]
        f.close()
    except:
        print("Could not load settings, using defaults")
    return settings
```

<details>
<summary>Answer</summary>

1. **Shallow copy of the defaults.** `DEFAULTS.copy()` copies only the outer dict; `settings["db"]` is the same object as `DEFAULTS["db"]`. After one call with `{"db": {"host": "prod-db"}}`, the module-level `DEFAULTS` contains `prod-db`, and every later call, also one for a missing file, returns it as a "default".
2. **Bare `except:` that swallows everything.** A missing file, invalid JSON, a typo in this function and even Ctrl+C all end in the same `print`. The caller cannot tell what happened, and nothing reaches the logs.
3. **Hidden crash on a new section.** If the file has a nested section that is not in the defaults (`"cache": {"ttl": 60}`), `settings[key]` raises `KeyError`. The bare `except` hides it, the message says "using defaults", and the function returns settings that are half applied: the keys before `cache` are set, the keys after it are ignored.
4. **File not closed on failure.** `f.close()` is skipped when `json.load` or the loop raises. Use `with open(...) as f:`.
5. **`type(x) == dict`.** Minor: the idiom is `isinstance(x, dict)`, which also accepts subclasses.

Fix: read the file in a `with` block, catch only what you expect, and merge into a deep copy. `deep_merge` is the function you write in the practice of this chapter.

```python
def load_settings(path):
    try:
        with open(path, encoding="utf-8") as f:
            user = json.load(f)
    except FileNotFoundError:
        return copy.deepcopy(DEFAULTS)              # no file is a normal case
    except json.JSONDecodeError as e:
        raise SettingsError(f"{path} is not valid JSON") from e
    return deep_merge(DEFAULTS, user)
```

</details>

## Snippet 3 · "Create a Point class that I can put in a set and sort"

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __lt__(self, other):
        return self.x < other.x

    def __str__(self):
        return f"({self.x}, {self.y})"
```

<details>
<summary>Answer</summary>

1. **`__eq__` without `__hash__`.** Python sets `__hash__` to `None` for this class, so `{Point(1, 2)}` raises `TypeError` (unhashable type: 'Point'). The first requirement of the prompt fails on first use. (In Java the same mistake compiles and silently keeps duplicates; in Python it fails loudly.)
2. **`__eq__` crashes on other types.** `Point(1, 2) == None` raises `AttributeError`, and so does `point in [None, point]`. It must return `NotImplemented` when `other` is not a `Point`.
3. **Ordering disagrees with equality.** `__lt__` looks only at `x`. For `Point(1, 2)` and `Point(1, 3)` all of `<`, `>` and `==` are false, so points with the same `x` keep whatever order they had. And `<=` raises `TypeError`, because only `__lt__` exists.
4. **No `__repr__`.** `print(point)` looks fine, but a list of points prints as `[<__main__.Point object at 0x...>]`, because containers use `repr`. The same happens in logs and in the debugger.

Fix: for a plain value class, let a dataclass write the methods. `frozen=True` makes it immutable and hashable, `order=True` compares `(x, y)` as a tuple.

```python
@dataclass(frozen=True, order=True)
class Point:
    x: int
    y: int
```

</details>

## The habit to build

For any Python function or class an assistant writes, ask these five questions:

1. Is there a mutable default (`=[]`, `={}`) or a module-level object that a call can change?
2. Is anything compared with `is` that should be compared with `==`?
3. Does an `if x:` or `x or default` treat a valid `0`, `""` or empty list as "missing"?
4. Is a copy shallow where the data is nested?
5. Where do errors go? A bare `except:`, `pass` and `print` are all ways of hiding them.
