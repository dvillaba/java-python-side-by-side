package ch01;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;

class PortParserTest {

    @Test
    void parsesValidPorts() {
        assertThat(PortParser.parse("8080")).isEqualTo(8080);
        assertThat(PortParser.parse("1")).isEqualTo(1);
        assertThat(PortParser.parse("65535")).isEqualTo(65535);
    }

    @Test
    void ignoresSurroundingWhitespace() {
        assertThat(PortParser.parse(" 443\n")).isEqualTo(443);
    }

    @Test
    void rejectsOutOfRangeAndMentionsTheInput() {
        assertThatThrownBy(() -> PortParser.parse("0"))
                .isInstanceOf(InvalidPortException.class)
                .hasMessageContaining("0");
        assertThatThrownBy(() -> PortParser.parse("70000"))
                .isInstanceOf(InvalidPortException.class)
                .hasMessageContaining("70000");
        assertThatThrownBy(() -> PortParser.parse("-5"))
                .isInstanceOf(InvalidPortException.class);
    }

    @Test
    void rejectsTextAndKeepsTheCause() {
        assertThatThrownBy(() -> PortParser.parse("http"))
                .isInstanceOf(InvalidPortException.class)
                .hasMessageContaining("http")
                .hasCauseInstanceOf(NumberFormatException.class);
    }

    @Test
    void rejectsNullAndBlank() {
        assertThatThrownBy(() -> PortParser.parse(null)).isInstanceOf(InvalidPortException.class);
        assertThatThrownBy(() -> PortParser.parse("  ")).isInstanceOf(InvalidPortException.class);
    }
}
