"""Read-only async Raiffeisen client using HA's shared HTTP session."""
import asyncio
import re
from aiohttp import ClientError, ClientSession, ClientTimeout
from .const import API_URL
from .models import ApiDataError, MortgageRate, parse_products

class ApiError(Exception):
    """HTTP or connection error."""
class ApiAccessError(ApiError):
    """Bank context or request was rejected."""
class ApiRateLimitError(ApiError):
    """API rate limit reached."""

class RaiffeisenClient:
    def __init__(self, session: ClientSession, bankcode: str) -> None:
        if not isinstance(bankcode, str) or re.fullmatch(r"[0-9]{4}", bankcode) is None:
            raise ValueError("bankcode must contain exactly four digits")
        self.session = session
        self.bankcode = bankcode

    @property
    def headers(self) -> dict[str, str]:
        return {"Accept": "application/json", "Content-Type": "application/json",
                "x-rai-bankcode": self.bankcode, "x-rai-channel": "INFORMATION"}

    async def async_get_rates(self) -> dict[str, MortgageRate]:
        try:
            async with self.session.get(API_URL, headers=self.headers,
                timeout=ClientTimeout(total=30), allow_redirects=False) as response:
                if response.status in (401, 403):
                    raise ApiAccessError(f"HTTP {response.status}: request/bank context rejected")
                if response.status == 429:
                    raise ApiRateLimitError("HTTP 429: API rate limit reached")
                if response.status != 200:
                    raise ApiError(f"API returned HTTP {response.status}")
                try:
                    payload = await response.json()
                except (ValueError, UnicodeError) as err:
                    raise ApiDataError("API returned invalid JSON") from err
                return parse_products(payload)
        except (ClientError, asyncio.TimeoutError) as err:
            raise ApiError("API network, timeout or content-type error") from err
