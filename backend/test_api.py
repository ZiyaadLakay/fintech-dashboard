#!/usr/bin/env python3
"""
Simple test script to verify TymePay API endpoints

Run this after starting the backend to test all endpoints.

Usage:
    python test_api.py
"""

import requests
import json
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_URL = os.getenv("VITE_API_URL", "http://localhost:8000")


def print_response(title: str, response: requests.Response):
    """Pretty print response"""
    print(f"\n{'='*60}")
    print(f"📡 {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code} {response.reason}")
    try:
        data = response.json()
        print(f"Response:\n{json.dumps(data, indent=2, default=str)}")
    except:
        print(f"Response: {response.text}")


def test_health_check():
    """Test health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)
    return response.status_code == 200


def get_auth_token() -> str:
    """Get authentication token for test user"""
    payload = {
        "user_id": "00000000-0000-0000-0000-000000000000"
    }
    response = requests.post(f"{BASE_URL}/auth/token", json=payload)
    print_response("Get Auth Token", response)
    
    if response.status_code == 200:
        return response.json()["access_token"]
    return None


def test_create_payout(token: str) -> Dict[str, Any]:
    """Test creating a payout"""
    payload = {
        "amount": "100.00",
        "currency": "USD"
    }
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/payouts", json=payload, headers=headers)
    print_response("Create Payout", response)
    
    if response.status_code == 201:
        return response.json()
    return None


def test_list_payouts(token: str):
    """Test listing payouts"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/payouts?page=1&page_size=10", headers=headers)
    print_response("List Payouts", response)
    return response.status_code == 200


def test_get_payout(payout_id: str, token: str):
    """Test getting a specific payout"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/payouts/{payout_id}", headers=headers)
    print_response(f"Get Payout {payout_id}", response)
    return response.status_code == 200


def test_mock_provider_health():
    """Test mock provider health check"""
    response = requests.get(f"{BASE_URL}/mock/health")
    print_response("Mock Provider Health", response)
    return response.status_code == 200


def test_mock_payment(payout_id: str):
    """Test mock payment processing"""
    payload = {
        "payout_id": payout_id,
        "amount": "100.00",
        "currency": "USD"
    }
    response = requests.post(f"{BASE_URL}/mock/payments", json=payload)
    print_response("Mock Payment Request", response)
    
    if response.status_code == 200:
        return response.json()
    return None


def test_webhook(payout_id: str, transaction_id: str = None):
    """Test webhook endpoint"""
    payload = {
        "payout_id": payout_id,
        "status": "completed",
        "transaction_id": transaction_id or "txn_test123"
    }
    response = requests.post(
        f"{BASE_URL}/webhooks/payments",
        json=payload,
        headers={"X-Webhook-Signature": "test_signature_123"}
    )
    print_response("Webhook Processing", response)
    return response.status_code == 200


def run_complete_workflow():
    """Run a complete payout workflow"""
    print("\n" + "🚀 " * 30)
    print("Starting TymePay API Test Suite")
    print("🚀 " * 30)
    
    results = []
    
    # 1. Health check
    print("\n\n📋 Test 1: Health Check")
    results.append(("Health Check", test_health_check()))
    
    # 2. Mock provider health
    print("\n\n📋 Test 2: Mock Provider Health")
    results.append(("Mock Provider Health", test_mock_provider_health()))
    
    # 3. Get auth token
    print("\n\n📋 Test 3: Get Authentication Token")
    token = get_auth_token()
    results.append(("Get Auth Token", token is not None))
    
    if not token:
        print("\n❌ Failed to get authentication token, stopping tests")
        return print_summary(results)
    
    # 4. Create payout
    print("\n\n📋 Test 4: Create Payout (Authenticated)")
    payout = test_create_payout(token)
    results.append(("Create Payout", payout is not None))
    
    if not payout:
        print("\n❌ Failed to create payout, stopping tests")
        return print_summary(results)
    
    payout_id = payout["id"]
    
    # 5. List payouts
    print("\n\n📋 Test 5: List Payouts (Authenticated)")
    results.append(("List Payouts", test_list_payouts(token)))
    
    # 6. Get specific payout
    print("\n\n📋 Test 6: Get Specific Payout (Authenticated)")
    results.append(("Get Payout", test_get_payout(payout_id, token)))
    
    # 7. Send to mock provider
    print("\n\n📋 Test 7: Mock Payment Processing")
    mock_response = test_mock_payment(payout_id)
    results.append(("Mock Payment", mock_response is not None))
    
    transaction_id = mock_response.get("transaction_id") if mock_response else None
    
    # 8. Simulate webhook (processing)
    print("\n\n📋 Test 8: Webhook - Processing Status")
    webhook_payload = {
        "payout_id": payout_id,
        "status": "processing",
        "transaction_id": transaction_id
    }
    response = requests.post(f"{BASE_URL}/webhooks/payments", json=webhook_payload)
    print_response("Webhook - Processing", response)
    results.append(("Webhook Processing", response.status_code == 200))
    
    # 9. Simulate webhook (completed)
    print("\n\n📋 Test 9: Webhook - Completed Status")
    results.append(("Webhook Completed", test_webhook(payout_id, transaction_id)))
    
    # 10. Verify final status
    print("\n\n📋 Test 10: Verify Final Status (Authenticated)")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/payouts/{payout_id}", headers=headers)
    print_response("Final Payout Status", response)
    
    if response.status_code == 200:
        final_status = response.json().get("status")
        results.append(("Final Status Check", final_status == "completed"))
    else:
        results.append(("Final Status Check", False))
    
    # Print summary
    print_summary(results)


def print_summary(results):
    """Print test summary"""
    print("\n\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n{'=' * 60}")
    print(f"Results: {passed}/{total} tests passed")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    print(f"{'=' * 60}\n")
    
    if passed == total:
        print("🎉 All tests passed! The API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")


if __name__ == "__main__":
    try:
        run_complete_workflow()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to the API")
        print("Make sure the backend is running:")
        print("  ./scripts/start-dev.sh")
        print("  or")
        print("  uvicorn app.main:app --reload")
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

