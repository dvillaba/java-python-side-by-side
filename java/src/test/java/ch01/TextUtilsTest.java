package ch01;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;

class TextUtilsTest {

    @Test
    void reversesWordOrder() {
        assertThat(TextUtils.reverseWords("the quick brown fox")).isEqualTo("fox brown quick the");
    }

    @Test
    void collapsesExtraWhitespace() {
        assertThat(TextUtils.reverseWords("  the quick \t brown   fox ")).isEqualTo("fox brown quick the");
    }

    @Test
    void singleWordIsUnchanged() {
        assertThat(TextUtils.reverseWords("hello")).isEqualTo("hello");
    }

    @Test
    void blankInputGivesEmptyString() {
        assertThat(TextUtils.reverseWords("")).isEmpty();
        assertThat(TextUtils.reverseWords("   ")).isEmpty();
    }

    @Test
    void nullIsRejected() {
        assertThatThrownBy(() -> TextUtils.reverseWords(null))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
