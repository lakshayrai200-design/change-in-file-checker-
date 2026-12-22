# file_checker.py
# File Change Checker
# Saves a "fingerprint" (SHA-256 hash) of every file in a folder,
# then checks later if any file has been changed, added or deleted.
# This can help spot tampering, for example by malware or ransomware.

import hashlib
import os

BASELINE_FILE = "baseline.txt"


def get_hash(file_path):
    # work out the SHA-256 fingerprint of one file
    sha = hashlib.sha256()
    with open(file_path, "rb") as f:
        sha.update(f.read())
    return sha.hexdigest()


def get_folder():
    folder = input("Which folder do you want to use? ").strip()
    if folder == "":
        print("You need to type a folder name.")
        return None
    if not os.path.isdir(folder):
        print("Sorry, I can't find a folder called", folder)
        return None
    return folder


def hash_all_files(folder):
    hashes = {}
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            try:
                hashes[name] = get_hash(path)
            except PermissionError:
                print("Warning: no permission to read", name, "- skipped")
    return hashes


def make_baseline():
    folder = get_folder()
    if folder is None:
        return
    hashes = hash_all_files(folder)
    with open(BASELINE_FILE, "w") as f:
        for name, file_hash in hashes.items():
            f.write(name + "," + file_hash + "\n")
    print("Baseline saved for", len(hashes), "files.")


def check_files():
    try:
        with open(BASELINE_FILE, "r") as f:
            old = dict(line.strip().split(",") for line in f if line.strip())
    except FileNotFoundError:
        print("No baseline found. Please choose option 1 first.")
        return

    folder = get_folder()
    if folder is None:
        return
    new = hash_all_files(folder)
    problems = 0

    for name in old:
        if name not in new:
            print("MISSING:", name)
            problems += 1
        elif old[name] != new[name]:
            print("CHANGED:", name)
            problems += 1
    for name in new:
        if name not in old:
            print("NEW FILE:", name)
            problems += 1

    if problems == 0:
        print("All files OK - nothing has changed.")
    else:
        print(problems, "problem(s) found. Please check these files!")


def main():
    print("=== File Change Checker ===")
    while True:
        print("\n1. Create baseline")
        print("2. Check files")
        print("3. Quit")
        choice = input("Choose 1, 2 or 3: ").strip()
        if choice == "1":
            make_baseline()
        elif choice == "2":
            check_files()
        elif choice == "3":
            print("Goodbye")
            break
        else:
            print("Please type 1, 2 or 3.")


main()
