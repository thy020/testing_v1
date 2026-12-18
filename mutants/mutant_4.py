"""
M4 (Scalar variable replacement (SVR))
Original : if is_equal(a, b) or is_equal(b, c) or is_equal(a, c):
Mutated  : if is_equal(a, b) or is_equal(b, c) or is_equal(a, b):
"""

import math

EPS = 1e-6
NOT_A_TRIANGLE = "Not a triangle"
EQUILATERAL = "Equilateral"
RIGHT_ANGLED = "Right-angled"
ISOSCELES = "Isosceles"
SCALENE = "Scalene"

def is_equal(p, q):
    # Two positive reals are equal if their absolute difference < 1e-6
    return abs(p - q) < EPS

def classify(a, b, c):
    # 1 - not a triangle: (a + b) - c, (a + c) - b or (b + c) - a is < EPS
    if (a + b) - c < EPS or (a + c) - b < EPS or (b + c) - a < EPS:
        return NOT_A_TRIANGLE

    # 2 - equilateral: a = b and b = c
    if is_equal(a, b) and is_equal(b, c):
        return EQUILATERAL

    # 3 - right-angled: any of the three sides can be the hypotenuse
    if (is_equal(math.sqrt(a * a + b * b), c)
            or is_equal(math.sqrt(a * a + c * c), b)
            or is_equal(math.sqrt(b * b + c * c), a)):
        return RIGHT_ANGLED

    # 4 - isosceles: a = b or b = c or a = c
    if is_equal(a, b) or is_equal(b, c) or is_equal(a, b):
        return ISOSCELES

    # 5 - otherwise scalene
    return SCALENE