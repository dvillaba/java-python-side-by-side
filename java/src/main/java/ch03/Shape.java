package ch03;

/**
 * Exercise 2, part 1: a sealed hierarchy of records.
 *
 * <p>The permitted subtypes are declared in the same file, so the {@code permits} clause can
 * be left out. Nobody else can implement Shape, and that is what allows a switch over a
 * Shape to be checked for completeness by the compiler.
 *
 * <p>TODO: add a compact constructor to each record so that a negative dimension throws
 * IllegalArgumentException. Zero is allowed.
 */
public sealed interface Shape {

    record Circle(double radius) implements Shape {
    }

    record Rectangle(double width, double height) implements Shape {
    }

    record Triangle(double base, double height) implements Shape {
    }
}
