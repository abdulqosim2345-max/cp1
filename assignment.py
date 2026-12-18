import json
from math import ceil


def parse_line(line):
    parts = line.rstrip("\r\n").split(",")
    if len(parts) != 2:
        raise ValueError("expected 2 values")

    bread = parts[0].strip().lower()
    loaves_text = parts[1].strip()

    if not loaves_text.isdigit():
        raise ValueError("loaves must be a whole number")

    loaves = int(loaves_text)
    if loaves < 1 or loaves > 200:
        raise ValueError("loaves must be from 1 to 200")

    row_entry = (bread, loaves)
    return row_entry

def trays_needed(loaves):
    return ceil(loaves / 12)

def load_totals(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            totals_map = json.load(file)
            return totals_map
    except FileNotFoundError:
        return {}

totals = load_totals("totals.json")
lines = []
found = True

try:
    with open("today.csv", "r", encoding="utf-8") as csv_file:
        csv_file.readline()  # Skip header (line 1)
        lines = csv_file.readlines()
except FileNotFoundError:
    print("File today.csv not found")
    found = False

if found:
    accepted = 0
    rejected = 0
    today_loaves = 0
    errors = []

    for line_num, line in enumerate(lines, start=2):
        if line.strip() == "":
            continue
        try:
            bread, loaves = parse_line(line)
            totals[bread] = totals.get(bread, 0) + loaves
            today_loaves += loaves
            accepted += 1
        except ValueError as error:
            rejected += 1
            errors.append(f"line {line_num}: {error}")

    with open("errors.txt", "w", encoding="utf-8") as error_file:
        error_file.writelines(f"{err}\n" for err in errors)

    with open("totals.json", "w", encoding="utf-8") as json_file:
        json.dump(totals, json_file, indent=2)

    with open("history.txt", "a", encoding="utf-8") as history_file:
        history_file.write(
            f"{accepted} accepted, {rejected} rejected, {today_loaves} loaves\n"
        )

    print(f"Accepted orders: {accepted}")
    print(f"Rejected orders: {rejected}")
    print(f"Loaves today: {today_loaves}")
    print(f"Trays needed: {trays_needed(today_loaves)}")

    if not totals:
        print("Totals: none")
    else:
        print("Totals:")
        top_bread = None
        top_loaves = -1
        for bread, count in totals.items():
            print(f"  {bread}: {count}")
            if count > top_loaves:
                top_bread = bread
                top_loaves = count
        print(f"Top bread: {top_bread} ({top_loaves} loaves)")