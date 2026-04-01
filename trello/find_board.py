#!/usr/bin/env python3
"""
Helper script to find your Trello board ID
"""

import requests
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv('TRELLO_API_KEY')
token = os.getenv('TRELLO_TOKEN')

print("Testing Trello API credentials...\n")
print(f"API Key: {api_key}")
print(f"Token: {token[:20]}...{token[-10:]}\n")

# Test authentication
endpoints = [
    ("members/me", "Get current user"),
    ("members/me/boards", "Get user boards"),
]

for endpoint, description in endpoints:
    print(f"Testing: {description}")
    url = f"https://api.trello.com/1/{endpoint}"

    try:
        response = requests.get(url, params={'key': api_key, 'token': token})
        print(f"   Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            if endpoint == "members/me/boards":
                print(f"   ✅ Success! Found {len(data)} boards:\n")
                for board in data:
                    print(f"   📋 Name: {board['name']}")
                    print(f"      ID: {board['id']}")
                    print(f"      URL: {board['url']}")
                    print()
            else:
                print(f"   ✅ Success!")
                if isinstance(data, dict) and 'username' in data:
                    print(f"   Username: {data.get('username')}")
                    print(f"   Full Name: {data.get('fullName')}")
        else:
            print(f"   ❌ Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")

    print()
