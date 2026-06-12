import cloudscraper
import json
import os
import time
import random
from bs4 import BeautifulSoup
import html2text

# --- CONFIGURATION ---
API_DATA_FILE = 'cf_api_data.json'
BASE_DIR = 'scraped_data_final'
PROBLEMS_DIR = os.path.join(BASE_DIR, 'markdown_problems') 
INDEX_FILE = os.path.join(BASE_DIR, 'index.json')
os.makedirs(PROBLEMS_DIR, exist_ok=True)

# --- THE CHANGE IS HERE ---
# We'll set the number of problems to scrape at the top for easy access.
PROBLEMS_TO_SCRAPE = 100

def load_existing_index():
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, 'r') as f: 
            return json.load(f)
    else:
        return {"tags": {}, "problems": {}}

def save_data(data):
    with open(INDEX_FILE, 'w') as f: 
        json.dump(data, f, indent=4)

def main():
    try:
        with open(API_DATA_FILE, 'r') as f: api_data = json.load(f)
        problems_from_api = api_data['result']['problems']
    except FileNotFoundError:
        print(f"ERROR: {API_DATA_FILE} not found. Run the API script first.")
        return

    # --- THIS IS THE KEY CHANGE ---
    # We take a "slice" of the full list to get just the first 100 problems.
    problems_to_process = problems_from_api[:PROBLEMS_TO_SCRAPE]
    print(f"Limiting scrape to the first {len(problems_to_process)} problems for this run.")


    scraper = cloudscraper.create_scraper() 
    index = load_existing_index()
    scraped_problem_ids = set(index['problems'].keys())
    
    h = html2text.HTML2Text()
    h.body_width = 0

    print(f"--- Starting Scraper (API -> Cloudscraper -> Markdown) ---")
    
    # We now loop over our new, shorter list
    for i, problem in enumerate(problems_to_process):
        try:
            contest_id = problem['contestId']
            problem_index = problem['index']
            problem_id = f"{contest_id}{problem_index}"
        except KeyError: continue

        if problem_id in scraped_problem_ids:
            print(f"Skipping {problem_id} (already scraped).")
            continue

        problem_name = problem.get('name', 'N/A')
        problem_tags = problem.get('tags', [])
        problem_rating = problem.get('rating', None)
        problem_url = f"https://codeforces.com/problemset/problem/{contest_id}/{problem_index}"
        
        # The print statement now shows progress out of 100
        print(f"Processing ({i+1}/{len(problems_to_process)}): {problem_id}")

        time.sleep(random.uniform(1, 2.5))
        
        try:
            response = scraper.get(problem_url)
            response.raise_for_status()
            problem_html = response.text
        except Exception as e:
            print(f"  -> FAILED download for {problem_id}. Reason: {e}. Skipping.")
            continue

        soup = BeautifulSoup(problem_html, 'lxml')
        problem_div = soup.find('div', class_='problem-statement')

        if problem_div:
            markdown_content = h.handle(str(problem_div))
        else:
            markdown_content = "Error: Could not find the .problem-statement div on the page."
            print(f"  -> WARNING: Could not parse {problem_id}")

        file_path = os.path.join(PROBLEMS_DIR, f"{problem_id}.md")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        print(f"  -> Successfully saved CLEAN MARKDOWN to {problem_id}.md")

        index['problems'][problem_id] = {
            'name': problem_name,
            'url': problem_url,
            'rating': problem_rating,
            'tags': problem_tags,
            'local_file': file_path
        }
        for tag in problem_tags:
            if tag not in index['tags']: index['tags'][tag] = []
            index['tags'][tag].append(problem_id)
        scraped_problem_ids.add(problem_id)
        
    # We don't need to save progress every 50 anymore since it's a short run
    print("\n--- All problems processed. Saving final index... ---")
    save_data(index)
    print("Test run complete. Check your markdown files.")

if __name__ == '__main__':
    main()