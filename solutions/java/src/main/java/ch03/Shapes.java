package ch03;

/**
 * Solution 2, part 2: pattern matching for switch.
 *
 * <p>Interview points: Shape is sealed, so the compiler knows every subtype and accepts a
 * switch without default. Adding a new subtype turns every such switch into a compile error,
 * which is exactly the list of places to update. A default branch would hide them.
 */
public final class Shapes {

    private Shapes() {
    }

    public static double area(Shape shape) {
        return switch (shape) {
            // record patterns take the record apart into its components
            case Shape.Circle(double radius) -> Math.PI * radius * radius;
            case Shape.Rectangle(double width, double height) -> width * height;
            case Shape.Triangle(double base, double height) -> base * height / 2;
        };
    }

    public static String name(Shape shape) {
        return switch (shape) {
            case Shape.Circle circle -> "circle";
            case Shape.Triangle triangle -> "triangle";
            // The guarded case must come first: cases are tried top to bottom, and the
            // compiler rejects a case that an earlier one already covers completely.
            case Shape.Rectangle r when r.width() == r.height() -> "square";
            case Shape.Rectangle r -> "rectangle";
        };
    }
}
