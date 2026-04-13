import requests
import time

BASE_URL = "http://127.0.0.1:8000"

def test_endpoint(description, params=None):
    """Test the /stats endpoint and print results"""
    print(f"\n{description}")
    print("=" * 60)
    
    url = f"{BASE_URL}/stats"
    if params:
        print(f"Parameters: {params}")
    
    response = requests.get(url, params=params)
    print(f"Status Code: {response.status_code}")
    print(f"X-Cache Header: {response.headers.get('X-Cache', 'Not Present')}")
    print(f"Response: {response.json()}")
    
    return response

# Test 1: No filters - get all stats
test_endpoint("Test 1: No filters (all data)")

# Test 2: Repeat same request - should get cache HIT
time.sleep(0.1)
test_endpoint("Test 2: Same request (should be cache HIT)")

# Test 3: Filter by location
test_endpoint("Test 3: Filter by location=zone-a", {"location": "zone-a"})

# Test 4: Repeat location filter - should get cache HIT
test_endpoint("Test 4: Repeat location filter (should be cache HIT)", {"location": "zone-a"})

# Test 5: Filter by sensor
test_endpoint("Test 5: Filter by sensor=pressure", {"sensor": "pressure"})

# Test 6: Filter by location and sensor
test_endpoint("Test 6: Filter by location=zone-a and sensor=pressure", 
             {"location": "zone-a", "sensor": "pressure"})

# Test 7: Filter by date range
test_endpoint("Test 7: Filter by date range", 
             {"start_date": "2024-01-01T00:00:00.000Z", 
              "end_date": "2024-01-31T23:59:59.000Z"})

# Test 8: Repeat date range - should get cache HIT
test_endpoint("Test 8: Repeat date range (should be cache HIT)", 
             {"start_date": "2024-01-01T00:00:00.000Z", 
              "end_date": "2024-01-31T23:59:59.000Z"})

# Test 9: All filters combined
test_endpoint("Test 9: All filters combined", 
             {"location": "zone-a", 
              "sensor": "pressure",
              "start_date": "2024-01-01T00:00:00.000Z",
              "end_date": "2024-01-15T23:59:59.000Z"})

# Test 10: CORS check
print("\n" + "=" * 60)
print("Test 10: CORS Headers")
print("=" * 60)
response = requests.options(f"{BASE_URL}/stats")
print(f"Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin', 'Not Present')}")
print(f"Access-Control-Allow-Methods: {response.headers.get('access-control-allow-methods', 'Not Present')}")

print("\n" + "=" * 60)
print("All tests completed!")
print("=" * 60)
