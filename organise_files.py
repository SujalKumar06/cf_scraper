import json
import os
import shutil # This library is for high-level file operations like copying

# --- CONFIGURATION ---
# The location of the final index file created by your scraper
INDEX_FILE = os.path.join('scraped_data_final', 'index.json')

# The base directory where the new tag folders will be created
OUTPUT_BASE_DIR = 'organized_by_tag'

def main():
    # 1. Load the entire problem database
    try:
        with open(INDEX_FILE, 'r') as f:
            data = json.load(f)
        print(f"Successfully loaded {INDEX_FILE}")
    except FileNotFoundError:
        print(f"!!! ERROR: The index file was not found at '{INDEX_FILE}'")
        print("Please make sure you have run the scraper script first.")
        return

    all_problems = data.get('problems', {})

    if not all_problems:
        print("The index file doesn't seem to contain any problems. Exiting.")
        return

    # 2. Create the main output directory if it doesn't exist
    os.makedirs(OUTPUT_BASE_DIR, exist_ok=True)
    print(f"Organizing files into: '{OUTPUT_BASE_DIR}'")

    # 3. Loop through every single problem in our database
    for problem_id, details in all_problems.items():
        tags = details.get('tags', [])
        source_file_path = details.get('local_file')

        # Check if the original .md file actually exists
        if not source_file_path or not os.path.exists(source_file_path):
            print(f"  -> WARNING: Source file for {problem_id} not found at '{source_file_path}'. Skipping.")
            continue

        print(f"Processing {problem_id}...")

        # 4. For each tag the problem has, create a folder and copy the file
        for tag in tags:
            # Sanitize the tag name to be a valid folder name (e.g., "data structures" -> "data_structures")
            safe_tag_name = tag.replace(' ', '_').replace('*', 'star')
            
            # Create the path for the tag-specific folder
            tag_folder_path = os.path.join(OUTPUT_BASE_DIR, safe_tag_name)
            
            # Create the folder if it doesn't exist yet
            os.makedirs(tag_folder_path, exist_ok=True)
            
            # Define the destination path for the copy
            destination_file_path = os.path.join(tag_folder_path, os.path.basename(source_file_path))
            
            # 5. Copy the file using shutil.copy2
            # shutil.copy2 also copies metadata like timestamps
            try:
                shutil.copy2(source_file_path, destination_file_path)
                print(f"  -> Copied to '{tag_folder_path}'")
            except Exception as e:
                print(f"  -> FAILED to copy {problem_id} to {tag_folder_path}. Reason: {e}")

    print("\n--- Organization Complete! ---")
    print(f"Check the '{OUTPUT_BASE_DIR}' folder to see your organized problem files.")


if __name__ == '__main__':
    main()