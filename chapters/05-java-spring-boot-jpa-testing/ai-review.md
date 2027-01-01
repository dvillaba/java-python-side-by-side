# Spot the AI mistake · Spring Boot, JPA and testing

Each snippet is the kind of code an AI assistant produces for a Spring Boot task. It looks like the tutorials it was trained on, and that is the problem: tutorials skip security, transactions are harder than the annotation suggests, and much of the training material was written for an older Spring Boot.

Set a timer for 5 minutes per snippet. Write your findings down before you open the answer.

## Snippet 1 · "Add an endpoint to register a user"

```java
@Entity
@Table(name = "users")
public class User {
    @Id @GeneratedValue
    private Long id;
    private String email;
    private String password;
    private boolean admin;
    // getters and setters
}

@RestController
@RequestMapping("/users")
public class UserController {

    @Autowired
    private UserRepository userRepository;

    @PostMapping
    public User register(@RequestBody User user) {
        if (userRepository.findByEmail(user.getEmail()) != null) {
            throw new RuntimeException("Email already registered");
        }
        return userRepository.save(user);
    }
}
```

<details>
<summary>Answer</summary>

It works in a demo: post an email and a password, get the user back. Almost everything else is wrong.

1. **The entity is the request body (mass assignment).** The client controls every field. `{"email": "eve@example.com", "password": "x", "admin": true}` creates an administrator. Worse, a body with the `id` of an existing user makes `save` update that row: one request overwrites another user's email and password.
2. **The entity is the response.** The JSON contains the `password` field.
3. **The password is stored as it arrives**, in plain text. It must be hashed with a password encoder (BCrypt or Argon2) before saving.
4. **No validation.** There is no `@Valid` and no constraint: an empty email, or a body with no password, is saved.
5. **Wrong status codes.** A successful creation returns 200 instead of 201 with a `Location` header. A duplicate throws a bare `RuntimeException`, which the client sees as 500, a server error, instead of 409.
6. **The uniqueness check is a race.** Two requests with the same email can both pass `findByEmail` and both save. Only a unique constraint on the column guarantees it; the check is just for a friendly message.
7. **Field injection, and a repository in the controller.** The class cannot be built in a unit test without Spring, and the business rule sits in the web layer with no transaction around the check and the save.

Fix: a request DTO and a response DTO, validation, a service with constructor injection, and a specific exception mapped to 409 in a `@RestControllerAdvice`.

```java
public record RegisterUserRequest(@NotBlank @Email String email, @NotBlank @Size(min = 12) String password) {}
public record UserResponse(Long id, String email) {}

@PostMapping
public ResponseEntity<UserResponse> register(@Valid @RequestBody RegisterUserRequest request) {
    UserResponse created = userService.register(request); // hashes the password, admin is always false
    return ResponseEntity.created(URI.create("/users/" + created.id())).body(created);
}
```

What to say in the interview: "I would send `admin: true` in the body as my first test."

</details>

## Snippet 2 · "Place an order. Write an audit record that is kept even if the order fails"

```java
@Service
public class OrderService {

    private final OrderRepository orders;
    private final AuditRepository audits;
    private final PaymentClient payments;

    public OrderService(OrderRepository orders, AuditRepository audits, PaymentClient payments) {
        this.orders = orders;
        this.audits = audits;
        this.payments = payments;
    }

    @Transactional
    public Order placeOrder(Order order) throws PaymentException {
        audit("Placing order for " + order.getCustomerEmail());
        Order saved = orders.save(order);
        payments.charge(saved); // remote call, throws PaymentException when the card is declined
        return saved;
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void audit(String message) {
        audits.save(new AuditRecord(message));
    }
}
```

`PaymentException` is a checked exception (`extends Exception`).

<details>
<summary>Answer</summary>

The annotations say the right things. The behaviour is different, because `@Transactional` is implemented by a proxy.

1. **Self-invocation: `REQUIRES_NEW` is ignored.** `placeOrder` calls `audit` on `this`, not through the Spring proxy, so no new transaction starts. The audit record is written in the order's transaction and disappears with it on rollback. That is the opposite of the requirement.
2. **A checked exception does not roll back.** `PaymentException` extends `Exception`, and by default Spring rolls back only for `RuntimeException` and `Error`. When the card is declined, the transaction **commits**: the database now has an order that was never paid.
3. **A remote call inside the transaction.** While the payment service answers, the transaction holds a database connection and its locks; a slow payment provider can exhaust the connection pool. It also cannot be undone by a rollback: if the commit fails after a successful charge, the customer has paid for an order that does not exist.

Points 1 and 2 hide each other in a quick manual test: the payment fails, the audit record is there, and it looks as if the feature works. It is there only because nothing was rolled back.

Fix for 1 and 2: move the audit method to its own bean, so the call passes through a proxy, and state the rollback rule.

```java
@Service
public class AuditService {
    // constructor with AuditRepository

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void record(String message) {
        audits.save(new AuditRecord(message));
    }
}

// in OrderService, with AuditService injected
@Transactional(rollbackFor = PaymentException.class)
public Order placeOrder(Order order) throws PaymentException {
    auditService.record("Placing order for " + order.getCustomerEmail()); // own transaction, survives
    Order saved = orders.save(order);
    payments.charge(saved);
    return saved;
}
```

For 3, say how you would design it: save the order as `PENDING` and commit, call the payment service outside any transaction with an idempotency key, then mark the order `PAID` or `FAILED` in a second short transaction.

</details>

## Snippet 3 · "Write a test for the create-task endpoint" (in this course's project, Spring Boot 4)

```java
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
// ... JUnit, Mockito and MockMvc imports

@SpringBootTest
@AutoConfigureMockMvc
class TaskControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private TaskService taskService;

    @Test
    void createTask() throws Exception {
        when(taskService.create(anyLong(), any()))
                .thenReturn(new TaskResponse(1L, "Write tests", false, 7L));

        mockMvc.perform(post("/api/projects/7/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\": \"Write tests\"}"))
                .andExpect(status().is2xxSuccessful());
    }
}
```

<details>
<summary>Answer</summary>

1. **It does not compile here.** Two of the imports exist only up to Spring Boot 3. In Boot 4 `@MockBean` was removed: the replacement is `@MockitoBean` in `org.springframework.test.context.bean.override.mockito`. `@AutoConfigureMockMvc` moved to `org.springframework.boot.webmvc.test.autoconfigure`. An assistant cannot see your `pom.xml` unless you show it; when imports do not resolve, check the version before you "fix" the dependencies.
2. **`@SpringBootTest` for one controller.** It starts the whole application, including JPA and the database, to test a class that needs neither. `@WebMvcTest(TaskController.class)` starts only the web layer and is the tool for this job.
3. **Only the happy path.** Nothing checks a blank title (400), an unknown project (404) or a duplicate title (409). Those are the cases where controllers and exception handlers are usually wrong.
4. **The assertion accepts almost anything.** `is2xxSuccessful()` passes for 200 when the contract says 201. The `Location` header and the JSON body are not checked.
5. **The stub accepts any arguments.** With `anyLong(), any()` the test passes even if the controller sends the wrong project id or ignores the request body.

A better version is [`TaskControllerTest`](../../java/src/test/java/ch05/TaskControllerTest.java) in the practice code: a `@WebMvcTest`, exact arguments in the stub, status, `Location` and body asserted, and one test per error case.

What to say in the interview: "This test would still pass if I deleted half of the controller. I want a test that fails when the behaviour changes."

</details>

## The habit to build

For any Spring code an assistant writes, ask these five questions:

1. Which Spring Boot version is this written for? Look at the imports: `javax.*`, `@MockBean` and old test packages are signs of an older one.
2. Does an entity cross the API boundary, in or out? What could a client set, and what could it read?
3. Where does the transaction start and end, is the call going through the proxy, and which exceptions roll it back?
4. How many SQL statements does this send for 100 rows?
5. Do the tests cover the error paths, and would they fail if the code were wrong?
