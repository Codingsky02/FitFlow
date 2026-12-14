
import requests

from config.settings import API_BASE_URL, API_TIMEOUT


class APIError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


class APIClient:
    def __init__(self, base_url=None, timeout=None):
        self.base_url = (base_url or API_BASE_URL).rstrip("/")
        self.timeout = timeout or API_TIMEOUT
        self.session = requests.Session()

    def set_token(self, token):
        self.session.headers.update({
            "Authorization": f"Bearer {token}"
        })

    def clear_token(self):
        self.session.headers.pop("Authorization", None)

    def request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=self.timeout,
                **kwargs,
            )

        except requests.RequestException as exc:
            raise APIError(
                "Unable to connect to FitFlow server."
            ) from exc

        if not response.ok:
            try:
                error_data = response.json()
                message = error_data.get("detail", response.reason)
            except ValueError:
                message = response.reason or "API request failed."

            raise APIError(
                str(message),
                status_code=response.status_code,
            )

        if response.status_code == 204 or not response.content:
            return None

        try:
            return response.json()
        except ValueError as exc:
            raise APIError(
                "Server returned an invalid response.",
                status_code=response.status_code,
            ) from exc

    def get(self, endpoint, params=None):
        return self.request("GET", endpoint, params=params)

    def post(self, endpoint, json=None):
        return self.request("POST", endpoint, json=json)

    def patch(self, endpoint, json=None):
        return self.request("PATCH", endpoint, json=json)

    def delete(self, endpoint):
        return self.request("DELETE", endpoint)

    def close(self):
        self.session.close()
