"""
Quick test of the API endpoints.
Run the Flask server first, then run this script.
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000"


def test_spec():
    print("\n=== Testing /api/spec ===")
    response = requests.get(f"{BASE_URL}/api/spec")
    print(f"Status: {response.status_code}")
    if response.ok:
        data = response.json()
        print(f"Priority count: {data.get('priority_count')}")
        print(f"Scenario count: {data.get('scenario_count')}")
        print(f"Maturity levels: {list(data.get('maturity_scale', {}).keys())}")
    else:
        print(f"Error: {response.text}")


def test_next():
    print("\n=== Testing /api/next ===")

    # Test 1: Empty selections (should return first dimension)
    print("\nTest 1: Empty selections")
    response = requests.post(
        f"{BASE_URL}/api/next",
        json={"selections": {}},
        headers={"Content-Type": "application/json"}
    )
    print(f"Status: {response.status_code}")
    if response.ok:
        data = response.json()
        print(f"Next dimension: {data.get('next_dimension')}")
        print(f"Options: {data.get('options')}")
        print(f"Done possible: {data.get('done_possible')}")

    # Test 2: Select surface=onedrive
    print("\nTest 2: Select surface=onedrive")
    response = requests.post(
        f"{BASE_URL}/api/next",
        json={"selections": {"surface": "onedrive"}},
        headers={"Content-Type": "application/json"}
    )
    if response.ok:
        data = response.json()
        print(f"Next dimension: {data.get('next_dimension')}")
        print(f"Options: {data.get('options')}")


def test_reveal():
    print("\n=== Testing /api/reveal ===")

    # Test with a complete selection
    selections = {
        "surface": "onedrive",
        "content_type": "files",
        "endpoint": "OD Web",
        "audience": "commercial"
    }

    print(f"\nSelections: {selections}")

    # Test with wrong guess
    print("\nGuess: basic")
    response = requests.post(
        f"{BASE_URL}/api/reveal",
        json={"selections": selections, "guess": "basic"},
        headers={"Content-Type": "application/json"}
    )
    if response.ok:
        data = response.json()
        print(f"Correct: {data.get('correct')}")
        print(f"Actual: {data.get('actual_priority')}")
        print(f"Current: {data.get('current_priority')}")
        print(f"Label: {data.get('scenario_label')}")


def main():
    print("Testing Priority Pathfinder API")
    print(f"Base URL: {BASE_URL}")

    try:
        test_spec()
        test_next()
        test_reveal()
        print("\n[OK] All tests completed")
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Could not connect to Flask server.")
        print("Make sure the server is running: python app.py")
    except Exception as e:
        print(f"\n[ERROR] {e}")


if __name__ == '__main__':
    main()
