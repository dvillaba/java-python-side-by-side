package ch03;

/**
 * Solution 2, part 1: a sealed hierarchy of records.
 *
 * <p>Interview points: a compact constructor has no parameter list and no field assignments;
 * it validates (or normalises) the parameters and the fields are assigned after it. Because
 * it is the canonical constructor, no Circle with a negative radius can ever exist.
 */
public sealed interface Shape {

    record Circle(double radius) implements Shape {
        public Circle {
            requireNotNegative(radius, "radius");
        }
    }

    record Rectangle(double width, double height) implements Shape {
        public Rectangle {
            requireNotNegative(width, "width");
            requireNotNegative(height, "height");
        }
    }

    record Triangle(double base, double height) implements Shape {
        public Triangle {
            requireNotNegative(base, "base");
            requireNotNegative(height, "height");
        }
    }

    // private methods in interfaces are allowed since Java 9
    private static void requireNotNegative(double value, String name) {
        if (value < 0) {
            throw new IllegalArgumentException(name + " must not be negative but was " + value);
        }
    }
}
