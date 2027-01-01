package ch03;

import java.util.List;

/** An order of one customer. Used by {@link OrderQueries}. */
public record Order(String id, String customer, List<OrderLine> lines) {

    // Compact constructor: without the copy, the record would be only shallowly immutable.
    public Order {
        lines = List.copyOf(lines);
    }

    /** Sum of all line totals. mapToLong gives a LongStream, which has sum() built in. */
    public long totalCents() {
        return lines.stream().mapToLong(OrderLine::totalCents).sum();
    }
}
