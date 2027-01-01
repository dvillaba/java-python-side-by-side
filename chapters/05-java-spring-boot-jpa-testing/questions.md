# Interview questions · Spring Boot, JPA and testing

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What are inversion of control and dependency injection?

Inversion of control means that the framework, not my code, creates the objects and connects them. Dependency injection is the mechanism: a class declares its dependencies, usually as constructor parameters, and the Spring container supplies them. The result is loosely coupled classes that I can test by passing in fakes.

**Follow-up:** Constructor or field injection? Constructor. The fields can be final, the dependencies are visible, and I can create the object in a unit test with `new`. Field injection hides dependencies and needs Spring or reflection to test.

### 2. What is a bean, and what is the default scope?

A bean is an object that the Spring container creates, wires and manages. The default scope is singleton: one instance per application context, shared by all threads, so beans should be stateless. Other scopes are prototype, a new instance each time, and request or session in web applications.

**Follow-up:** `@Component` vs `@Service` vs `@Repository`? All three register a bean. `@Service` only documents the role; `@Repository` also translates persistence exceptions into Spring's `DataAccessException` hierarchy.

**Follow-up:** `@Component` vs `@Bean`? `@Component` goes on my own class and is found by scanning. `@Bean` goes on a method in a `@Configuration` class and is how I register objects from libraries or objects that need construction code.

### 3. What does Spring Boot add to Spring?

Starters, auto-configuration and an embedded server. A starter is one dependency that brings a consistent set of libraries. Auto-configuration creates the usual beans based on what is on the classpath and in the properties, and steps back when I define my own. So an application runs with almost no configuration, as a single jar.

**Follow-up:** What is inside `@SpringBootApplication`? `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan` of the package of that class.

**Follow-up:** How do you configure different environments? Properties in `application.properties`, overridden by profile files such as `application-prod.properties`, by environment variables and by command-line arguments. Secrets come from the environment.

### 4. How do you build a REST endpoint that creates a resource?

A `@RestController` method with `@PostMapping`, a request DTO annotated with `@Valid @RequestBody`, and a `ResponseEntity` with status 201, a `Location` header that points to the new resource, and the created resource as body. The controller only translates HTTP to a service call; the rules are in the service.

**Follow-up:** `@PathVariable` vs `@RequestParam`? A path variable is part of the URL path and identifies the resource: `/orders/42`. A request parameter is in the query string and filters or pages: `/orders?status=OPEN`.

### 5. How do you validate input and handle errors?

Constraints such as `@NotBlank` or `@Size` on the request DTO, and `@Valid` on the controller parameter; a violation becomes a 400 before my method runs. For errors I use one `@RestControllerAdvice` class with `@ExceptionHandler` methods that map my exceptions to status codes, and I return `ProblemDetail`, the standard `application/problem+json` body.

**Follow-up:** What must not be in an error response? Stack traces, SQL and internal messages. The client gets a stable message; the details go to the log.

### 6. How does `@Transactional` work?

Spring creates a proxy around the bean. When another bean calls a transactional method, the proxy starts a transaction, calls the real method, and commits when it returns or rolls back when it throws a runtime exception. Because it is a proxy, it only works for calls that come from outside the bean.

**Follow-up:** What is the self-invocation problem? A method that calls another method of the same class calls `this`, not the proxy, so the `@Transactional` of the second method is ignored. I move that method to another bean, or put the annotation on the outer method.

**Follow-up:** Does a checked exception roll back? Not by default. Only `RuntimeException` and `Error` do. I set `rollbackFor`, or use unchecked exceptions.

### 7. `REQUIRED` vs `REQUIRES_NEW`?

`REQUIRED`, the default, joins the transaction that is already running or starts one; everything commits or rolls back together. `REQUIRES_NEW` suspends the current transaction and runs in its own, which commits or rolls back independently. I use it for things like an audit entry that must be stored even if the main operation fails.

**Follow-up:** What does `readOnly = true` do? It tells Spring and Hibernate that the method only reads. Hibernate skips dirty checking and flushing, which saves work, and it documents the intent.

### 8. What is the persistence context? What is dirty checking?

The persistence context is the set of entities that Hibernate manages during a transaction; it is also a first-level cache, so loading the same id twice gives the same object. At commit Hibernate compares each managed entity with its loaded state and writes an UPDATE for the ones that changed. That is dirty checking, and it is why I do not need to call `save` after changing a managed entity.

### 9. Lazy vs eager loading? What is a `LazyInitializationException`?

Lazy means the association is loaded when it is first accessed; eager means it is always loaded with the owner. Collections are lazy by default, and `@ManyToOne` and `@OneToOne` are eager by default, which most teams change to lazy. The exception appears when code touches a lazy association after the persistence context is closed, for example in the controller. I fix it by loading what I need inside the transaction and returning a DTO.

### 10. What is the N+1 problem and how do you fix it?

One query loads N entities, and then accessing a lazy association on each one sends N more queries. It is invisible with test data and slow in production. I fix it with a `JOIN FETCH` query or an `@EntityGraph`, which load the association in the same query, or with batch fetching, which loads it for many parents at once.

**Follow-up:** How do you detect it? I log the SQL in development and look for repeated selects, and for important queries I assert the number of statements in a repository test.

**Follow-up:** Why not make the association eager? Then it is loaded on every query, even where it is not needed, and for a list of entities Hibernate still loads it one by one unless the query fetches it.

### 11. What is optimistic locking?

A way to prevent lost updates without holding database locks. The entity has a `@Version` column; every UPDATE includes `where version = ?` and increments it. If another transaction changed the row first, no row matches and Hibernate throws an optimistic locking exception, which the application turns into a retry or a 409.

**Follow-up:** When would you use pessimistic locking? When conflicts are frequent and a retry is expensive: `select ... for update` makes the second transaction wait.

### 12. Why should a controller not return JPA entities?

An entity is the database model, not the API contract. Returning it exposes every field, including internal ones; accepting it as input lets a client set fields it should not control; serialization can trigger lazy loading or endless recursion on bidirectional relations; and every table change becomes an API change. I map to DTOs, usually records, in the service.

### 13. How do you test a Spring Boot application?

Mostly with plain unit tests: JUnit and Mockito, no Spring context, for the business rules in services. For the edges I use slices: `@WebMvcTest` with `MockMvc` for controllers, with the service mocked, and `@DataJpaTest` for repositories and queries. A few `@SpringBootTest` tests check that everything works together.

**Follow-up:** Why not `@SpringBootTest` everywhere? It starts the whole context, so it is slow and a failure is harder to locate. That is the test pyramid: many fast tests at the bottom, few slow ones at the top.

**Follow-up:** `mock` vs `spy`? A mock is a complete fake whose methods do nothing unless stubbed. A spy wraps a real object and calls the real methods unless stubbed.

### 14. What do `when`/`thenReturn` and `verify` do in Mockito?

`when(mock.method(args)).thenReturn(value)` stubs a call: it defines what the mock returns. `verify(mock).method(args)` checks afterwards that the call happened, and `verify(mock, never())` that it did not. I assert on results first and use `verify` for side effects that have no visible result, such as sending an email.

### 15. What changed in Spring Boot 3 and 4 that affects daily work?

Boot 3 moved to Java 17 and from `javax` to `jakarta` packages. Boot 4, on Spring Framework 7, split the starters into modules, for example `spring-boot-starter-webmvc` with its own test starter, moved test annotations such as `@WebMvcTest` and `@DataJpaTest` to new packages, removed `@MockBean` in favour of `@MockitoBean`, and uses Jackson 3 and JSpecify nullability annotations. I mention it because code from older tutorials and from AI assistants often does not compile on the current version.
