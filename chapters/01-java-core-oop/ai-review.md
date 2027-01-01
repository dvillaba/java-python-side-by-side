# Spot the AI mistake · Java core and OOP

Each snippet is the kind of code an AI assistant produces when asked for something simple. It compiles and looks reasonable. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 5 minutes per snippet. Write your findings down before you open the answer.

## Snippet 1 · "Create a Customer class I can use in a HashSet"

```java
public class Customer {
    private String email;
    private String name;

    public Customer(String email, String name) {
        this.email = email;
        this.name = name;
    }

    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    public String getName() { return name; }

    @Override
    public boolean equals(Object o) {
        Customer other = (Customer) o;
        return this.email == other.email;
    }
}
```

<details>
<summary>Answer</summary>

1. **No `hashCode`.** `equals` is overridden but `hashCode` is not, so two equal customers land in different buckets and `HashSet` keeps both. This breaks the one requirement in the prompt.
2. **Strings compared with `==`.** `this.email == other.email` compares references. It passes a quick test with literals and fails with emails read from a database or request.
3. **Unsafe cast.** `(Customer) o` throws `ClassCastException` for another type and `NullPointerException` for `null`. `equals` must return `false` in both cases.
4. **Mutable key field.** `setEmail` changes the field that defines equality. If the email changes while the customer is in a `HashSet`, the set can no longer find it.

Fix: make `email` final and remove the setter, use `instanceof Customer other`, compare with `Objects.equals` or `email.equals`, and add `hashCode` based on `email`. Or write `record Customer(String email, String name)` and override `equals`/`hashCode` only if equality should ignore `name`.

What to say in the interview: "It compiles, but the test I would write first, adding two customers with the same email to a set and checking the size is 1, fails."

</details>

## Snippet 2 · "Read the first line of a config file"

```java
public static String readFirstLine(String path) {
    BufferedReader reader = null;
    try {
        reader = new BufferedReader(new FileReader(path));
        String line = reader.readLine();
        reader.close();
        return line;
    } catch (Exception e) {
        e.printStackTrace();
        return null;
    } finally {
        if (reader == null) {
            return "";
        }
    }
}
```

<details>
<summary>Answer</summary>

1. **Resource leak.** If `readLine` throws, `close` is never called. Use try-with-resources.
2. **Swallowed exception.** `catch (Exception e)` catches everything, prints a stack trace and continues. The caller cannot tell "file missing" from "file empty".
3. **Returns `null` as an error signal.** Every caller now needs a null check that nothing forces them to write.
4. **`return` inside `finally`.** It overrides the value returned by `try` or `catch` and would hide any exception. Here it also makes the result inconsistent: `""` when the file cannot be opened, `null` when reading fails.
5. **Too broad a catch.** Only `IOException` is expected; catching `Exception` also hides bugs such as `NullPointerException` when `path` is null.

Fix:

```java
public static String readFirstLine(Path path) throws IOException {
    try (BufferedReader reader = Files.newBufferedReader(path)) {
        return reader.readLine(); // null only when the file is empty, documented
    }
}
```

Or return `Optional<String>` and wrap `IOException` in `UncheckedIOException` if the project avoids checked exceptions.

</details>

## The habit to build

For any class an assistant writes, ask these four questions:

1. Does it override `equals` without `hashCode`, or compare objects with `==`?
2. What happens with `null` and with an unexpected type?
3. Is every resource closed on the failure path, not only on the happy path?
4. Where do errors go? Empty `catch`, `printStackTrace` and `return null` are all ways of hiding them.
