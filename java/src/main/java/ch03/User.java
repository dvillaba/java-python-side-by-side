package ch03;

/** A user. The address is null when the user has not given one. */
public record User(String name, Address address) {
}
