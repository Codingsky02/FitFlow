
import getpass
from datetime import date

import httpx


BASE_URL = "http://127.0.0.1:8000"
API_URL = f"{BASE_URL}/api/v1"


def run_tests():
    print("\n========== FITFLOW MEMBERSHIPS API TEST ==========\n")

    username = input("Admin username: ").strip()
    password = getpass.getpass("Admin password: ")

    member_id = int(input("Existing active member ID: ").strip())
    plan_id = int(input("Existing active plan ID: ").strip())

    client = httpx.Client(timeout=20)

    token = None
    membership_id = None

    try:
        # 1. Backend health
        response = client.get(f"{API_URL}/health")
        assert response.status_code == 200, response.text
        print("1. Backend health: PASS")

        # 2. Login
        response = client.post(
            f"{API_URL}/auth/login",
            json={
                "identifier": username,
                "password": password,
            },
        )
        assert response.status_code == 200, response.text

        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("2. Admin login: PASS")

        # 3. Unauthorized access
        response = client.get(f"{API_URL}/memberships/")
        assert response.status_code == 401
        print("3. Unauthorized access blocked: PASS")

        # 4. Invalid token
        response = client.get(
            f"{API_URL}/memberships/",
            headers={"Authorization": "Bearer invalid.token.value"},
        )
        assert response.status_code == 401
        print("4. Invalid token rejected: PASS")

        # 5. List memberships
        response = client.get(
            f"{API_URL}/memberships/",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert isinstance(response.json(), list)
        print("5. List memberships: PASS")

        # 6. List member memberships
        response = client.get(
            f"{API_URL}/memberships/member/{member_id}",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert isinstance(response.json(), list)
        print("6. Member-wise memberships: PASS")

        # 7. Create membership
        response = client.post(
            f"{API_URL}/memberships/",
            headers=headers,
            json={
                "member_id": member_id,
                "plan_id": plan_id,
                "start_date": date.today().isoformat(),
            },
        )
        assert response.status_code == 201, response.text

        created = response.json()
        membership_id = created["id"]

        assert created["member_id"] == member_id
        assert created["plan_id"] == plan_id
        assert created["status"] == "active"
        print("7. Create membership: PASS")

        # 8. Get membership by ID
        response = client.get(
            f"{API_URL}/memberships/{membership_id}",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert response.json()["id"] == membership_id
        print("8. Get membership by ID: PASS")

        # 9. Verify membership in member-wise list
        response = client.get(
            f"{API_URL}/memberships/member/{member_id}",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert any(
            item["id"] == membership_id
            for item in response.json()
        )
        print("9. Created membership found in member list: PASS")

        # 10. Filter by active status
        response = client.get(
            f"{API_URL}/memberships/",
            params={"status": "active"},
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert any(
            item["id"] == membership_id
            for item in response.json()
        )
        print("10. Filter active memberships: PASS")

        # 11. Freeze membership
        response = client.post(
            f"{API_URL}/memberships/{membership_id}/freeze",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "frozen"
        print("11. Freeze membership: PASS")

        # 12. Unfreeze membership
        response = client.post(
            f"{API_URL}/memberships/{membership_id}/unfreeze",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "active"
        print("12. Unfreeze membership: PASS")

        # 13. Update status to expired
        response = client.patch(
            f"{API_URL}/memberships/{membership_id}/status",
            headers=headers,
            json={"status": "expired"},
        )
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "expired"
        print("13. Update membership status: PASS")

        # 14. Cancel membership
        response = client.patch(
            f"{API_URL}/memberships/{membership_id}/status",
            headers=headers,
            json={"status": "cancelled"},
        )
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "cancelled"
        print("14. Cancel membership: PASS")

        # 15. Verify record preserved
        response = client.get(
            f"{API_URL}/memberships/{membership_id}",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "cancelled"
        print("15. Membership record preserved: PASS")

        print("\n========== TEST COMPLETED ==========")

    finally:
        if token and membership_id:
            try:
                client.patch(
                    f"{API_URL}/memberships/{membership_id}/status",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"status": "cancelled"},
                )
                print("Temporary membership marked as cancelled.")
            except httpx.HTTPError:
                print("Warning: Could not verify membership cleanup.")

        client.close()


if __name__ == "__main__":
    run_tests()
