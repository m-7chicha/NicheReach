# utils.py
import csv
import os

def save_emails_to_csv(emails, filename):
    """
    Saves a set of emails into a CSV file.
    """
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Email"])
        for email in sorted(emails):
            writer.writerow([email])

    print(f"[+] Saved {len(emails)} emails to {filename}")
