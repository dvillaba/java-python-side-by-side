package ch03;

import java.util.List;
import java.util.Map;

/**
 * Exercise 1: stream queries. Write each method as ONE stream pipeline (no loops).
 *
 * <p>No argument is ever null. {@link Order#totalCents()} is already written.
 */
public final class OrderQueries {

    private OrderQueries() {
    }

    /**
     * Total spent per customer, in cents: customer name to the sum of the totals of that
     * customer's orders. Customers without orders do not appear.
     */
    public static Map<String, Long> totalByCustomer(List<Order> orders) {
        // TODO: groupingBy with a downstream collector
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * The names of the n customers who spent the most, biggest spender first. Customers with
     * the same total are ordered alphabetically. If there are fewer than n customers, all of
     * them are returned.
     */
    public static List<String> topCustomers(List<Order> orders, int n) {
        // TODO: start from totalByCustomer(orders).entrySet().stream()
        throw new UnsupportedOperationException("TODO");
    }

    /** Every product that appears in at least one order line: no duplicates, sorted alphabetically. */
    public static List<String> productsSold(List<Order> orders) {
        // TODO: flatMap
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * Splits the orders by size. Key true: the ids of the orders whose total is at least
     * minimumCents. Key false: the ids of the other orders. Ids keep the order of the input
     * list. Both keys are always present, also when one of the lists is empty.
     */
    public static Map<Boolean, List<String>> idsBySize(List<Order> orders, long minimumCents) {
        // TODO: partitioningBy with a downstream collector
        throw new UnsupportedOperationException("TODO");
    }
}
