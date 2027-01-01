# Cheatsheet · Spring Boot, JPA and testing

## Dependency injection

```java
@Service
public class OrderService {
    private final OrderRepository orders;
    public OrderService(OrderRepository orders) { this.orders = orders; } // no @Autowired needed
}
```

- Constructor injection: `final` fields, explicit dependencies, testable with `new`.
- Field injection (`@Autowired private ...`): hidden dependencies, needs Spring or reflection in tests.

## Beans

| Annotation | Role |
|---|---|
| `@Component` | Generic bean |
| `@Service` | Business logic |
| `@Repository` | Data access, translates database exceptions |
| `@Controller` / `@RestController` | Web / REST (`@Controller` + `@ResponseBody`) |
| `@Configuration` + `@Bean` | Beans built in code (library classes) |
| `@Primary`, `@Qualifier("name")` | Choose between beans of the same type |

| Scope | Instances |
|---|---|
| `singleton` (default) | One per container, shared by all threads: keep it stateless |
| `prototype` | A new one per injection or lookup |
| `request` / `session` | One per HTTP request / session |

## Spring Boot

- `@SpringBootApplication` = `@Configuration` + `@EnableAutoConfiguration` + `@ComponentScan` (its package and below).
- Starter: one dependency per feature. Auto-configuration: beans from classpath and properties; your own bean wins.
- Property precedence: command line > environment variables > `application-{profile}.properties` > `application.properties`.
- `SERVER_PORT` (environment) maps to `server.port`.
- `@Value("${key:default}")` for one value; `@ConfigurationProperties(prefix = "x")` for a typed group.
- Profiles: `spring.profiles.active=dev`, `application-dev.properties`, `@Profile("dev")`.

## REST

| Annotation | Meaning |
|---|---|
| `@GetMapping`, `@PostMapping`, `@PutMapping`, `@PatchMapping`, `@DeleteMapping` | HTTP method + path |
| `@PathVariable` | `/orders/{id}` |
| `@RequestParam` | `?status=OPEN` |
| `@RequestBody` | JSON body → object |
| `@Valid` | Run Jakarta Validation on the parameter |
| `@ResponseStatus(HttpStatus.NO_CONTENT)` | Fixed status for a method |

```java
return ResponseEntity.created(URI.create("/api/orders/" + id)).body(dto); // 201 + Location

@RestControllerAdvice
class ApiExceptionHandler {
    @ExceptionHandler(NotFoundException.class)
    ProblemDetail notFound(NotFoundException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage());
    }
}
```

| Status | When |
|---|---|
| 200 / 201 / 204 | OK / created (+ `Location`) / success with no body |
| 400 | Validation failed, unreadable JSON |
| 401 / 403 | Not authenticated / not allowed |
| 404 / 409 | Not found / conflict (duplicate, stale version) |
| 500 | Unhandled exception |

Constraints: `@NotNull`, `@NotBlank`, `@Size(max = 100)`, `@Email`, `@Positive`, `@Min`, `@Max`, `@Pattern`.

## @Transactional

| Fact | Consequence |
|---|---|
| Implemented by a proxy | `this.method()` bypasses it (self-invocation) |
| Needs a proxied call | Ignored on `private` methods |
| Rolls back on `RuntimeException` and `Error` | Checked exception commits unless `rollbackFor` |
| Exception must leave the method | Catching it inside means commit |
| `REQUIRED` (default) | Join the current transaction or start one |
| `REQUIRES_NEW` | Suspend the current one, run independently |
| `readOnly = true` | No dirty checking, cheaper reads |

Service layer owns the transaction. No remote calls inside it.

## JPA

| Term | Meaning |
|---|---|
| Entity | `@Entity` class with `@Id`, mapped to a table, no-argument constructor |
| Persistence context | First-level cache of one transaction; its entities are managed |
| Dirty checking | Changes to managed entities are written at commit, no `save` |
| Derived query | `findByStatusAndCustomerEmail(...)`, built from the method name |
| `@Query` | JPQL written by hand |
| `mappedBy` | Marks the inverse side; the other side owns the foreign key |
| `@Version` | Optimistic locking: `where version = ?`, fails instead of overwriting |

| Association | Default fetch |
|---|---|
| `@OneToMany`, `@ManyToMany` | LAZY |
| `@ManyToOne`, `@OneToOne` | EAGER (set `fetch = FetchType.LAZY`) |

- `LazyInitializationException`: lazy association touched after the transaction ended. Load it inside, return a DTO.
- `spring.jpa.open-in-view=false`: do not keep the context open in the web layer.

## N+1

| Fix | Code |
|---|---|
| Fetch join | `@Query("select p from Project p left join fetch p.tasks")` |
| Entity graph | `@EntityGraph(attributePaths = "tasks")` |
| Batch fetching | `@BatchSize(size = 50)` / `hibernate.default_batch_fetch_size=50` |
| Projection | Select into a DTO record |

Detect: `spring.jpa.show-sql=true`, or count statements in a test.

## Entities

- `equals`/`hashCode`: business key, or id with a constant `hashCode`. Never all fields, never associations.
- Do not return entities from controllers: map to DTO records.

## Testing

| Annotation | Loads | Mock the rest with |
|---|---|---|
| none (`@ExtendWith(MockitoExtension.class)`) | Nothing | `@Mock`, `@InjectMocks` |
| `@WebMvcTest(X.class)` | Web layer + `MockMvc` | `@MockitoBean` |
| `@DataJpaTest` | JPA + in-memory database, rolls back | - |
| `@SpringBootTest` | Everything | `@MockitoBean` if needed |

```java
when(repo.findById(1L)).thenReturn(Optional.of(order));   // stub
verify(repo).save(any(Order.class));                      // interaction
verify(repo, never()).delete(any());

mockMvc.perform(post("/api/orders").contentType(MediaType.APPLICATION_JSON).content(json))
        .andExpect(status().isCreated())
        .andExpect(header().string("Location", endsWith("/api/orders/1")))
        .andExpect(jsonPath("$.id").value(1));
```

JUnit Jupiter: `@Test`, `@BeforeEach`, `@AfterEach`, `@ParameterizedTest`, `@Nested`, `@DisplayName`.

## Old vs current (Spring Boot 4)

| Old (Boot 2 or 3) | Current |
|---|---|
| `javax.persistence`, `javax.validation` (Boot 2) | `jakarta.persistence`, `jakarta.validation` |
| `spring-boot-starter-web` | `spring-boot-starter-webmvc` |
| `@MockBean`, `@SpyBean` | `@MockitoBean`, `@MockitoSpyBean` (`org.springframework.test.context.bean.override.mockito`) |
| `org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest` | `org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest` |
| `org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest` | `org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest` |
| `com.fasterxml.jackson.databind.ObjectMapper` | `tools.jackson.databind.json.JsonMapper` (Jackson 3) |
| `org.springframework.lang.Nullable` | `org.jspecify.annotations.Nullable` |
