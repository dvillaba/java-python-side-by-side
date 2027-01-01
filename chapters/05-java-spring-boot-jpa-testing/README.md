# 05 · Spring Boot, JPA and testing

**Time: 1.5 h** · theory 35 min · questions 15 min · AI review 15 min · practice 25 min

Most Java job offers say "Spring Boot" in the first line, so this is where a Java interview spends its second half. The questions are practical: how does injection work, what does `@Transactional` really do, why did this endpoint send 200 queries, how do you test a controller. Interviewers are checking that you understand what the annotations do for you, because that is what you need when they stop working.

## What you should be able to do after this chapter

- Explain dependency injection and why constructor injection is preferred.
- Say what a bean is, what its default scope is, and what auto-configuration does.
- Write a REST endpoint with validation, correct status codes and central error handling.
- Explain how `@Transactional` works and name its classic traps.
- Explain the persistence context, lazy loading and the N+1 problem, and fix it.
- Choose between a unit test, `@WebMvcTest`, `@DataJpaTest` and `@SpringBootTest`.
- Recognise code written for Spring Boot 2 or 3 that no longer compiles on Spring Boot 4.

## 1. Inversion of control and dependency injection

**Inversion of control**: your classes do not create their collaborators with `new`. The Spring container creates the objects and connects them. **Dependency injection** is how it connects them: a class declares what it needs, and the container passes it in.

```java
@Service
public class OrderService {
    private final OrderRepository orders; // final: always set, never replaced

    public OrderService(OrderRepository orders) { // one constructor: @Autowired is not needed
        this.orders = orders;
    }
}
```

| | Constructor injection | Field injection (`@Autowired private ...`) |
|---|---|---|
| Fields | `final`, object is complete after `new` | Not final, `null` until Spring sets them |
| Unit test | `new OrderService(mockRepository)` | Needs Spring or reflection |
| Dependencies | Visible in the signature; ten parameters tell you the class does too much | Hidden |

The answer to give: "constructor injection, because dependencies are explicit and final and I can test the class without Spring".

## 2. Beans, scopes and configuration

A **bean** is an object that the Spring container creates and manages. You declare beans in two ways:

- **Stereotype annotations** on your classes, found by component scanning.
- **`@Bean` methods** in a `@Configuration` class, for objects you cannot annotate (library classes) or need to build by hand.

| Stereotype | For | Extra behaviour |
|---|---|---|
| `@Component` | Any bean | None |
| `@Service` | Business logic | None: it documents the role |
| `@Repository` | Data access | Translates database exceptions to Spring's `DataAccessException` |
| `@Controller` | Web controllers that return views | Handled by Spring MVC |
| `@RestController` | REST controllers | `@Controller` + `@ResponseBody`: the return value is written as JSON |

```java
@Configuration
class ClockConfig {
    @Bean
    Clock clock() { return Clock.systemUTC(); } // now any bean can ask for a Clock
}
```

**Scopes.** The default is **singleton**: one instance per container, shared by all request threads. So a bean must not keep request data in fields (chapter [04](../04-java-concurrency-jvm/README.md) explains why). `prototype` gives a new instance for every injection point; `request` and `session` give one per HTTP request or session. If two beans have the same type, choose with `@Primary` or `@Qualifier`.

## 3. Spring Boot: starters, auto-configuration, properties, profiles

A **starter** is one dependency that brings the libraries for a feature: `spring-boot-starter-webmvc` gives you Spring MVC, JSON and an embedded Tomcat. **Auto-configuration** looks at the classpath and at your properties and creates the beans you would otherwise write yourself (a `DataSource` because H2 is present, for example), and it steps back when you define your own bean of that type.

`@SpringBootApplication` combines `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan`. The scan starts at the package of that class, which is why the main class sits in the root package.

**Configuration** lives in `application.properties` or `application.yml`. Values can be overridden from outside without rebuilding: an environment variable `SERVER_PORT=9090` beats `server.port` in the file, and a command-line argument beats both. Secrets come from the environment, never from the repository.

```java
@Value("${payment.timeout:2s}") Duration timeout; // one value, with a default

@ConfigurationProperties(prefix = "payment")      // a typed group of settings: the better choice
public record PaymentProperties(String baseUrl, Duration timeout) {}
```

**Profiles** switch configuration per environment. With `spring.profiles.active=dev`, Spring also loads `application-dev.properties`, whose values win, and creates beans marked `@Profile("dev")`.

## 4. REST controllers, validation and error handling

```java
@RestController
@RequestMapping("/api/orders")
public class OrderController {
    private final OrderService orderService;

    public OrderController(OrderService orderService) { this.orderService = orderService; }

    @GetMapping("/{id}")                                  // GET /api/orders/42 -> 200
    public OrderResponse get(@PathVariable long id) { return orderService.get(id); }

    @GetMapping                                           // GET /api/orders?status=OPEN
    public List<OrderResponse> search(@RequestParam(defaultValue = "OPEN") String status) {
        return orderService.findByStatus(status);
    }

    @PostMapping                                          // POST /api/orders -> 201 + Location
    public ResponseEntity<OrderResponse> create(@Valid @RequestBody CreateOrderRequest request) {
        OrderResponse created = orderService.create(request);
        return ResponseEntity.created(URI.create("/api/orders/" + created.id())).body(created);
    }
}
```

| Piece | Reads or sets |
|---|---|
| `@PathVariable` | A part of the path: `/orders/{id}` |
| `@RequestParam` | A query parameter: `?status=OPEN` |
| `@RequestBody` | The JSON body, converted to an object by Jackson |
| `ResponseEntity` | Status, headers and body when the default 200 is not enough |

Status codes to know: **200** OK, **201** Created (with a `Location` header), **204** No Content, **400** invalid request, **401** not authenticated, **403** not allowed, **404** not found, **409** conflict, **500** a bug on the server. REST design is covered in chapter [13](../13-sql-rest-system-design/README.md).

**Validation.** Put Jakarta Validation constraints on the request DTO and `@Valid` on the parameter. Without `@Valid` the constraints are ignored. A violation never reaches your method: Spring answers 400.

```java
public record CreateOrderRequest(@NotBlank @Email String customerEmail, @Positive int quantity) {}
```

**Error handling.** Controllers do not catch exceptions. One `@RestControllerAdvice` class maps them to responses for the whole application. `ProblemDetail` is the standard error body (RFC 9457, `application/problem+json`), built into Spring since version 6.

```java
@RestControllerAdvice
public class ApiExceptionHandler {
    @ExceptionHandler(OrderNotFoundException.class)
    ProblemDetail handleNotFound(OrderNotFoundException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage());
    }
}
```

## 5. `@Transactional`

Spring wraps a bean that has `@Transactional` methods in a **proxy**. A call from another bean goes through the proxy, which opens a transaction, calls your method, and commits when it returns or rolls back when it throws. Everything below follows from "it is a proxy".

| Trap | What happens | Fix |
|---|---|---|
| **Self-invocation** | A method calls `this.other()`. The call does not pass through the proxy, so the `@Transactional` on `other()` is ignored | Move the method to another bean, or put the annotation on the outer method |
| **Non-public method** | On a `private` method the annotation is silently ignored | Use it on `public` methods. (Since Spring 6, protected and package-private methods also work with class-based proxies; `private` never does) |
| **Checked exception** | Rollback happens only for `RuntimeException` and `Error`. A checked exception **commits** | `@Transactional(rollbackFor = Exception.class)`, or throw unchecked exceptions |
| **Caught exception** | You catch the exception inside the method, the proxy sees a normal return and commits | Rethrow, or do not catch |

```java
public void importAll(List<Order> batch) {
    batch.forEach(order -> saveOne(order)); // this.saveOne(...): no proxy, annotation ignored
}

@Transactional
public void saveOne(Order order) { /* ... */ }
```

**Propagation** says what happens when a transactional method is called inside a transaction:

- `REQUIRED` (default): join the current transaction, or start one if there is none. One rollback undoes everything.
- `REQUIRES_NEW`: suspend the current transaction and run in a separate one that commits or rolls back alone. Typical use: an audit record that must survive when the business operation fails.

`@Transactional(readOnly = true)` marks a query-only method: Hibernate skips dirty checking, so reads are cheaper. Put transactions on the service layer and keep them short: no HTTP calls to other systems while a database transaction is open.

## 6. JPA and Hibernate

**JPA** (Jakarta Persistence) is the standard API; **Hibernate** is the implementation that Spring Boot uses; **Spring Data JPA** generates repositories on top.

```java
@Entity
public class Order {
    @Id @GeneratedValue
    private Long id;
    private String status;
    @Version
    private long version;                          // optimistic locking, see section 8
    @ManyToOne(fetch = FetchType.LAZY)             // EAGER is the default here: override it
    private Customer customer;
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderLine> lines = new ArrayList<>(); // LAZY by default

    protected Order() {}                           // JPA needs a no-argument constructor
}

public interface OrderRepository extends JpaRepository<Order, Long> {
    List<Order> findByStatusOrderByIdDesc(String status); // derived query: built from the name

    @Query("select o from Order o join fetch o.lines where o.customer.email = :email") // JPQL
    List<Order> findWithLines(@Param("email") String email);
}
```

You write only the interface. `save`, `findById`, `findAll` and `deleteById` are inherited, and a **derived query** is generated from the method name.

**Persistence context and dirty checking.** Inside a transaction, Hibernate keeps every entity it loads in the persistence context (a first-level cache: the same id gives the same object). Those entities are **managed**. At commit Hibernate compares each one with the state it loaded and writes an `UPDATE` for what changed. So this needs no `save`:

```java
@Transactional
public void rename(long id, String name) {
    Customer customer = customers.findById(id).orElseThrow();
    customer.setName(name); // managed entity: the UPDATE is sent at commit
}
```

`save` is for new entities, and for detached ones that come from outside the transaction.

**Lazy and eager loading.** A lazy association is loaded on first access, with an extra query. An eager one is loaded always. Defaults: `@OneToMany` and `@ManyToMany` are lazy; `@ManyToOne` and `@OneToOne` are **eager**, and most teams set them to `LAZY`.

**`LazyInitializationException`** means you touched a lazy association after the persistence context was closed, usually in a controller or while the entity is turned into JSON. The fix is to load what you need inside the transaction and return a DTO. Making everything `EAGER` is not a fix. Neither is `spring.jpa.open-in-view`, which Boot enables by default (with a warning at startup): it keeps the context open during the whole request, so lazy loading works everywhere and N+1 queries go unnoticed.

## 7. The N+1 problem

You load N parents with one query, then touch a lazy association on each: N more queries.

```java
List<Project> projects = projectRepository.findAll();   // 1 query
for (Project project : projects) {
    total += project.getTasks().size();                 // 1 query per project
}
```

With 100 projects that is 101 queries, and no test with three rows will show it. Find it by logging the SQL (`spring.jpa.show-sql=true`) or by counting statements in a test, as the practice test does.

| Fix | How | Result |
|---|---|---|
| `JOIN FETCH` | `select p from Project p left join fetch p.tasks` | 1 query |
| `@EntityGraph` | `@EntityGraph(attributePaths = "tasks")` on the repository method | 1 query |
| Batch fetching | `@BatchSize(size = 50)` on the collection, or `hibernate.default_batch_fetch_size` | 1 + N/50 queries |
| DTO projection | Select only the columns you need into a record | 1 query, no entities |

Two limits of fetch joins to mention: together with pagination, Hibernate pages in memory (and logs a warning), and you cannot fetch-join two `List` collections at once (`MultipleBagFetchException`). Batch fetching has neither problem.

## 8. Three entity design questions

**Optimistic locking with `@Version`.** Two users load the same row and both save: the second silently overwrites the first (a lost update). With a `@Version` field Hibernate sends `update ... where id = ? and version = ?` and increments the version. If no row matches, someone else changed it first and the save fails with an optimistic locking exception (`ObjectOptimisticLockingFailureException` in Spring); the API answers 409 or retries. No database lock is held. Pessimistic locking (`select ... for update`) is for short, highly contended updates.

**`equals` and `hashCode` on entities.** The generated id is `null` until the entity is saved, so a hash based on it changes while the object sits in a `HashSet` (the trap from chapter [01](../01-java-core-oop/README.md)). Do not use all fields, never include associations, and avoid Lombok's `@Data` on entities. Safe options: a business key that never changes (an ISBN, an email), or compare the id and return a constant `hashCode`.

**DTOs, not entities, in the API.** Returning an entity from a controller exposes every column (password hashes included), lets a client set fields it should not (`"admin": true`), ties your JSON to your tables, and triggers lazy loading during serialization. Map to a record in the service.

## 9. Testing

**JUnit Jupiter**: `@Test`, `@BeforeEach`, `@AfterEach`, `@ParameterizedTest` with `@ValueSource` or `@CsvSource`, `@Nested`, `@DisplayName`. Assertions in this course use AssertJ: `assertThat(x).isEqualTo(y)`, `assertThatThrownBy(...)`.

**Mockito** replaces the collaborators of the class under test:

```java
@ExtendWith(MockitoExtension.class)
class OrderServiceTest {
    @Mock OrderRepository orders;          // a fake that returns null, 0 or empty by default
    @InjectMocks OrderService service;     // built with the mocks, through its constructor

    @Test
    void unknownOrderIsRejected() {
        when(orders.findById(42L)).thenReturn(Optional.empty());          // stub
        assertThatThrownBy(() -> service.cancel(42L)).isInstanceOf(OrderNotFoundException.class);
        verify(orders, never()).save(any());                              // check the interaction
    }
}
```

| Test type | What starts | Use it for | Speed |
|---|---|---|---|
| Plain JUnit + Mockito | Nothing from Spring | Business rules in services | Milliseconds |
| `@WebMvcTest(OrderController.class)` | The web layer: controller, advice, JSON, validation. Services are replaced with `@MockitoBean` | Mappings, status codes, validation, error format | Fast |
| `@DataJpaTest` | Entities, repositories, an in-memory database. Each test rolls back | Queries and mappings | Fast |
| `@SpringBootTest` | The whole application | A few end-to-end flows | Slow |

In a `@WebMvcTest` you call the controller with `MockMvc`: `mockMvc.perform(post("/api/orders")...).andExpect(status().isCreated())`. No network port is opened.

The **test pyramid**: many unit tests, fewer slice and integration tests, very few end-to-end tests. Two points that earn credit: H2 does not behave exactly like PostgreSQL, so real projects run repository tests against the real database with Testcontainers; and a test that mocks everything proves only that the mocks were called.

## 10. What changed in Spring Boot 3 and 4

This course uses Spring Boot 4.2. Most tutorials, and a lot of what AI assistants produce, still target Boot 2 or 3.

> **Spring Boot 3** (2022, Spring Framework 6)
> - Java 17 is the minimum.
> - `javax.*` became `jakarta.*`: `jakarta.persistence`, `jakarta.validation`, `jakarta.servlet`.
>
> **Spring Boot 4** (2025, Spring Framework 7). Java 17 is still the minimum.
> - **Modular starters.** `spring-boot-starter-web` is now `spring-boot-starter-webmvc`, and each technology has its own test starter: `spring-boot-starter-webmvc-test`, `spring-boot-starter-data-jpa-test`.
> - **Test annotations moved.** `@WebMvcTest` and `@AutoConfigureMockMvc` are in `org.springframework.boot.webmvc.test.autoconfigure`; `@DataJpaTest` is in `org.springframework.boot.data.jpa.test.autoconfigure`.
> - **`@MockBean` and `@SpyBean` were removed.** Use `@MockitoBean` and `@MockitoSpyBean` from `org.springframework.test.context.bean.override.mockito`.
> - **Jackson 3.** Its packages are `tools.jackson.*` instead of `com.fasterxml.jackson.*` (the annotations kept their old package), and Boot configures a `JsonMapper`.
> - **JSpecify null-safety.** Spring's APIs declare nullability with `org.jspecify.annotations` (`@NullMarked`, `@Nullable`) instead of Spring's own annotations.

If generated code imports `javax.persistence` or uses `@MockBean`, it was written for an older Spring Boot.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Three snippets that an assistant could plausibly produce for a Spring Boot task: a controller, a transactional service and a test. Find the defects before you open the answers.

## Practice (25 min)

A small task-tracking application: projects contain tasks. Code is in [`java/src/main/java/ch05`](../../java/src/main/java/ch05), tests in [`java/src/test/java/ch05`](../../java/src/test/java/ch05). The entities, DTOs and exceptions are provided; read `Project` and `Task` first.

1. **`TaskService`**: implement `create` (load the project, reject a duplicate title, save) and `complete`. Tested by `TaskServiceTest`, a plain Mockito unit test.
2. **`TaskController`** and **`ApiExceptionHandler`**: map `POST /api/projects/{projectId}/tasks` (validated body, 201 with `Location`) and `GET /api/tasks/{id}`, and turn `NotFoundException` into a 404 problem detail. Tested by `TaskControllerTest`, a `@WebMvcTest`.
3. **`ProjectRepository.findAllWithTasks`**: change the query so that it no longer causes N+1 selects. Tested by `ProjectRepositoryTest`, a `@DataJpaTest` on H2.

Run the tests from the `java` folder, or use the Testing panel in VS Code:

```bash
cd java && mvn test -Dtest='ch05.**'
```

They fail until you implement the `TODO`s. Mockito prints a warning about a Java agent; it is harmless. To see the N+1 queries, set `showSql = true` in `ProjectRepositoryTest`. Solutions are in [`solutions/java/src/main/java/ch05`](../../solutions/java/src/main/java/ch05). Try for 25 minutes before you look.

## Summary

1. The container creates beans and injects them. Prefer constructor injection: final fields, explicit dependencies, testable with `new`.
2. Beans are singletons by default, shared by all threads, so they must be stateless.
3. Starters bring libraries; auto-configuration creates beans from the classpath and properties and steps back when you define your own.
4. Controllers are thin: `@Valid @RequestBody` for input, 201 with `Location` for creation, one `@RestControllerAdvice` with `ProblemDetail` for errors.
5. `@Transactional` is a proxy: self-invocation and private methods bypass it, and checked exceptions do not roll back by default.
6. `REQUIRED` joins the current transaction; `REQUIRES_NEW` runs in an independent one.
7. Managed entities are saved by dirty checking at commit. Touching a lazy association after the transaction gives `LazyInitializationException`.
8. N+1: one query for the parents plus one per parent. Fix with `JOIN FETCH`, `@EntityGraph` or batch fetching, and never expose entities: return DTOs.
9. `@Version` prevents lost updates without database locks. Entity `equals`/`hashCode` must not depend on a generated id that changes.
10. Test pyramid: Mockito unit tests for logic, `@WebMvcTest` and `@DataJpaTest` slices for the edges, few `@SpringBootTest`. In Boot 4 the test annotations moved and `@MockBean` is gone.

Next: [06 · Python core and the data model](../06-python-core-data-model/README.md)
