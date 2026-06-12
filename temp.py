#pretty imp lib
import os
import time
import json
import requests
import random
from bs4 import BeautifulSoup

#make a dir to store the qs

saved_dir = 'scraped_problems'  #everything will be here
problems = os.path.join(saved_dir, 'problems')  #this stores html for every problem
os.makedirs(problems, exist_ok = True) 

INDEX = os.path.join(saved_dir, 'index.json')
# py = os.path.join(saved_dir, 'hello.py')
base_url = 'https://codeforces.com'

pages_to_scrape = 1

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
}  

def load_existing_data():
    if os.path.exists(INDEX) == True:
        with open(INDEX, 'r') as old_file:
            return json.load(old_file) 
    else:
        return{
            "tags" : {},
            "problems": {}
        }
    
def save_data(data):
    with open(INDEX, 'w') as saver:
        json.dump(data, saver, indent=4)

def problem_scraper(problem_url):
    try:
        response = requests.get(problem_url, headers=HEADERS)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as excep:
        print(f"error to fetch q: {problem_url} cuz of {excep}")
        return None
    
def main():
    index = load_existing_data()
    # scraper = cloudscraper.create_scraper()
    scraped_problem_ids = set(index['problems'].keys())

    for page in range(1, pages_to_scrape+1):
        time.sleep(random.uniform(2,4))

        curr_problem_url = f"{base_url}/problemset/page/{page}"

        try:
            response = requests.get(curr_problem_url, headers=HEADERS)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"could not fetch problemset page {page}. Stopping. Reason: {e}")
            break

        cooked_data = BeautifulSoup(response.content, 'lxml')

        problem_table = cooked_data.find('table', class_ = 'datatable')
        if not problem_table:
            print(f"could not find the problem table on page {page}.")
            break

        problem_rows = problem_table.find_all('tr')[1:]

        for row in problem_rows:
            cells = row.find_all('td')
            
            problem_id = cells[0].find('a').text.strip()

            if problem_id in scraped_problem_ids:
                print(f"Skipping {problem_id} (already scraped).")
                continue

            print(f"processing {problem_id}")

            problem_link_tag = cells[1].find('a')
            problem_name = problem_link_tag.text.strip()

            problem_url = base_url + problem_link_tag['href']

            problem_tags = [tag.text.strip() for tag in cells[1].find_all('a', class_='rated-tag')]
#here
            time.sleep(random.uniform(1.5, 3))
            problem_html = problem_scraper(problem_url)

            if problem_html:
                file_path = os.path.join(problems, f"{problem_id}.html")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(problem_html)

                index['problems'][problem_id] = {
                    'name' : problem_name,
                    'url' : problem_url,
                    'tags' : problem_tags,
                    'local_file' : file_path
                }

                for tag in problem_tags:
                    if tag not in index['tags']:
                        index['tags'][tag] = []
                    index['tags'][tag].append(problem_id)

                scraped_problem_ids.add(problem_id)
    save_data(index)
    print("Scraping done dude?")


if __name__ == '__main__':
    main()