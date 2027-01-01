package ch03;

/** A postal address. The city can be null or blank when the data is incomplete. */
public record Address(String street, String city) {
}
