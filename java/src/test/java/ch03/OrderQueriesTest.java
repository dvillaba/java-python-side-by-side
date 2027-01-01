package ch03;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.entry;

import java.util.List;
import org.junit.jupiter.api.Test;

class OrderQueriesTest {

    private static final List<Order> ORDERS = List.of(
            new Order("o1", "ana", List.of(
                    new OrderLine("keyboard", 1, 5_000),
                    new OrderLine("mouse", 2, 1_500))),                 // 8000
            new Order("o2", "ben", List.of(
                    new OrderLine("monitor", 1, 20_000))),              // 20000
            new Order("o3", "ana", List.of(
                    new OrderLine("mouse", 1, 1_500),
                    new OrderLine("cable", 3, 500))),                   // 3000
            new Order("o4", "cleo", List.of(
                    new OrderLine("keyboard", 2, 5_000),
                    new OrderLine("cable", 2, 500))),                   // 11000
            new Order("o5", "dan", List.of(
                    new OrderLine("webcam", 1, 11_000))));              // 11000

    @Test
    void totalByCustomerSumsAllOrdersOfEachCustomer() {
        assertThat(OrderQueries.totalByCustomer(ORDERS)).containsOnly(
                entry("ana", 11_000L), entry("ben", 20_000L), entry("cleo", 11_000L), entry("dan", 11_000L));
    }

    @Test
    void totalByCustomerOfNoOrdersIsEmpty() {
        assertThat(OrderQueries.totalByCustomer(List.of())).isEmpty();
    }

    @Test
    void topCustomersAreOrderedByTotalThenByName() {
        assertThat(OrderQueries.topCustomers(ORDERS, 3)).containsExactly("ben", "ana", "cleo");
    }

    @Test
    void topCustomersReturnsEveryoneWhenThereAreFewerThanN() {
        assertThat(OrderQueries.topCustomers(ORDERS, 10)).containsExactly("ben", "ana", "cleo", "dan");
        assertThat(OrderQueries.topCustomers(ORDERS, 0)).isEmpty();
    }

    @Test
    void productsSoldAreDistinctAndSorted() {
        assertThat(OrderQueries.productsSold(ORDERS))
                .containsExactly("cable", "keyboard", "monitor", "mouse", "webcam");
    }

    @Test
    void productsSoldHandlesOrdersWithoutLines() {
        List<Order> orders = List.of(
                new Order("o1", "ana", List.of()),
                new Order("o2", "ben", List.of(new OrderLine("mouse", 1, 1_500))));

        assertThat(OrderQueries.productsSold(orders)).containsExactly("mouse");
    }

    @Test
    void idsBySizeSplitsAtTheMinimumInclusive() {
        assertThat(OrderQueries.idsBySize(ORDERS, 11_000)).containsOnly(
                entry(true, List.of("o2", "o4", "o5")),
                entry(false, List.of("o1", "o3")));
    }

    @Test
    void idsBySizeAlwaysHasBothKeys() {
        assertThat(OrderQueries.idsBySize(ORDERS, 1_000_000)).containsOnly(
                entry(true, List.of()),
                entry(false, List.of("o1", "o2", "o3", "o4", "o5")));
        assertThat(OrderQueries.idsBySize(List.of(), 1)).containsOnlyKeys(true, false);
    }
}
