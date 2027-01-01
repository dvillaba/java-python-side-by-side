package ch01;

import java.util.Objects;

/**
 * Solution 1: an immutable amount of money, stored in cents to avoid floating point errors.
 *
 * <p>Interview points: final class, final fields, no setters, "changes" return a new object,
 * and equals/hashCode use exactly the same fields.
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

    public Money plus(Money other) {
        if (!currency.equals(other.currency)) {
            throw new IllegalArgumentException(
                    "Cannot add %s to %s".formatted(other.currency, currency));
        }
        return new Money(cents + other.cents, currency);
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) {
            return true;
        }
        // instanceof is false for null, so this line covers null and other types
        if (!(o instanceof Money other)) {
            return false;
        }
        return cents == other.cents && currency.equals(other.currency);
    }

    @Override
    public int hashCode() {
        return Objects.hash(cents, currency);
    }

    @Override
    public String toString() {
        return "%d.%02d %s".formatted(cents / 100, Math.abs(cents % 100), currency);
    }
}
