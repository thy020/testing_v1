import pathlib
import py_compile

HERE = pathlib.Path(__file__).parent
SOURCE_FILE = HERE / "triangle.py"
MUTANT_FOLDER = HERE / "mutants"

MUTANTS = [
    ("M1", "Arithmetic operator replacement (AOR)",
     "if (a + b) - c < EPS or",
     "if (a * b) - c < EPS or"),

    ("M2", "Unary operator insertion (UOI)",
     "or (a + c) - b < EPS or",
     "or (a + c) - b < -EPS or"),

    ("M3", "Conditional operator replacement (COR)",
     "if is_equal(a, b) and is_equal(b, c):",
     "if is_equal(a, b) or is_equal(b, c):"),

    ("M4", "Scalar variable replacement (SVR)",
     "if is_equal(a, b) or is_equal(b, c) or is_equal(a, c):",
     "if is_equal(a, b) or is_equal(b, c) or is_equal(a, b):"),

    ("M5", "Unary operator deletion (UOD)",
     "return abs(p - q) < EPS",
     "return (p - q) < EPS"),
]

def build():
    source = SOURCE_FILE.read_text()
    MUTANT_FOLDER.mkdir(exist_ok=True)

    for mutant in MUTANTS:
        mutant_id = mutant[0]
        operator = mutant[1]
        original = mutant[2]
        mutated = mutant[3]
        mutant_code = source.replace(original, mutated)

        header = '"""\n'
        header = header + mutant_id + " (" + operator + ")\n"
        header = header + "Original : " + original + "\n"
        header = header + "Mutated  : " + mutated + "\n"
        header = header + '"""\n\n'

        number = mutant_id[1]
        mutant_path = MUTANT_FOLDER / ("mutant_" + number + ".py")
        mutant_path.write_text(header + mutant_code)
        
        py_compile.compile(str(mutant_path), doraise=True)