
from api_client.client import APIError


class AuthManager:
    def __init__(self, api_client):
        self.api_client = api_client
        self.admin = None

    def login(self, identifier, password):
        self.logout()

        token_data = self.api_client.post(
            "/auth/login",
            json={
                "identifier": identifier,
                "password": password,
            },
        )

        token = token_data.get("access_token")

        if not token:
            raise APIError("Server did not return an access token.")

        self.api_client.set_token(token)

        try:
            self.admin = self.api_client.get("/auth/me")
        except APIError:
            self.logout()
            raise

        return self.admin

    def get_current_admin(self):
        if not self.api_client.session.headers.get("Authorization"):
            return None

        self.admin = self.api_client.get("/auth/me")
        return self.admin

    def logout(self):
        self.api_client.clear_token()
        self.admin = None

    @property
    def is_authenticated(self):
        return self.admin is not None
