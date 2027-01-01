logs = [
    "ERROR DISK FULL",
    "INFO STARTED",
    "ERROR FILE MISSING",
    "WARNING MEMORY LOW"
]

def analyze_logs(logs):
    count = {"ERROR": 0, "INFO": 0, "WARNING": 0}

    for log in logs:
        if not isinstance(log, str):
            continue
        fields = log.strip().split(maxsplit=1)
        if not fields:
            continue  # Ignore blank lines.
        severity = fields[0].upper()
        if severity in count:
            count[severity] += 1  # Only the severity field counts.

    highest = max(count.values())
    if highest == 0:
        most = None
    else:
        winners = [key for key, value in count.items() if value == highest]
        most = winners[0] if len(winners) == 1 else winners

    return count, most


if __name__ == "__main__":
    counts, most = analyze_logs(logs)
    print("Counts:", counts)
    if most is None:
        print("Most Frequent: No recognized severity")
    elif isinstance(most, list):
        print("Most Frequent: Tie:", ", ".join(most))
    else:
        print("Most Frequent:", most)
