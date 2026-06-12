import json
import os

# --- CONFIGURATION ---
# Point this to the index file created by your scraper
INDEX_FILE = os.path.join('scraped_data_final', 'index.json')


def main():
    # 1. Load your entire problem database
    try:
        with open(INDEX_FILE, 'r') as f:
            data = json.load(f)
        print(f"Successfully loaded {INDEX_FILE}")
    except FileNotFoundError:
        print(f"!!! ERROR: The index file was not found at '{INDEX_FILE}'")
        print("Please make sure you have run the scraper script first.")
        return

    # Extract the two main parts of our database
    all_tags = data.get('tags', {})
    all_problems = data.get('problems', {})

    # 2. Ask the user which tag they want to search for
    tag_to_find = input("Enter the tag you want to filter by (e.g., dp, graphs, math): ").lower().strip()

    # 3. Find the list of problem IDs for that tag
    if tag_to_find in all_tags:
        problem_ids_for_tag = all_tags[tag_to_find]
        print(f"\nFound {len(problem_ids_for_tag)} problems with the tag: '{tag_to_find}'")
    else:
        print(f"\nSorry, the tag '{tag_to_find}' was not found in the index.")
        print(f"Available tags are: {list(all_tags.keys())[:10]}...") # Show some examples
        return

    # 4. Look up the full details for each problem ID and print them
    filtered_problems = []
    print("-" * 40)
    for problem_id in problem_ids_for_tag:
        if problem_id in all_problems:
            problem_details = all_problems[problem_id]
            filtered_problems.append(problem_details)
            
            # Print a nicely formatted summary to the console
            rating = problem_details.get('rating', 'N/A')
            name = problem_details.get('name', 'Unknown Name')
            print(f"ID: {problem_id:<8} | Rating: {str(rating):<5} | Name: {name}")

    # 5. Save the filtered list to a new, clean JSON file
    output_filename = f"{tag_to_find}_problems.json"
    with open(output_filename, 'w') as f:
        json.dump(filtered_problems, f, indent=4)
    
    print("-" * 40)
    print(f"\nSuccess! A detailed list of these problems has been saved to '{output_filename}'")


if __name__ == '__main__':
    main()