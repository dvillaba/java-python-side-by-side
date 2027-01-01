package ch01;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class MoneyTest {

    @Test
    void equalWhenCentsAndCurrencyMatch() {
        assertThat(new Money(1050, "EUR")).isEqualTo(new Money(1050, "EUR"));
    }

    @Test
    void notEqualWhenCentsOrCurrencyDiffer() {
        assertThat(new Money(1050, "EUR")).isNotEqualTo(new Money(1051, "EUR"));
        assertThat(new Money(1050, "EUR")).isNotEqualTo(new Money(1050, "USD"));
    }

    @Test
    void equalsHandlesNullAndOtherTypes() {
        Money money = new Money(100, "EUR");
        assertThat(money.equals(null)).isFalse();
        assertThat(money.equals("1.00 EUR")).isFalse();
    }

    @Test
    void equalObjectsHaveEqualHashCodes() {
        assertThat(new Money(1050, "EUR")).hasSameHashCodeAs(new Money(1050, "EUR"));
    }

    @Test
    void worksInHashBasedCollections() {
        Set<Money> set = new HashSet<>();
        set.add(new Money(500, "EUR"));
        set.add(new Money(500, "EUR"));
        assertThat(set).hasSize(1);

        Map<Money, String> labels = new HashMap<>();
        labels.put(new Money(500, "EUR"), "five euros");
        assertThat(labels.get(new Money(500, "EUR"))).isEqualTo("five euros");
    }

    @Test
    void plusReturnsNewObjectAndLeavesOperandsUnchanged() {
        Money a = new Money(1050, "EUR");
        Money b = new Money(250, "EUR");

        Money sum = a.plus(b);

        assertThat(sum.cents()).isEqualTo(1300);
        assertThat(sum.currency()).isEqualTo("EUR");
        assertThat(sum).isNotSameAs(a);
        assertThat(a.cents()).isEqualTo(1050);
        assertThat(b.cents()).isEqualTo(250);
    }

    @Test
    void plusRejectsDifferentCurrencies() {
        assertThatThrownBy(() -> new Money(100, "EUR").plus(new Money(100, "USD")))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
