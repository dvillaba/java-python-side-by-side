package ch03;

/** One line of an order: a product, how many, and the price of one unit in cents. */
public record OrderLine(String product, int quantity, long unitPriceCents) {

    public long totalCents() {
        return quantity * unitPriceCents;
    }
}
