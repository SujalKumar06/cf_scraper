import requests
import json
import time

# The official API endpoint for the problemset
API_URL = "https://codeforces.com/api/problemset.problems"

print("Fetching data from Codeforces API...")

try:
    # A single, simple request. No headers, no cookies, no pain.
    response = requests.get(API_URL)
    response.raise_for_status() # This will check for errors (like 404, 500)

    # The API gives us JSON directly
    data = response.json()

    if data['status'] == 'OK':
        print("API request successful!")
        
        # The problems are in the 'problems' key of the 'result' object
        problems = data['result']['problems']
        # The problem statistics are in a separate list
        stats = data['result']['problemStatistics']

        print(f"Found {len(problems)} problems.")

        # Let's save this clean data to a file
        with open('cf_api_data.json', 'w') as f:
            json.dump(data, f, indent=4)
        
        print("Successfully saved all problem data to cf_api_data.json")

    else:
        print(f"API returned an error: {data.get('comment', 'No comment')}")

except requests.exceptions.RequestException as e:
    print(f"An error occurred: {e}")