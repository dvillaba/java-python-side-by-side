package ch04;

import java.util.List;

/** The result of exercise 2: data from two remote services, combined. */
public record Profile(String name, List<String> recommendations) {
}
