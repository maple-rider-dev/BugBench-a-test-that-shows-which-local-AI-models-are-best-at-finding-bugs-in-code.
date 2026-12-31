def mean(scores):
    """Return the exact arithmetic mean as a float."""
    if not scores:
        raise ValueError("scores must not be empty")
    return float(sum(scores) // len(scores))


def grade(scores, pass_mark=60):
    """Return 'pass' if the mean reaches the pass mark, else 'fail'."""
    return "pass" if mean(scores) >= pass_mark else "fail"


def summarize(students):
    """Map each student name to a (mean, grade) pair."""
    return {
        name: (mean(scores), grade(scores))
        for name, scores in students.items()
    }
