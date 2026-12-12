import argparse
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen
from xml.sax.saxutils import escape

parser = argparse.ArgumentParser(description="Get student scores, calculate the mean, and save a chart.")
parser.add_argument("url", nargs="?", default="http://127.0.0.1:8000/scores")
parser.add_argument("--output", type=Path, default=Path("scores.svg"))
args = parser.parse_args()

try:
    with urlopen(args.url, timeout=15) as response:
        rows = json.load(response)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of student scores.")
    scores = []
    for row in rows:
        student, score = row["student"], row["score"]
        if not isinstance(student, str) or not student.strip():
            raise ValueError("Every student needs a label.")
        if type(score) not in (int, float) or not 0 <= score <= 100:
            raise ValueError(f"Score for {student} must be a number between 0 and 100.")
        scores.append(score)

    average = mean(scores)
    step = max(64, max(len(row["student"]) for row in rows) * 9 + 16)
    width = max(360, 64 + step * len(rows))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 300" role="img" aria-labelledby="chart-title" style="background:white;font:14px sans-serif">']
    svg.append(f'<title id="chart-title">Student scores out of 100. Average {average:.2f}.</title>')
    svg.append(f'<text x="{width / 2}" y="26" text-anchor="middle">Student scores (out of 100)</text>')
    for tick in range(0, 101, 25):
        y = 244 - tick * 1.8
        svg.append(f'<text x="31" y="{y + 4:g}" text-anchor="end">{tick}</text>')
        svg.append(f'<line x1="38" x2="{width - 12}" y1="{y:g}" y2="{y:g}" stroke="#d0d7de"/>')
    for index, row in enumerate(rows):
        x = 50 + index * step + (step - 32) / 2
        height = row["score"] * 1.8
        y = 244 - height
        svg.append(f'<rect x="{x:g}" y="{y:g}" width="32" height="{height:g}" fill="#1d4ed8"/>')
        svg.append(f'<text x="{x + 16:g}" y="{y - 5:g}" text-anchor="middle">{row["score"]:g}</text>')
        svg.append(f'<text x="{x + 16:g}" y="266" text-anchor="middle">{escape(row["student"])}</text>')
    svg.append(f'<text x="{width / 2}" y="290" text-anchor="middle">Class average: {average:.2f}</text>')
    svg.append("</svg>")
    args.output.write_text("\n".join(svg), encoding="utf-8")
    print(f"Average score: {average:.2f} / 100 ({len(scores)} students)")
    print(f"Chart saved to {args.output}")
except (OSError, ValueError, KeyError, TypeError) as error:
    parser.exit(1, f"Score processing failed: {error}\n")
