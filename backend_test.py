#!/usr/bin/env python3
"""
Lightning Safe Farmer Backend API Test Suite
Tests all backend endpoints comprehensively
"""

import requests
import json
import time
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://storm-guard-farm.preview.emergentagent.com/api"

def test_health_check():
    """Test GET /api/ - Health check endpoint"""
    print("\n=== Testing Health Check Endpoint ===")
    try:
        response = requests.get(f"{BACKEND_URL}/")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("message") == "Lightning Safe Farmer API" and data.get("version") == "1.0":
                print("✅ Health check PASSED")
                return True
            else:
                print("❌ Health check FAILED - Incorrect response data")
                return False
        else:
            print("❌ Health check FAILED - Wrong status code")
            return False
    except Exception as e:
        print(f"❌ Health check FAILED - Exception: {e}")
        return False

def test_weather_check_normal():
    """Test GET /api/weather/check - Normal weather check"""
    print("\n=== Testing Weather Check (Normal) ===")
    try:
        params = {
            "latitude": 12.9716,
            "longitude": 77.5946
        }
        response = requests.get(f"{BACKEND_URL}/weather/check", params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
            
            # Validate response structure
            required_fields = ["level", "message_en", "message_kn", "weather", "timestamp"]
            if all(field in data for field in required_fields):
                weather = data["weather"]
                weather_fields = ["temperature", "humidity", "precipitation", "clouds", "thunderstorm_probability", "wind_speed", "description"]
                if all(field in weather for field in weather_fields):
                    print("✅ Weather check (normal) PASSED")
                    return True, data
                else:
                    print("❌ Weather check (normal) FAILED - Missing weather fields")
                    return False, None
            else:
                print("❌ Weather check (normal) FAILED - Missing required fields")
                return False, None
        else:
            print("❌ Weather check (normal) FAILED - Wrong status code")
            return False, None
    except Exception as e:
        print(f"❌ Weather check (normal) FAILED - Exception: {e}")
        return False, None

def test_weather_check_yellow_simulation():
    """Test GET /api/weather/check - Yellow alert simulation"""
    print("\n=== Testing Weather Check (Yellow Simulation) ===")
    try:
        params = {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "simulate": "yellow"
        }
        response = requests.get(f"{BACKEND_URL}/weather/check", params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
            
            if data.get("level") == "yellow":
                print("✅ Weather check (yellow simulation) PASSED")
                return True, data
            else:
                print(f"❌ Weather check (yellow simulation) FAILED - Expected level 'yellow', got '{data.get('level')}'")
                return False, None
        else:
            print("❌ Weather check (yellow simulation) FAILED - Wrong status code")
            return False, None
    except Exception as e:
        print(f"❌ Weather check (yellow simulation) FAILED - Exception: {e}")
        return False, None

def test_weather_check_red_simulation():
    """Test GET /api/weather/check - Red alert simulation"""
    print("\n=== Testing Weather Check (Red Simulation) ===")
    try:
        params = {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "simulate": "red"
        }
        response = requests.get(f"{BACKEND_URL}/weather/check", params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
            
            if data.get("level") == "red":
                print("✅ Weather check (red simulation) PASSED")
                return True, data
            else:
                print(f"❌ Weather check (red simulation) FAILED - Expected level 'red', got '{data.get('level')}'")
                return False, None
        else:
            print("❌ Weather check (red simulation) FAILED - Wrong status code")
            return False, None
    except Exception as e:
        print(f"❌ Weather check (red simulation) FAILED - Exception: {e}")
        return False, None

def test_save_location():
    """Test POST /api/location/save - Save farmer location"""
    print("\n=== Testing Save Location ===")
    try:
        data = {
            "farmer_id": "farmer_001",
            "location": {
                "latitude": 12.9716,
                "longitude": 77.5946,
                "address": "Bangalore"
            }
        }
        response = requests.post(f"{BACKEND_URL}/location/save", params={"farmer_id": data["farmer_id"]}, json=data["location"])
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("status") == "success":
                print("✅ Save location PASSED")
                return True
            else:
                print("❌ Save location FAILED - Status not success")
                return False
        else:
            print("❌ Save location FAILED - Wrong status code")
            return False
    except Exception as e:
        print(f"❌ Save location FAILED - Exception: {e}")
        return False

def test_get_location():
    """Test GET /api/location/{farmer_id} - Get farmer location"""
    print("\n=== Testing Get Location ===")
    try:
        farmer_id = "farmer_001"
        response = requests.get(f"{BACKEND_URL}/location/{farmer_id}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
            
            # Validate response structure
            required_fields = ["id", "farmer_id", "location", "created_at"]
            if all(field in data for field in required_fields):
                location = data["location"]
                if "latitude" in location and "longitude" in location:
                    print("✅ Get location PASSED")
                    return True
                else:
                    print("❌ Get location FAILED - Missing location coordinates")
                    return False
            else:
                print("❌ Get location FAILED - Missing required fields")
                return False
        else:
            print("❌ Get location FAILED - Wrong status code")
            return False
    except Exception as e:
        print(f"❌ Get location FAILED - Exception: {e}")
        return False

def test_save_alert():
    """Test POST /api/alerts/save - Save alert to history"""
    print("\n=== Testing Save Alert ===")
    try:
        data = {
            "farmer_id": "farmer_001",
            "alert_level": "yellow",
            "message_en": "Test alert",
            "message_kn": "ಪರೀಕ್ಷಾ ಎಚ್ಚರಿಕೆ",
            "location": {
                "latitude": 12.9716,
                "longitude": 77.5946
            }
        }
        response = requests.post(f"{BACKEND_URL}/alerts/save", params=data, json=data["location"])
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("status") == "success":
                print("✅ Save alert PASSED")
                return True
            else:
                print("❌ Save alert FAILED - Status not success")
                return False
        else:
            print("❌ Save alert FAILED - Wrong status code")
            return False
    except Exception as e:
        print(f"❌ Save alert FAILED - Exception: {e}")
        return False

def test_get_alert_history():
    """Test GET /api/alerts/history/{farmer_id} - Get alert history"""
    print("\n=== Testing Get Alert History ===")
    try:
        farmer_id = "farmer_001"
        response = requests.get(f"{BACKEND_URL}/alerts/history/{farmer_id}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
            
            if isinstance(data, list):
                if len(data) > 0:
                    # Validate first alert structure
                    alert = data[0]
                    required_fields = ["id", "farmer_id", "alert_level", "message_en", "message_kn", "location", "timestamp"]
                    if all(field in alert for field in required_fields):
                        print("✅ Get alert history PASSED")
                        return True
                    else:
                        print("❌ Get alert history FAILED - Missing required fields in alert")
                        return False
                else:
                    print("✅ Get alert history PASSED (empty list)")
                    return True
            else:
                print("❌ Get alert history FAILED - Response not a list")
                return False
        else:
            print("❌ Get alert history FAILED - Wrong status code")
            return False
    except Exception as e:
        print(f"❌ Get alert history FAILED - Exception: {e}")
        return False

def test_lightning_risk_calculation():
    """Test lightning risk calculation logic by checking different scenarios"""
    print("\n=== Testing Lightning Risk Calculation Logic ===")
    
    # Test red alert conditions
    print("\n--- Testing Red Alert Conditions ---")
    red_passed = 0
    red_total = 0
    
    # Test multiple red simulations to verify consistency
    for i in range(3):
        success, data = test_weather_check_red_simulation()
        red_total += 1
        if success and data and data.get("level") == "red":
            red_passed += 1
            weather = data.get("weather", {})
            thunderstorm_prob = weather.get("thunderstorm_probability", 0)
            clouds = weather.get("clouds", 0)
            print(f"  Red test {i+1}: Thunderstorm={thunderstorm_prob}%, Clouds={clouds}%")
            
            # Verify red logic: thunderstorm >= 70 OR (thunderstorm >= 60 AND clouds >= 80)
            if thunderstorm_prob >= 70 or (thunderstorm_prob >= 60 and clouds >= 80):
                print(f"  ✅ Red logic correct for test {i+1}")
            else:
                print(f"  ❌ Red logic incorrect for test {i+1}")
    
    # Test yellow alert conditions
    print("\n--- Testing Yellow Alert Conditions ---")
    yellow_passed = 0
    yellow_total = 0
    
    for i in range(3):
        success, data = test_weather_check_yellow_simulation()
        yellow_total += 1
        if success and data and data.get("level") == "yellow":
            yellow_passed += 1
            weather = data.get("weather", {})
            thunderstorm_prob = weather.get("thunderstorm_probability", 0)
            clouds = weather.get("clouds", 0)
            precipitation = weather.get("precipitation", 0)
            print(f"  Yellow test {i+1}: Thunderstorm={thunderstorm_prob}%, Clouds={clouds}%, Precipitation={precipitation}mm")
            
            # Verify yellow logic: thunderstorm >= 45 OR (clouds >= 70 AND precipitation >= 5)
            if thunderstorm_prob >= 45 or (clouds >= 70 and precipitation >= 5):
                print(f"  ✅ Yellow logic correct for test {i+1}")
            else:
                print(f"  ❌ Yellow logic incorrect for test {i+1}")
    
    print(f"\nRisk Calculation Summary:")
    print(f"Red alerts: {red_passed}/{red_total} passed")
    print(f"Yellow alerts: {yellow_passed}/{yellow_total} passed")
    
    if red_passed == red_total and yellow_passed == yellow_total:
        print("✅ Lightning risk calculation logic PASSED")
        return True
    else:
        print("❌ Lightning risk calculation logic FAILED")
        return False

def test_bilingual_messages():
    """Test bilingual message support"""
    print("\n=== Testing Bilingual Messages ===")
    
    # Test all alert levels for bilingual support
    test_cases = [
        ("normal", None),
        ("yellow", "yellow"),
        ("red", "red")
    ]
    
    all_passed = True
    
    for case_name, simulate in test_cases:
        print(f"\n--- Testing {case_name} messages ---")
        try:
            params = {"latitude": 12.9716, "longitude": 77.5946}
            if simulate:
                params["simulate"] = simulate
                
            response = requests.get(f"{BACKEND_URL}/weather/check", params=params)
            
            if response.status_code == 200:
                data = response.json()
                message_en = data.get("message_en", "")
                message_kn = data.get("message_kn", "")
                
                if message_en and message_kn:
                    print(f"  English: {message_en}")
                    print(f"  Kannada: {message_kn}")
                    print(f"  ✅ {case_name} bilingual messages present")
                else:
                    print(f"  ❌ {case_name} missing bilingual messages")
                    all_passed = False
            else:
                print(f"  ❌ {case_name} API call failed")
                all_passed = False
        except Exception as e:
            print(f"  ❌ {case_name} exception: {e}")
            all_passed = False
    
    if all_passed:
        print("\n✅ Bilingual messages PASSED")
        return True
    else:
        print("\n❌ Bilingual messages FAILED")
        return False

def run_all_tests():
    """Run all backend tests"""
    print("🌩️ Lightning Safe Farmer Backend API Test Suite")
    print("=" * 60)
    
    test_results = []
    
    # Core API tests
    test_results.append(("Health Check", test_health_check()))
    test_results.append(("Weather Check Normal", test_weather_check_normal()[0]))
    test_results.append(("Weather Check Yellow", test_weather_check_yellow_simulation()[0]))
    test_results.append(("Weather Check Red", test_weather_check_red_simulation()[0]))
    
    # Database operations
    test_results.append(("Save Location", test_save_location()))
    test_results.append(("Get Location", test_get_location()))
    test_results.append(("Save Alert", test_save_alert()))
    test_results.append(("Get Alert History", test_get_alert_history()))
    
    # Logic validation
    test_results.append(("Lightning Risk Logic", test_lightning_risk_calculation()))
    test_results.append(("Bilingual Messages", test_bilingual_messages()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    
    if passed == total:
        print("🎉 All tests PASSED! Backend API is working correctly.")
        return True
    else:
        print("⚠️  Some tests FAILED. Check the details above.")
        return False

if __name__ == "__main__":
    run_all_tests()