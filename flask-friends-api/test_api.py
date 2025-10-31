"""
Test script for Friends API
Run this to test all endpoints
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def print_response(response, title):
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"{'='*50}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

def test_api():
    print("\n" + "="*60)
    print("Flask Friends API - Automated Test Suite")
    print("="*60)
    
    # Test 1: Get all characters with pagination
    print("\n1. Testing GET /characters with pagination")
    response = requests.get(f"{BASE_URL}/characters?page=1&per_page=5")
    print_response(response, "GET /characters - Page 1")
    
    # Test 2: Search by first name
    print("\n2. Testing search by first_name")
    response = requests.get(f"{BASE_URL}/characters/search?first_name=Phoebe")
    print_response(response, "SEARCH by first_name=Phoebe")
    
    # Test 3: Search by last name
    print("\n3. Testing search by last_name")
    response = requests.get(f"{BASE_URL}/characters/search?last_name=Geller")
    print_response(response, "SEARCH by last_name=Geller")
    
    # Test 4: Create new character
    print("\n4. Testing POST /characters")
    new_character = {
        "first_name": "Gunther",
        "last_name": "Central-Perk"
    }
    response = requests.post(
        f"{BASE_URL}/characters",
        json=new_character,
        headers={"Content-Type": "application/json"}
    )
    print_response(response, "POST /characters - Create")
    
    if response.status_code == 201:
        created_id = response.json().get('data', {}).get('id')
        
        # Test 5: Get single character
        if created_id:
            print(f"\n5. Testing GET /characters/{created_id}")
            response = requests.get(f"{BASE_URL}/characters/{created_id}")
            print_response(response, f"GET /characters/{created_id}")
        
        # Test 6: Update character
        if created_id:
            print(f"\n6. Testing PUT /characters/{created_id}")
            update_data = {
                "first_name": "Gunther",
                "last_name": "Updated-Name"
            }
            response = requests.put(
                f"{BASE_URL}/characters/{created_id}",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            print_response(response, f"PUT /characters/{created_id} - Update")
        
        # Test 7: Delete character
        if created_id:
            print(f"\n7. Testing DELETE /characters/{created_id}")
            response = requests.delete(f"{BASE_URL}/characters/{created_id}")
            print_response(response, f"DELETE /characters/{created_id}")
    
    # Test 8: Error handling - Invalid ID
    print("\n8. Testing error handling - Invalid ID")
    response = requests.get(f"{BASE_URL}/characters/99999")
    print_response(response, "GET /characters/99999 - Should return 404")
    
    # Test 9: Error handling - Missing data
    print("\n9. Testing error handling - Missing data in POST")
    response = requests.post(
        f"{BASE_URL}/characters",
        json={},
        headers={"Content-Type": "application/json"}
    )
    print_response(response, "POST with empty data - Should return 400")
    
    # Test 10: Pagination edge cases
    print("\n10. Testing pagination with page 2")
    response = requests.get(f"{BASE_URL}/characters?page=2&per_page=5")
    print_response(response, "GET /characters - Page 2")
    
    print("\n" + "="*60)
    print("✓ All tests completed!")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("\n" + "="*60)
        print("ERROR: Could not connect to the API")
        print("="*60)
        print("Make sure the Flask app is running:")
        print("  python app.py")
        print("="*60 + "\n")
    except Exception as e:
        print(f"\nError running tests: {e}\n")
