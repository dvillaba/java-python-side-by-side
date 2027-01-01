# Lab 1 · Review a generated pull request

This is the "review of AI code" interview format. The pull request below was produced by a coding assistant for a Spring Boot service that manages invoices. It compiles, the build is green, and the description is confident.

**Your task (15 minutes):**

1. Read the description and the diff (12 min). Write down every problem you find.
2. Rank your findings: *blocker* (must not be merged), *major* (fix before merge), *minor*.
3. Write the review comment you would post: three or four lines, most serious finding first.

There are eleven planted defects. Finding seven, including the three blockers, is a strong result.

Context you are given: every request is authenticated; `@AuthenticationPrincipal AppUser user` gives the logged-in user, and `user.customerId()` is the customer that user belongs to. A user must only see the invoices of their own customer.

---

## PR #482 · Add CSV export of a customer's invoices

> **Description (generated)**
>
> Adds `GET /api/customers/{customerId}/invoices/export` which returns the customer's invoices as CSV, optionally filtered by status.
>
> - Efficient single-query implementation, O(1) database round trips
> - Fully secure: uses Spring Security and parameter validation
> - Comprehensive tests added, all tests pass
> - Small cleanup in `InvoiceService`

### `pom.xml`

```diff
     <dependency>
       <groupId>org.springframework.boot</groupId>
       <artifactId>spring-boot-starter-data-jpa</artifactId>
     </dependency>
+    <dependency>
+      <groupId>org.springframework.boot</groupId>
+      <artifactId>spring-boot-starter-csv</artifactId>
+    </dependency>
```

### `InvoiceExportController.java` (new file)

```diff
+@RestController
+@RequestMapping("/api/customers/{customerId}/invoices")
+public class InvoiceExportController {
+
+    private static final String STORAGE_API_KEY = "prod-storage-9f8a7b6c5d4e3f2a";
+
+    @Autowired
+    private InvoiceExportService exportService;
+
+    @GetMapping(value = "/export", produces = "text/csv")
+    public ResponseEntity<String> export(@PathVariable Long customerId,
+                                         @RequestParam(required = false) String status,
+                                         @AuthenticationPrincipal AppUser user) {
+        try {
+            String csv = exportService.exportCsv(customerId, status);
+            return ResponseEntity.ok(csv);
+        } catch (Exception e) {
+            return ResponseEntity.ok("");
+        }
+    }
+}
```

### `InvoiceExportService.java` (new file)

```diff
+@Service
+public class InvoiceExportService {
+
+    @PersistenceContext
+    private EntityManager entityManager;
+
+    public String exportCsv(Long customerId, String status) {
+        String sql = "SELECT * FROM invoice WHERE customer_id = " + customerId;
+        if (status != null) {
+            sql += " AND status = '" + status + "'";
+        }
+        List<Invoice> invoices = entityManager.createNativeQuery(sql, Invoice.class).getResultList();
+
+        String csv = "number,customer,lines,total\n";
+        for (Invoice invoice : invoices) {
+            double total = 0;
+            for (InvoiceLine line : invoice.getLines()) {   // lines are mapped LAZY
+                total += line.getQuantity() * line.getUnitPrice().doubleValue();
+            }
+            csv += invoice.getNumber() + ","
+                    + invoice.getCustomer().getName() + ","
+                    + invoice.getLines().size() + ","
+                    + total + "\n";
+        }
+        return csv;
+    }
+}
```

### `InvoiceService.java`

```diff
 @Service
 public class InvoiceService {

-    @Transactional
     public void markPaid(Long invoiceId, Payment payment) {
         Invoice invoice = invoiceRepository.findById(invoiceId).orElseThrow();
         invoice.setStatus(InvoiceStatus.PAID);
         paymentRepository.save(payment);
         ledgerRepository.save(LedgerEntry.forPayment(invoice, payment));
     }
```

### `InvoiceExportControllerTest.java` (new file)

```diff
+@WebMvcTest(InvoiceExportController.class)
+class InvoiceExportControllerTest {
+
+    @Autowired
+    private MockMvc mockMvc;
+
+    @MockitoBean
+    private InvoiceExportService exportService;
+
+    @Test
+    @WithMockUser
+    void exportReturnsOk() throws Exception {
+        when(exportService.exportCsv(any(), any())).thenReturn("number,customer,lines,total\n");
+
+        mockMvc.perform(get("/api/customers/1/invoices/export"))
+                .andExpect(status().isOk());
+    }
+}
```

---

<details>
<summary>Answer key</summary>

### Blockers

1. **Missing authorisation (broken access control).** The controller receives `user` and never uses it. Any logged-in user can export any customer's invoices by changing `customerId` in the URL. Fix: compare `user.customerId()` with the path variable and return 403 (or 404), or take the customer from the principal and remove it from the path. This is the most common serious defect in generated endpoints: authentication is present, authorisation is not.

2. **SQL injection.** `status` is concatenated into the SQL string. `?status=' OR '1'='1` returns every status; worse payloads are possible. `customerId` is a `Long`, so that part is safe by type, but the pattern is wrong. Fix: a repository method or a parameterised query (`WHERE i.customer.id = :customerId AND i.status = :status`), and make `status` an enum so that invalid values are rejected with 400.

3. **Hardcoded secret.** `STORAGE_API_KEY` is a live-looking credential committed to the repository, and it is not even used. Fix: remove it; if it is real, it must be rotated, because it is now in the Git history. Secrets come from configuration or a secret manager.

### Major

4. **Invented dependency.** `spring-boot-starter-csv` is not a Spring Boot starter. Either the build fails, or, worse, someone has registered a package with that name. Nothing in the diff uses a CSV library anyway. Fix: remove it; if a CSV library is needed, choose a real one (for example Apache Commons CSV) and check it in the registry.

5. **Errors hidden as success.** `catch (Exception e) { return ResponseEntity.ok(""); }` turns every failure, including a database outage and the injection errors above, into `200 OK` with an empty file. The customer gets an empty export and nobody is alerted. Fix: remove the `try`/`catch` and let the global exception handler produce a 4xx or 5xx response and a log entry.

6. **N+1 queries, and the description claims the opposite.** `invoice.getLines()` is lazy, so every invoice triggers one more query for its lines (and the first `getCustomer()` another): N + 2 round trips for N invoices, not "O(1)". Fix: fetch with `JOIN FETCH` or an `@EntityGraph`, or select a projection with exactly the columns needed. Also `SELECT *` loads every column, and there is no limit: a customer with 200,000 invoices is loaded into memory at once.

7. **Unrelated and dangerous change.** Removing `@Transactional` from `markPaid` is not a cleanup. The method writes three things. Without a transaction, a failure after the payment is saved leaves a payment without a ledger entry, and the status change is lost: `setStatus` is written by dirty checking, which only happens when a transaction commits. It also has nothing to do with the export. Fix: revert it. Unrequested changes in working code are a reason to reject a pull request by themselves.

8. **The test proves nothing.** The service is mocked, and the only assertion is `status().isOk()`, which, thanks to defect 5, is returned even when everything fails. No test for another customer's id, for the status filter, for a failure, or for the CSV content. "Comprehensive tests" is false. Fix: at least an authorisation test (403 for another customer), a content test, and a repository or service test with real data.

### Minor

9. **Money as `double`.** Totals are summed in floating point: `0.1 + 0.2` problems and values such as `1234.5600000000001` in a financial export. Fix: `BigDecimal` with an explicit scale and rounding mode.

10. **CSV is built by hand without escaping.** A customer called `Smith, Jones & Co` shifts the columns, and a name starting with `=` can execute as a formula when the file is opened in a spreadsheet (CSV injection). Fix: a CSV library, or proper quoting. String concatenation in a loop is also quadratic; use `StringBuilder`.

11. **Field injection.** `@Autowired` on a private field hides dependencies and makes the class hard to test without Spring. Constructor injection is the current idiom.

### The description

Every one of its four claims is wrong or misleading: not one query, not secure, not comprehensive tests, and not a small cleanup. A generated description is marketing until you have checked it.

### A good review comment

> Requesting changes. Three blockers: (1) no check that the caller belongs to `customerId`, so any user can export any customer's invoices; (2) `status` is concatenated into SQL, which is injectable; (3) a credential is hardcoded and must be removed and rotated. Also: the new dependency does not exist, errors are returned as 200 with an empty body, the loop is N+1, and the `@Transactional` removal in `InvoiceService` is unrelated and unsafe, please revert it. The test only checks a mocked 200; I would like to see an authorisation test and a content test. Happy to pair on it.

Notice the order: security first, then correctness, then performance, then style. And it says what to do next.

</details>

## The habit to build

For any generated change, in this order:

1. **Who may call this, and is that checked?** Authentication is not authorisation.
2. **Where does each external input end up?** In SQL, a shell command, a file path, a template?
3. **What happens when it fails?** Where does the error go, and what does the caller see?
4. **What did it change that nobody asked for?** Read the whole diff, including the "cleanup".
5. **Do the tests fail when the code is wrong?** If everything is mocked and only the status is asserted, they do not.
6. **Is every claim in the description true?** Check the number of queries, the dependencies, the complexity.
