package ch03;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.assertj.core.api.Assertions.within;

import org.junit.jupiter.api.Test;

class ShapesTest {

    @Test
    void areaOfEachShape() {
        assertThat(Shapes.area(new Shape.Circle(2))).isCloseTo(4 * Math.PI, within(1e-9));
        assertThat(Shapes.area(new Shape.Rectangle(3, 4))).isCloseTo(12.0, within(1e-9));
        assertThat(Shapes.area(new Shape.Triangle(3, 4))).isCloseTo(6.0, within(1e-9));
    }

    @Test
    void areaOfEmptyShapesIsZero() {
        assertThat(Shapes.area(new Shape.Circle(0))).isZero();
        assertThat(Shapes.area(new Shape.Rectangle(0, 5))).isZero();
    }

    @Test
    void nameOfEachShape() {
        assertThat(Shapes.name(new Shape.Circle(1))).isEqualTo("circle");
        assertThat(Shapes.name(new Shape.Triangle(1, 2))).isEqualTo("triangle");
        assertThat(Shapes.name(new Shape.Rectangle(2, 3))).isEqualTo("rectangle");
    }

    @Test
    void rectangleWithEqualSidesIsASquare() {
        assertThat(Shapes.name(new Shape.Rectangle(2, 2))).isEqualTo("square");
    }

    @Test
    void negativeDimensionsAreRejected() {
        assertThatThrownBy(() -> new Shape.Circle(-1)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new Shape.Rectangle(-1, 2)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new Shape.Rectangle(1, -2)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new Shape.Triangle(-1, 2)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new Shape.Triangle(1, -2)).isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void recordsCompareByValue() {
        assertThat(new Shape.Rectangle(2, 3)).isEqualTo(new Shape.Rectangle(2, 3));
        assertThat(Shapes.name(new Shape.Rectangle(2, 3)))
                .isEqualTo(Shapes.name(new Shape.Rectangle(2, 3)));
    }
}
