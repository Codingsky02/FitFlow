import getpass
import secrets

import httpx

BASE_URL = "http://127.0.0.1:8000"
API_URL = f"{BASE_URL}/api/v1"


def run_tests():
    print("\n========== FITFLOW PLANS API TEST ==========\n")

    username = input("Admin username: ").strip()
    password = getpass.getpass("Admin password: ")

    client = httpx.Client(timeout=20)

    token = None
    plan_id = None

    try:
        # 1. Backend health
        response = client.get(f"{API_URL}/health")
        assert response.status_code == 200, response.text
        print("1. Backend health: PASS")

        # 2. Admin login
        response = client.post(
            f"{API_URL}/auth/login",
            json={
                "identifier": username,
                "password": password,
            },
        )

        print("Login status:", response.status_code)
        print("Login response:", response.text)

        assert response.status_code == 200, response.text

        token = response.json()["access_token"]
        print("2. Admin login: PASS")

        headers = {"Authorization": f"Bearer {token}"}

        # 3. Unauthorized access
        response = client.get(f"{API_URL}/plans/")
        assert response.status_code == 401
        print("3. Unauthorized access blocked: PASS")

        # 4. Invalid token
        response = client.get(
            f"{API_URL}/plans/",
            headers={"Authorization": "Bearer invalid.token.value"},
        )
        assert response.status_code == 401
        print("4. Invalid token rejected: PASS")

        # 5. List plans
        response = client.get(
            f"{API_URL}/plans/",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert isinstance(response.json(), list)
        print("5. List plans: PASS")

        # 6. Search plans
        response = client.get(
            f"{API_URL}/plans/search",
            params={"q": "FitFlow"},
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert isinstance(response.json(), list)
        print("6. Search plans: PASS")

        unique_id = secrets.token_hex(5)
        plan_name = f"FitFlow API Test {unique_id}"

        # 7. Create plan
        response = client.post(
            f"{API_URL}/plans/",
            headers=headers,
            json={
                "name": plan_name,
                "plan_type": "standard",
                "duration_days": 30,
                "price": "1200.00",
                "discount_percentage": "10.00",
                "description": "Temporary API testing plan",
            },
        )
        assert response.status_code == 201, response.text

        created_plan = response.json()
        plan_id = created_plan["id"]
        assert created_plan["name"] == plan_name
        print("7. Create plan: PASS")

        # 8. Get plan by ID
        response = client.get(
            f"{API_URL}/plans/{plan_id}",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert response.json()["id"] == plan_id
        print("8. Get plan by ID: PASS")

        # 9. Search created plan
        response = client.get(
            f"{API_URL}/plans/search",
            params={"q": unique_id},
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert any(item["id"] == plan_id for item in response.json())
        print("9. Search created plan: PASS")

        # 10. Update plan
        updated_name = f"{plan_name} Updated"

        response = client.patch(
            f"{API_URL}/plans/{plan_id}",
            headers=headers,
            json={
                "name": updated_name,
                "price": "1500.00",
                "discount_percentage": "15.00",
                "description": "Updated API testing plan",
            },
        )
        assert response.status_code == 200, response.text
        assert response.json()["name"] == updated_name
        print("10. Update plan: PASS")

        # 11. Deactivate plan
        response = client.post(
            f"{API_URL}/plans/{plan_id}/deactivate",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert response.json()["is_active"] is False
        print("11. Deactivate plan: PASS")

        # 12. Inactive plan hidden from active list
        response = client.get(
            f"{API_URL}/plans/",
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert all(item["id"] != plan_id for item in response.json())
        print("12. Inactive plan hidden from active list: PASS")

        # 13. Inactive plan record preserved
        response = client.get(
            f"{API_URL}/plans/",
            params={"active_only": False},
            headers=headers,
        )
        assert response.status_code == 200, response.text
        assert any(
            item["id"] == plan_id and item["is_active"] is False
            for item in response.json()
        )
        print("13. Plan record preserved: PASS")

        print("\n========== TEST COMPLETED ==========")

    finally:
        if token and plan_id:
            try:
                client.post(
                    f"{API_URL}/plans/{plan_id}/deactivate",
                    headers={"Authorization": f"Bearer {token}"},
                )
                print("Temporary test plan has been deactivated.")
            except httpx.HTTPError:
                print("Warning: Could not verify temporary plan cleanup.")

        client.close()


if __name__ == "__main__":
    run_tests()
