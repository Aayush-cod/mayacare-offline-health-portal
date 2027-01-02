"""Lab summaries by rule, so high and low always follow the report's own marks."""
import re

VALUE = re.compile(r"^(\d+(?:\.\d+)?)(?: \(([HL])\))?$")
MEANING = {"hba1c": "average blood sugar over about three months", "fasting glucose": "blood sugar before eating",
           "ldl": "the 'bad' cholesterol", "hdl": "the 'good' cholesterol", "triglycerides": "a fat in the blood",
           "creatinine": "a kidney check", "egfr": "how well the kidneys filter", "potassium": "a blood salt",
           "alt": "a liver check", "tsh": "a thyroid check", "haemoglobin": "carries oxygen in the blood",
           "albumin": "a kidney check on urine"}


def rows(text: str) -> list[dict]:
    lines = [line.strip() for line in text.splitlines()]
    found = []
    for i in range(1, len(lines) - 1):
        now = VALUE.match(lines[i])
        if not now or VALUE.match(lines[i - 1]) or not re.search("[A-Za-z]", lines[i - 1]):
            continue
        before = VALUE.match(lines[i + 1])
        unit = lines[i + 2 if before else i + 1]
        name = lines[i - 1]
        if name[0].islower() and name != "eGFR" and not name.startswith("e"):
            name = f"{lines[i - 2]} {name}"  # a name wrapped onto two lines
        found.append({"name": name, "value": now.group(1), "flag": now.group(2),
                      "before": before.group(1) if before else None,
                      "unit": "mL/min/1.73 m2" if unit.startswith("mL/min") else unit})
    return found


def describe(row: dict) -> str:
    words = re.findall(r"[a-z0-9]+", row["name"].lower())
    meaning = next((m for key, m in MEANING.items() if set(key.split()) <= set(words)), "")
    text = f"• {row['name']}{f' ({meaning})' if meaning else ''}: {row['value']} {row['unit']}".rstrip()
    return text + (f", was {row['before']} before" if row["before"] else "")


def summarise(text: str) -> str | None:
    """Return None when the layout is not a results table, so the model can try."""
    found = rows(text)
    if len(found) < 3:
        return None
    parts = ["Here is what your lab report shows, using the report's own high and low marks."]
    for title, flag in (("Marked high", "H"), ("Marked low", "L"), ("Not marked high or low", None)):
        if group := [describe(r) for r in found if r["flag"] == flag]:
            parts.append(f"{title}:\n" + "\n".join(group))
    parts.append("Your doctor can tell you what these mean for you.")
    return "\n\n".join(parts)
