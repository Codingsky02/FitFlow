
from getpass import getpass
from decimal import Decimal
from datetime import datetime

import httpx


BASE_URL = "http://127.0.0.1:8000/api/v1"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def run_tests():
    print("\n========== FITFLOW PAYMENTS API TEST ==========\n")

    username = input("Admin username: ").strip()
    password = getpass("Admin password: ")

    member_id = int(input("Existing member ID: ").strip())
    membership_id = int(
        input("Membership ID belonging to this member: ").strip()
    )

    with httpx.Client(timeout=20) as client:

        # 1. Backend health
        response = client.get(
            f"{BASE_URL}/health"
        )

        check(response.status_code == 200, response.text)
        print("1. Backend health: PASS")

        # 2. Admin login
        response = client.post(
            f"{BASE_URL}/auth/login",
            json={
                "identifier": username,
                "password": password,
            },
        )

        check(response.status_code == 200, response.text)

        token = response.json()["access_token"]

        headers = {
            "Authorization": f"Bearer {token}"
        }

        print("2. Admin login: PASS")

        # 3. Unauthorized access
        response = client.get(
            f"{BASE_URL}/payments/"
        )

        check(response.status_code == 401, response.text)
        print("3. Unauthorized access blocked: PASS")

        # 4. Invalid token
        response = client.get(
            f"{BASE_URL}/payments/",
            headers={
                "Authorization": "Bearer invalid.token.value"
            },
        )

        check(response.status_code == 401, response.text)
        print("4. Invalid token rejected: PASS")

        # 5. List payments
        response = client.get(
            f"{BASE_URL}/payments/",
            headers=headers,
        )

        check(response.status_code == 200, response.text)
        check(
            isinstance(response.json(), list),
            "Expected a list of payments",
        )

        print("5. List payments: PASS")

        # 6. Member-wise payments
        response = client.get(
            f"{BASE_URL}/payments/member/{member_id}",
            headers=headers,
        )

        check(response.status_code == 200, response.text)
        check(
            isinstance(response.json(), list),
            "Expected a list of member payments",
        )

        print("6. Member-wise payments: PASS")

        # 7. Membership-wise payments
        response = client.get(
            f"{BASE_URL}/payments/membership/{membership_id}",
            headers=headers,
        )

        check(response.status_code == 200, response.text)
        check(
            isinstance(response.json(), list),
            "Expected a list of membership payments",
        )

        print("7. Membership-wise payments: PASS")

        # 8. Total received
        response = client.get(
            f"{BASE_URL}/payments/analytics/total-received",
            headers=headers,
        )

        check(response.status_code == 200, response.text)

        total_before = Decimal(
            str(response.json()["total_received"])
        )

        print("8. Total received analytics: PASS")

        # 9. Invalid payment target
        response = client.post(
            f"{BASE_URL}/payments/",
            headers=headers,
            json={
                "member_id": member_id,
                "amount": "1.00",
                "payment_method": "upi",
                "payment_status": "pending",
            },
        )

        check(response.status_code == 400, response.text)

        print("9. Payment without target rejected: PASS")

        # 10. Create test payment
        transaction_reference = (
            "PAYMENT-API-TEST-"
            + datetime.now().strftime("%Y%m%d%H%M%S%f")
        )

        response = client.post(
            f"{BASE_URL}/payments/",
            headers=headers,
            json={
                "member_id": member_id,
                "membership_id": membership_id,
                "amount": "1.00",
                "payment_method": "upi",
                "payment_status": "pending",
                "transaction_reference": transaction_reference,
                "notes": "FitFlow Payments API test",
            },
        )

        check(response.status_code == 201, response.text)

        payment = response.json()
        payment_id = payment["id"]

        check(
            payment["member_id"] == member_id,
            "Member ID mismatch",
        )

        check(
            payment["membership_id"] == membership_id,
            "Membership ID mismatch",
        )

        check(
            payment["payment_status"] == "pending",
            "Initial payment status mismatch",
        )

        print("10. Create payment: PASS")

        # 11. Get payment details
        response = client.get(
            f"{BASE_URL}/payments/{payment_id}",
            headers=headers,
        )

        check(response.status_code == 200, response.text)

        check(
            response.json()["id"] == payment_id,
            "Payment ID mismatch",
        )

        print("11. Get payment details: PASS")

        # 12. Verify member-wise payment
        response = client.get(
            f"{BASE_URL}/payments/member/{member_id}",
            headers=headers,
        )

        check(response.status_code == 200, response.text)

        check(
            any(
                p["id"] == payment_id
                for p in response.json()
            ),
            "Payment missing from member payments",
        )

        print("12. Payment found in member history: PASS")

        # 13. Verify membership-wise payment
        response = client.get(
            f"{BASE_URL}/payments/membership/{membership_id}",
            headers=headers,
        )

        check(response.status_code == 200, response.text)

        check(
            any(
                p["id"] == payment_id
                for p in response.json()
            ),
            "Payment missing from membership payments",
        )

        print("13. Payment found in membership history: PASS")

        # 14. Update payment status to failed
        response = client.patch(
            f"{BASE_URL}/payments/{payment_id}/status",
            headers=headers,
            json={
                "payment_status": "failed"
            },
        )

        check(response.status_code == 200, response.text)

        check(
            response.json()["payment_status"] == "failed",
            "Failed status update unsuccessful",
        )

        print("14. Update payment status: PASS")

        # 15. Update payment status to refunded
        response = client.patch(
            f"{BASE_URL}/payments/{payment_id}/status",
            headers=headers,
            json={
                "payment_status": "refunded"
            },
        )

        check(response.status_code == 200, response.text)

        check(
            response.json()["payment_status"] == "refunded",
            "Refunded status update unsuccessful",
        )

        print("15. Mark payment as refunded: PASS")

        # 16. Verify refunded payment does not increase total
        response = client.get(
            f"{BASE_URL}/payments/analytics/total-received",
            headers=headers,
        )

        check(response.status_code == 200, response.text)

        total_after = Decimal(
            str(response.json()["total_received"])
        )

        check(
            total_after == total_before,
            "Refunded test payment changed total received",
        )

        print(
            "16. Refunded payment excluded from received total: PASS"
        )

        # 17. Verify payment record preserved
        response = client.get(
            f"{BASE_URL}/payments/{payment_id}",
            headers=headers,
        )

        check(response.status_code == 200, response.text)

        check(
            response.json()["payment_status"] == "refunded",
            "Payment record was not preserved as refunded",
        )

        print("17. Payment record preserved: PASS")

    print("\n========== TEST COMPLETED ==========")
    print("Test payment marked as refunded.")
    print("Payment record was not deleted.")


if __name__ == "__main__":
    run_tests()
