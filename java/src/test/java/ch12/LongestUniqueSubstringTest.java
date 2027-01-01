package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class LongestUniqueSubstringTest {

    @Test
    void classicExamples() {
        assertThat(LongestUniqueSubstring.length("abcabcbb")).isEqualTo(3);
        assertThat(LongestUniqueSubstring.length("pwwkew")).isEqualTo(3);
    }

    @Test
    void emptyStringGivesZero() {
        assertThat(LongestUniqueSubstring.length("")).isZero();
    }

    @Test
    void singleCharacter() {
        assertThat(LongestUniqueSubstring.length("a")).isEqualTo(1);
    }

    @Test
    void allCharactersEqual() {
        assertThat(LongestUniqueSubstring.length("bbbbb")).isEqualTo(1);
    }

    @Test
    void allCharactersDifferent() {
        assertThat(LongestUniqueSubstring.length("abcdef")).isEqualTo(6);
    }

    @Test
    void windowStartNeverMovesBackwards() {
        // the second 'a' was last seen before the current window: it must not pull the start back
        assertThat(LongestUniqueSubstring.length("abba")).isEqualTo(2);
    }

    @Test
    void windowShrinksOnlyAsFarAsNeeded() {
        // after the second 'd' the window is "vdf", not "df"
        assertThat(LongestUniqueSubstring.length("dvdf")).isEqualTo(3);
    }

    @Test
    void spacesAndCaseCountAsCharacters() {
        assertThat(LongestUniqueSubstring.length("a b c")).isEqualTo(3);
        assertThat(LongestUniqueSubstring.length("aA")).isEqualTo(2);
    }
}
