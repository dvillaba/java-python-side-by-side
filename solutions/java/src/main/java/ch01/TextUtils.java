package ch01;

/** Solution 2: string handling. */
public final class TextUtils {

    private TextUtils() {
    }

    public static String reverseWords(String sentence) {
        if (sentence == null) {
            throw new IllegalArgumentException("sentence must not be null");
        }
        // strip() first: otherwise split gives an empty first element for leading whitespace
        String trimmed = sentence.strip();
        if (trimmed.isEmpty()) {
            return "";
        }
        String[] words = trimmed.split("\\s+");
        StringBuilder result = new StringBuilder();
        for (int i = words.length - 1; i >= 0; i--) {
            result.append(words[i]);
            if (i > 0) {
                result.append(' ');
            }
        }
        return result.toString();
    }
}
