import requests

API = "https://api.twitch.tv/helix"
TOKEN_URL = "https://id.twitch.tv/oauth2/token"

class TwitchAPIError(RuntimeError):
    pass

class TwitchClient:
    """Read-only Twitch Helix client using an app access token."""
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id.strip()
        self.client_secret = client_secret.strip()
        self.token = None

    def _get_token(self):
        if not self.client_id or not self.client_secret:
            raise TwitchAPIError("Renseigne le Client ID et le Client Secret de ton application Twitch.")
        try:
            response = requests.post(TOKEN_URL, params={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "grant_type": "client_credentials",
            }, timeout=15)
            response.raise_for_status()
            self.token = response.json()["access_token"]
        except requests.RequestException as exc:
            raise TwitchAPIError(f"Authentification Twitch impossible : {exc}") from exc

    def get_stream(self, channel: str):
        if not self.token:
            self._get_token()
        headers = {
            "Client-Id": self.client_id,
            "Authorization": f"Bearer {self.token}",
        }
        try:
            response = requests.get(
                f"{API}/streams",
                headers=headers,
                params={"user_login": channel},
                timeout=15,
            )
            if response.status_code == 401:
                self.token = None
                self._get_token()
                headers["Authorization"] = f"Bearer {self.token}"
                response = requests.get(
                    f"{API}/streams", headers=headers,
                    params={"user_login": channel}, timeout=15
                )
            response.raise_for_status()
            data = response.json().get("data", [])
            return data[0] if data else None
        except requests.RequestException as exc:
            raise TwitchAPIError(f"Erreur API Twitch : {exc}") from exc
