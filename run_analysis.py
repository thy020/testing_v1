import importlib.util
import json
import pathlib
import random

import generate_suites as gs
import make_mutants

HERE = pathlib.Path(__file__).parent
MUTANT_IDS = ["M1", "M2", "M3", "M4", "M5"]
TRIALS = 1000
RND_SAMPLING = 400000

ABBR = {"Not a triangle": "NT", "Equilateral": "EQ", "Right-angled": "RA",
        "Isosceles": "IS", "Scalene": "SC"}

# Step 1: sanity check
SANITY = [
    (("3", "4", "5"), "Right-angled"),
    (("5", "5", "5"), "Equilateral"),
    (("5", "5", "8"), "Isosceles"),
    (("3", "4", "6"), "Scalene"),
    (("3", "4", "7"), "Not a triangle"),
    (("3", "4", "9"), "Not a triangle"),
]

# Step 3: proof of non-equivalence
KILLING_INPUTS = {
    "M1": ("1.5", "1.5", "2.5"),
    "M2": ("3", "7", "4"),
    "M3": ("5", "5", "8"),
    "M4": ("5", "8", "5"),
    "M5": ("3", "4", "6"),
}

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run(classify, a, b, c):
    # a crash also counts as an output
    try:
        return classify(float(a), float(b), float(c))
    except Exception as error:
        return "CRASH:" + type(error).__name__


def average(values):
    return sum(values) / len(values)


def short(output):
    if output in ABBR:
        return ABBR[output]
    return output


# Steps 6 - 9
def analyse(suite, P, mutants):
    # Step 6: run P
    # Step 7: decide kills
    rows = []
    for t in suite:
        p_output = run(P.classify, t["a"], t["b"], t["c"])
        row = {"id": t["id"], "a": t["a"], "b": t["b"], "c": t["c"], "P": p_output}
        for m in MUTANT_IDS:
            m_output = run(mutants[m].classify, t["a"], t["b"], t["c"])
            row[m] = m_output
            row[m + "_killed"] = (m_output != p_output)
        rows.append(row)

    kills_per_mutant = {}
    first_kill = {}
    for m in MUTANT_IDS:
        kills_per_mutant[m] = 0
        first_kill[m] = None
        for row in rows:
            if row[m + "_killed"]:
                kills_per_mutant[m] = kills_per_mutant[m] + 1
                if first_kill[m] is None:
                    first_kill[m] = row["id"]

    # Step 8: compute mutation score
    killed = []
    for m in MUTANT_IDS:
        if kills_per_mutant[m] > 0:
            killed.append(m)
    ms = len(killed) / len(MUTANT_IDS)

    # Step 9: extra data for the comparison
    failure_revealing = 0
    not_a_triangle = 0
    for row in rows:
        kills_something = False
        for m in MUTANT_IDS:
            if row[m + "_killed"]:
                kills_something = True
        if kills_something:
            failure_revealing = failure_revealing + 1
        if row["P"] == "Not a triangle":
            not_a_triangle = not_a_triangle + 1

    return {
        "rows": rows,
        "killed": killed,
        "ms": ms,
        "kills_per_mutant": kills_per_mutant,
        "first_kill": first_kill,
        "failure_revealing_tests": failure_revealing,
        "not_a_triangle": not_a_triangle,
        "nn_distance": gs.nearest_neighbour_distance(suite),
        "boundary_distance": gs.boundary_distance(suite),
    }

def print_suite(name, result):
    print("\n=== Test Suite " + name + " ===")
    print(f"{'TC':5} {'a':>9} {'b':>9} {'c':>9}  {'P':3} " + "   ".join(MUTANT_IDS))
    for row in result["rows"]:
        cells = ""
        for m in MUTANT_IDS:
            cell = short(row[m])
            if row[m + "_killed"]:
                cell = cell + "*"
            cells = cells + f"{cell:5}"
        print(f"{row['id']:5} {row['a']:>9} {row['b']:>9} {row['c']:>9}  "
              f"{short(row['P']):3} {cells}")
    print("")
    print("mutants killed:", result["killed"])
    print(f"mutation score: {len(result['killed'])}/5 = {result['ms']:.2f}")
    print("kills per mutant:", result["kills_per_mutant"])
    print("first killing test: M1 =", result["first_kill"]["M1"],
          "/ M5 =", result["first_kill"]["M5"])
    print("failure-revealing:", result["failure_revealing_tests"], "/ 20")
    print("non-triangle tests:", result["not_a_triangle"])
    print(f"spread: {result['nn_distance']:.1f}")


# Step 9: steps 4-8 repeated with 1000 seeds
def repeated_trials(P, mutants):
    stats = {}
    methods = [("A", gs.suite_a), ("B", gs.suite_b)]
    for name, make_suite in methods:
        ms_list = []
        failure_list = []
        nn_list = []
        nt_list = []
        boundary_list = []
        suites_killing = {}
        kills = {}
        for m in MUTANT_IDS:
            suites_killing[m] = 0
            kills[m] = []

        for k in range(TRIALS):
            suite = make_suite(seed=1000 + k)
            result = analyse(suite, P, mutants)
            ms_list.append(result["ms"])
            failure_list.append(result["failure_revealing_tests"])
            nn_list.append(result["nn_distance"])
            nt_list.append(result["not_a_triangle"])
            boundary_list.append(result["boundary_distance"])
            for m in MUTANT_IDS:
                kills[m].append(result["kills_per_mutant"][m])
                if m in result["killed"]:
                    suites_killing[m] = suites_killing[m] + 1

        p_measure = {}
        e_measure = {}
        for m in MUTANT_IDS:
            p_measure[m] = suites_killing[m] / TRIALS
            e_measure[m] = average(kills[m])

        stats[name] = {
            "trials": TRIALS,
            "mean_ms": average(ms_list),
            "min_ms": min(ms_list),
            "max_ms": max(ms_list),
            "mean_failure_revealing_tests": average(failure_list),
            "mean_not_a_triangle": average(nt_list),
            "mean_nn_distance": average(nn_list),
            "mean_boundary_distance": average(boundary_list),
            "p_measure": p_measure,
            "e_measure": e_measure,
        }
    return stats

def f_measure(P, mutants):
    out = {}
    for method in ("RT", "ART"):
        out[method] = {}
        for m in ("M1", "M5"):
            counts = []
            for k in range(TRIALS):
                rng = random.Random(2000000 + k)
                generator = gs.FSCSART(rng)
                count = 0
                while True:
                    count = count + 1
                    if method == "ART":
                        t = generator.next()
                    else:
                        t = gs.random_point(rng)
                    p_output = run(P.classify, t[0], t[1], t[2])
                    m_output = run(mutants[m].classify, t[0], t[1], t[2])
                    if p_output != m_output:
                        break
                counts.append(count)
            out[method][m] = average(counts)
    return out

def rnd_sampling(P, mutants):
    rng = random.Random(1)
    fails = {"M1": 0, "M5": 0}
    for i in range(RND_SAMPLING):
        a = rng.uniform(gs.LOW, gs.HIGH)
        b = rng.uniform(gs.LOW, gs.HIGH)
        c = rng.uniform(gs.LOW, gs.HIGH)
        p_output = P.classify(a, b, c)
        for m in fails:
            if mutants[m].classify(a, b, c) != p_output:
                fails[m] = fails[m] + 1
    theta = {}
    for m in fails:
        theta[m] = fails[m] / RND_SAMPLING
    return theta

def main():
    P = load("triangle", HERE / "triangle.py")

    # Step 1: sanity check
    print("\n=== Sanity check ===")
    for inputs, expected in SANITY:
        output = run(P.classify, inputs[0], inputs[1], inputs[2])
        if output != expected:
            raise AssertionError(str(inputs) + " gave " + output + ", expected " + expected)
        print(inputs, "->", short(output))

    # Step 2: generate mutants
    make_mutants.build()
    mutants = {}
    for m in MUTANT_IDS:
        number = m[1]
        mutants[m] = load("mutant_" + number, HERE / "mutants" / ("mutant_" + number + ".py"))

    # Step 3: remove equivalent mutants
    print("\n=== Killing inputs ===")
    summary = {"killing_inputs": {}}
    for m in MUTANT_IDS:
        a, b, c = KILLING_INPUTS[m]
        p_output = run(P.classify, a, b, c)
        m_output = run(mutants[m].classify, a, b, c)
        if p_output == m_output:
            raise AssertionError(m + " is not killed by its input")
        summary["killing_inputs"][m] = {"input": [a, b, c], "P": p_output, m: m_output}
        print(f"{m}: ({a}, {b}, {c})  P = {short(p_output)}  {m} = {short(m_output)}")


    # Steps 4-9 for Suite A and Suite B
    suites = [("A", gs.suite_a()), ("B", gs.suite_b())]
    for name, suite in suites:
        result = analyse(suite, P, mutants)
        print_suite(name, result)
        summary[name] = result

    print("\n=== " + str(TRIALS) + " suites of each ===")
    summary["repeated"] = repeated_trials(P, mutants)
    for name in summary["repeated"]:
        print(name, json.dumps(summary["repeated"][name]))

    # Example of how B2 is chosen
    print("\n=== Step 5 example ===")
    scores = gs.b2_candidate_scores()
    rounded = []
    for s in scores:
        rounded.append(round(s, 1))
    print(rounded, "-> largest =", max(rounded))
    summary["b2_candidate_distances"] = rounded

    print("\n=== F-measure ===")
    summary["f_measure"] = f_measure(P, mutants)
    print(json.dumps(summary["f_measure"]))

    print("\n=== Failure rate of M1 and M5 ===")
    summary["theta"] = rnd_sampling(P, mutants)
    print(json.dumps(summary["theta"]), "\n")

if __name__ == "__main__":
    main()