package ch03;

/**
 * Exercise 2, part 2: pattern matching for switch over the sealed {@link Shape} hierarchy.
 *
 * <p>Write both methods as a switch expression WITHOUT a default branch. Then add a fourth
 * record to Shape and see that this file stops compiling: that is the point of sealed types.
 */
public final class Shapes {

    private Shapes() {
    }

    /**
     * The area of the shape: circle pi * r * r (use Math.PI), rectangle width * height,
     * triangle base * height / 2.
     */
    public static double area(Shape shape) {
        // TODO: use record patterns such as "case Shape.Rectangle(double w, double h) ->"
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * A short name for the shape: "circle", "triangle", "square" for a rectangle whose width
     * equals its height, and "rectangle" for any other rectangle.
     */
    public static String name(Shape shape) {
        // TODO: use a guard: "case ... when ... ->"
        throw new UnsupportedOperationException("TODO");
    }
}
