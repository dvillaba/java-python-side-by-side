package ch01;

/**
 * Exercise 1: an immutable amount of money, stored in cents to avoid floating point errors.
 *
 * <p>Two Money objects are equal when they have the same cents and the same currency.
 * The class must work correctly as a key in a HashMap and as an element of a HashSet.
 */
public final class Money {

    private final long cents;
    private final String currency;

    public Money(long cents, String currency) {
        if (currency == null || currency.isBlank()) {
            throw new IllegalArgumentException("currency is required");
        }
        this.cents = cents;
        this.currency = currency;
    }

    public long cents() {
        return cents;
    }

    public String currency() {
        return currency;
    }

    /**
     * Returns a NEW Money with the sum. This object must not change.
     *
     * @throws IllegalArgumentException if the currencies differ
     */
    public Money plus(Money other) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    // TODO: override equals and hashCode (same cents and same currency means equal)

    @Override
    public String toString() {
        return "%d.%02d %s".formatted(cents / 100, Math.abs(cents % 100), currency);
    }
}
