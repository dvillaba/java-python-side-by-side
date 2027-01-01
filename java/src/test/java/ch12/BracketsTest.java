package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class BracketsTest {

    @Test
    void acceptsNestedAndSequentialBrackets() {
        assertThat(Brackets.isValid("()")).isTrue();
        assertThat(Brackets.isValid("()[]{}")).isTrue();
        assertThat(Brackets.isValid("{[()]}")).isTrue();
        assertThat(Brackets.isValid("([]{})[()]")).isTrue();
    }

    @Test
    void emptyStringIsValid() {
        assertThat(Brackets.isValid("")).isTrue();
    }

    @Test
    void rejectsWrongKind() {
        assertThat(Brackets.isValid("(]")).isFalse();
    }

    @Test
    void rejectsWrongOrder() {
        assertThat(Brackets.isValid("([)]")).isFalse();
    }

    @Test
    void rejectsBracketsThatAreNeverClosed() {
        assertThat(Brackets.isValid("(")).isFalse();
        assertThat(Brackets.isValid("(([]")).isFalse();
    }

    @Test
    void rejectsClosingBracketWithNothingOpen() {
        assertThat(Brackets.isValid("]")).isFalse();
        assertThat(Brackets.isValid("())")).isFalse();
        assertThat(Brackets.isValid(")(")).isFalse();
    }
}
