"""Analyze student performance using Python's standard library only."""
import csv
import html
import math
import statistics
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
INPUT_FILE = DATA_DIR / "students.csv"
OUTPUT_FILE = DATA_DIR / "student_analysis.csv"
SUMMARY_FILE = DATA_DIR / "class_statistics.csv"
COMBINATIONS_FILE = DATA_DIR / "outcome_combinations.csv"
CHART_FILE = DATA_DIR / "class_summary.svg"
SUBJECTS = ["Math", "Science", "English"]
REQUIRED_COLUMNS = ["Student", *SUBJECTS, "Attendance"]


def make_sample_data():
    return [
        {"Student": "Asha", "Math": 82, "Science": 88, "English": 91, "Attendance": 96},
        {"Student": "Ben", "Math": 67, "Science": 73, "English": 81, "Attendance": 88},
        {"Student": "Carlos", "Math": 91, "Science": 85, "English": 78, "Attendance": 93},
        {"Student": "Divya", "Math": 74, "Science": 79, "English": 86, "Attendance": 97},
        {"Student": "Eli", "Math": 58, "Science": 64, "English": 70, "Attendance": 76},
    ]


def load_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not INPUT_FILE.exists():
        data = make_sample_data()
        with INPUT_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=REQUIRED_COLUMNS)
            writer.writeheader()
            writer.writerows(data)
        print(f"Created example {INPUT_FILE}; replace its rows with class data and run again.\n")
        return data

    with INPUT_FILE.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = [name for name in REQUIRED_COLUMNS if name not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}. Required: {', '.join(REQUIRED_COLUMNS)}")
        rows = list(reader)

    if not rows:
        raise ValueError(f"{INPUT_FILE} has no student rows.")
    result = []
    for line, row in enumerate(rows, start=2):
        student = (row.get("Student") or "").strip()
        if not student:
            raise ValueError(f"Row {line}: student name is blank.")
        item = {"Student": student}
        for name in [*SUBJECTS, "Attendance"]:
            try:
                value = float(row[name])
            except (TypeError, ValueError):
                raise ValueError(f"Row {line}: {name} must be a number from 0 to 100.") from None
            if not math.isfinite(value) or not 0 <= value <= 100:
                raise ValueError(f"Row {line}: {name} must be a number from 0 to 100.")
            item[name] = value
        result.append(item)
    return result


def score_band(score):
    if score < 60:
        return "Needs support (<60)"
    if score < 70:
        return "Developing (60-69)"
    if score < 80:
        return "Proficient (70-79)"
    return "Advanced (80-100)"


def attendance_band(percent):
    if percent < 75:
        return "Low attendance (<75%)"
    if percent < 90:
        return "Regular attendance (75-89%)"
    return "High attendance (90-100%)"


def analyze(rows):
    results = []
    for row in rows:
        scores = [row[subject] for subject in SUBJECTS]
        average = statistics.mean(scores)
        result = dict(row)
        result.update({
            "Average": round(average, 1),
            "Score Band": score_band(average),
            "Attendance Band": attendance_band(row["Attendance"]),
            "Strongest Subject": max(SUBJECTS, key=lambda subject: row[subject]),
            "Needs Practice": min(SUBJECTS, key=lambda subject: row[subject]),
            "Score Range": round(max(scores) - min(scores), 1),
        })
        results.append(result)
    ordered = sorted(results, key=lambda row: (-row["Average"], row["Student"].casefold()))
    previous = None
    rank = 0
    for position, row in enumerate(ordered, start=1):
        if row["Average"] != previous:
            rank = position
            previous = row["Average"]
        row["Rank"] = rank
    return results


def percentile(values, fraction):
    values = sorted(values)
    if len(values) == 1:
        return values[0]
    point = (len(values) - 1) * fraction
    low = int(point)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (point - low)


def write_statistics(rows):
    measures = {subject: [row[subject] for row in rows] for subject in SUBJECTS}
    measures["Attendance"] = [row["Attendance"] for row in rows]
    measures["Average"] = [row["Average"] for row in rows]
    columns = ["Measure", "Count", "Mean", "Median", "Std Dev", "Minimum", "Q1", "Q3", "Maximum"]
    with SUMMARY_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for name, values in measures.items():
            writer.writerow({
                "Measure": name, "Count": len(values), "Mean": round(statistics.mean(values), 2),
                "Median": round(statistics.median(values), 2),
                "Std Dev": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
                "Minimum": min(values), "Q1": round(percentile(values, .25), 2),
                "Q3": round(percentile(values, .75), 2), "Maximum": max(values),
            })


def write_combinations(rows):
    counts = {}
    for row in rows:
        key = (row["Score Band"], row["Attendance Band"])
        counts.setdefault(key, []).append(row["Average"])
    columns = ["Score Band", "Attendance Band", "Students", "Mean Score"]
    with COMBINATIONS_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for (score, attendance), averages in sorted(counts.items()):
            writer.writerow({"Score Band": score, "Attendance Band": attendance,
                             "Students": len(averages), "Mean Score": round(statistics.mean(averages), 1)})
    return counts


def correlation(left, right):
    if len(left) < 2 or len(set(left)) < 2 or len(set(right)) < 2:
        return None
    return statistics.correlation(left, right)


def write_chart(rows):
    width, height = 760, 360
    colors = ["#4c78a8", "#59a14f", "#f28e2b"]
    bars = []
    for index, subject in enumerate(SUBJECTS):
        mean = statistics.mean(row[subject] for row in rows)
        x = 100 + index * 115
        bar_height = mean * 2
        bars.append(f'<rect x="{x}" y="{270-bar_height:.1f}" width="60" height="{bar_height:.1f}" fill="{colors[index]}"/>')
        bars.append(f'<text x="{x+30}" y="{290-bar_height:.1f}" text-anchor="middle">{mean:.1f}</text>')
        bars.append(f'<text x="{x+30}" y="292" text-anchor="middle">{html.escape(subject)}</text>')
    bands = ["Needs support (<60)", "Developing (60-69)", "Proficient (70-79)", "Advanced (80-100)"]
    for index, band in enumerate(bands):
        count = sum(row["Score Band"] == band for row in rows)
        x = 445 + index * 72
        bar_height = count * min(18, 150 / max(1, len(rows)))
        bars.append(f'<rect x="{x}" y="{270-bar_height:.1f}" width="42" height="{bar_height:.1f}" fill="#76b7b2"/>')
        bars.append(f'<text x="{x+21}" y="{260-bar_height:.1f}" text-anchor="middle">{count}</text>')
        bars.append(f'<text x="{x+21}" y="290" text-anchor="middle" font-size="9">{index+1}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
           '<rect width="100%" height="100%" fill="white"/><g font-family="Arial" font-size="12" fill="#222">'
           '<text x="200" y="35" text-anchor="middle" font-size="16">Average score by subject</text>'
           '<text x="560" y="35" text-anchor="middle" font-size="16">Students by score band</text>'
           '<line x1="75" y1="270" x2="420" y2="270" stroke="#777"/><line x1="435" y1="270" x2="740" y2="270" stroke="#777"/>'
           + ''.join(bars) + '<text x="560" y="325" text-anchor="middle" font-size="10">1 Needs support  2 Developing  3 Proficient  4 Advanced</text></g></svg>')
    CHART_FILE.write_text(svg, encoding="utf-8")


def main():
    rows = analyze(load_data())
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        columns = REQUIRED_COLUMNS + ["Average", "Score Band", "Attendance Band", "Strongest Subject", "Needs Practice", "Score Range", "Rank"]
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    write_statistics(rows)
    combinations = write_combinations(rows)
    write_chart(rows)
    scores = [row["Average"] for row in rows]
    print("CLASS SUMMARY")
    print(f"Students: {len(rows)} | Mean: {statistics.mean(scores):.1f} | Median: {statistics.median(scores):.1f}")
    print(f"Average attendance: {statistics.mean(row['Attendance'] for row in rows):.1f}%")
    print("\nObserved score and attendance combinations:")
    for (score_band_name, attend_band_name), values in sorted(combinations.items()):
        print(f"{score_band_name} + {attend_band_name}: {len(values)} student(s), mean score {statistics.mean(values):.1f}")
    print("\nCorrelations (descriptive association only):")
    measures = SUBJECTS + ["Attendance"]
    for left_index, left in enumerate(measures):
        for right in measures[left_index + 1:]:
            values = correlation([row[left] for row in rows], [row[right] for row in rows])
            print(f"{left} / {right}: {'not available' if values is None else f'{values:.2f}'}")
    print("\nStudent results (rank, name, average, score band, attendance band):")
    for row in sorted(rows, key=lambda item: (item["Rank"], item["Student"].casefold())):
        print(f"{row['Rank']:>3}  {row['Student']}  {row['Average']:.1f}  {row['Score Band']}  {row['Attendance Band']}")
    print(f"\nSaved {OUTPUT_FILE}, {SUMMARY_FILE}, {COMBINATIONS_FILE}, and {CHART_FILE}")


if __name__ == "__main__":
    main()

