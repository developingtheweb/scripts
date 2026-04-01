#!/usr/bin/env python3
"""
Generate a Trello user token from your API key

This script will give you a URL to visit in your browser to authorize
your application and get a token.
"""

from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv('TRELLO_API_KEY')

print("=" * 70)
print("TRELLO TOKEN GENERATION")
print("=" * 70)
print()
print(f"Your API Key: {api_key}")
print()
print("To get your TOKEN, visit this URL in your browser:")
print()
print(f"https://trello.com/1/authorize?expiration=never&scope=read,write&response_type=token&name=Security%20Audit%20Importer&key={api_key}")
print()
print("After authorizing, Trello will show you a TOKEN.")
print("Copy that token and add it to your .env file as:")
print("TRELLO_TOKEN=<your_token_here>")
print()
print("=" * 70)
