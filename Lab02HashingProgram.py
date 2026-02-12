import os
import hashlib
import json
from pathlib import Path



def get_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def hash_generate():
    directory = input("Enter directory path: ")

    directory = Path(directory).resolve()

    hashfile = "hashes.json"
    hash_data = {}

    for path in directory.rglob("*"):
        if path.is_file():
            rel_path = str(path.relative_to(directory)).replace("\\", "/")
            file_hash = get_hash(path)
            hash_data[rel_path] = file_hash
            if file_hash:
                print(f"Hashed: {rel_path}")
            else:
                print(f"Error): {rel_path}")

    with open(hashfile, "w", encoding="utf-8") as f:
        json.dump(hash_data, f, indent=2)

    print(f"\nHashes saved to: {hashfile}")

def verify_hashes():
    json_file = input("Enter path to hashes JSON file: ")
    inputted_dir = input("Enter path to directory (should be same as before)")
    if not json_file or not Path(json_file).is_file():
        print("File not found.")
        return

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            stored_hashes = json.load(f)
    except:
        print("Error reading JSON file.")
        return

    print("Verifying files...\n")

    ok = 0
    changed = []
    missing = []
    new_files = []
    errors = []

    # Get current directory from the first stored path (assumption: all in same root)
    if not stored_hashes:
        print("No files in hash file.")
        return

    root_dir = Path(list(stored_hashes.keys())[0]).parent
    while root_dir.parent != root_dir:  # go up until we can't
        root_dir = root_dir.parent
        if any(root_dir in Path(p).parents for p in stored_hashes):
            break

    # Check current files
    root_dir = Path(inputted_dir)

    current_files = set()
    # I used grok to help me with directory navigating issues, check outline for conversartion link
    for path in root_dir.rglob("*"):
        if path.is_file():
            rel_path = str(path.relative_to(root_dir)).replace("\\", "/")
            current_files.add(rel_path)

            current_hash = get_hash(path)
            if rel_path in stored_hashes:
                stored_hash = stored_hashes[rel_path]
                if stored_hash is None:
                    errors.append(rel_path)
                elif current_hash == stored_hash:
                    ok += 1
                else:
                    changed.append(rel_path)
            else:
                new_files.append(rel_path)

    # Check for missing files
    for rel_path in stored_hashes:
        if rel_path not in current_files:
            missing.append(rel_path)

    # Summary
    print("Verification results:")
    print(f"✓ Unchanged: {ok}")
    print(f"✗ Changed:   {len(changed)}")
    if changed:
        print("  " + ", ".join(changed[:5]) + (" ..." if len(changed) > 5 else ""))
    print(f"? Missing:   {len(missing)}")
    if missing:
        print("  " + ", ".join(missing[:5]) + (" ..." if len(missing) > 5 else ""))
    print(f"+ New files: {len(new_files)}")
    if new_files:
        print("  " + ", ".join(new_files[:5]) + (" ..." if len(new_files) > 5 else ""))
    print(f"Errors:      {len(errors)}")

def main():
    while True:
        print("1. Generate new hash table")
        print("2. Verify existing hashes")
        print("0. Exit")
        choice = input("\nChoose (0-2): ")

        if choice == "1":
            hash_generate()
        elif choice == "2":
            verify_hashes()
        elif choice == "0":
            break


if __name__ == "__main__":
    main()