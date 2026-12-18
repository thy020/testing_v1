import math
import random

LOW = 1.0
HIGH = 200.0
SEED_A = 2802
SEED_B = 2902
SUITE_SIZE = 20
K_CANDIDATES = 10

def random_point(rng):
    a = rng.uniform(LOW, HIGH)
    b = rng.uniform(LOW, HIGH)
    c = rng.uniform(LOW, HIGH)
    a = f"{a:.4f}"
    b = f"{b:.4f}"
    c = f"{c:.4f}"
    return (a, b, c)

def to_numbers(point):
    a = float(point[0])
    b = float(point[1])
    c = float(point[2])
    return (a, b, c)

def make_suite(points, prefix):
    suite = []
    number = 1
    for point in points:
        test_case = {"id": prefix + str(number),
                     "a": point[0], "b": point[1], "c": point[2]}
        suite.append(test_case)
        number = number + 1
    return suite

# Suite A: Random testing
def suite_a(seed=SEED_A):
    rng = random.Random(seed)
    points = []
    for _ in range(SUITE_SIZE):
        points.append(random_point(rng))
    return make_suite(points, "A")

# Suite B: FSCS-ART
class FSCSART:
    def __init__(self, rng):
        self.rng = rng
        self.executed = []
        self.last_scores = []

    def distance_to_closest(self, candidate):
        closest = None
        for test in self.executed:
            d = math.dist(to_numbers(candidate), test)
            if closest is None or d < closest:
                closest = d
        return closest

    def next(self):
        if len(self.executed) == 0:
            best = random_point(self.rng)
        else:
            candidates = []
            for _ in range(K_CANDIDATES):
                candidates.append(random_point(self.rng))

            # maximin
            self.last_scores = []
            best = None
            best_score = -1
            for candidate in candidates:
                score = self.distance_to_closest(candidate)
                self.last_scores.append(score)
                if score > best_score:
                    best = candidate
                    best_score = score

        self.executed.append(to_numbers(best))
        return best

def suite_b(seed=SEED_B):
    rng = random.Random(seed)
    generator = FSCSART(rng)
    points = []
    for i in range(SUITE_SIZE):
        points.append(generator.next())
    return make_suite(points, "B")

def b2_candidate_scores():
    rng = random.Random(SEED_B)
    generator = FSCSART(rng)
    generator.next()
    generator.next()
    return generator.last_scores

# Spread
def nearest_neighbour_distance(suite):
    points = []
    for t in suite:
        points.append(to_numbers((t["a"], t["b"], t["c"])))

    total = 0
    for i in range(len(points)):
        closest = None
        for j in range(len(points)):
            if i == j:
                continue
            d = math.dist(points[i], points[j])
            if closest is None or d < closest:
                closest = d
        total = total + closest
    return total / len(points)

def boundary_distance(suite):
    total = 0
    for t in suite:
        nearest = None
        for side in ("a", "b", "c"):
            value = float(t[side])
            d = min(value - LOW, HIGH - value)
            if nearest is None or d < nearest:
                nearest = d
        total = total + nearest
    return total / len(suite)
