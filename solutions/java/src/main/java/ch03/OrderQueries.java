package ch03;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** Solution 1: stream queries. */
public final class OrderQueries {

    private OrderQueries() {
    }

    public static Map<String, Long> totalByCustomer(List<Order> orders) {
        // groupingBy(classifier, downstream): the downstream collector reduces each group.
        // Without it you get Map<String, List<Order>>.
        return orders.stream()
                .collect(Collectors.groupingBy(Order::customer, Collectors.summingLong(Order::totalCents)));
    }

    public static List<String> topCustomers(List<Order> orders, int n) {
        // A map has no stream(); stream its entry set. The comparator type is written out
        // because Java cannot infer the lambda types through a chain that ends in reversed().
        Comparator<Map.Entry<String, Long>> biggestFirst =
                Map.Entry.<String, Long>comparingByValue().reversed()
                        .thenComparing(Map.Entry.comparingByKey());
        return totalByCustomer(orders).entrySet().stream()
                .sorted(biggestFirst)
                .limit(n)
                .map(Map.Entry::getKey)
                .toList();
    }

    public static List<String> productsSold(List<Order> orders) {
        // map would give Stream<List<OrderLine>>; flatMap flattens it to Stream<OrderLine>
        return orders.stream()
                .flatMap(order -> order.lines().stream())
                .map(OrderLine::product)
                .distinct()
                .sorted()
                .toList();
    }

    public static Map<Boolean, List<String>> idsBySize(List<Order> orders, long minimumCents) {
        // partitioningBy always returns both keys; groupingBy would omit an empty group
        return orders.stream()
                .collect(Collectors.partitioningBy(
                        order -> order.totalCents() >= minimumCents,
                        Collectors.mapping(Order::id, Collectors.toList())));
    }
}
