#!/usr/bin/env python3
"""Check what lists exist on the board"""

import requests
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv('TRELLO_API_KEY')
token = os.getenv('TRELLO_TOKEN')
board_id = os.getenv('TRELLO_BOARD_ID')

url = f"https://api.trello.com/1/boards/{board_id}/lists"
response = requests.get(url, params={'key': api_key, 'token': token})

if response.status_code == 200:
    lists = response.json()
    print(f"Found {len(lists)} lists on board:\n")
    for lst in lists:
        print(f"  - Name: '{lst['name']}'")
        print(f"    ID: {lst['id']}")
        print()
else:
    print(f"Error: {response.status_code}")
    print(response.text)
