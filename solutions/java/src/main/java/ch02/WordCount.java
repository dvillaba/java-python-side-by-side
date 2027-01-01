package ch02;

/** A word and how many times it appears. Returned by {@link WordFrequency#topWords}. */
public record WordCount(String word, int count) {
}
