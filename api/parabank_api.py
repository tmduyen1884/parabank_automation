import time

import allure
from playwright.sync_api import APIRequestContext, APIResponse

BANK = "services/bank/"


class ParaBankAPI:
    """Client mỏng bọc các REST endpoint của ParaBank (Playwright APIRequestContext)."""

    def __init__(self, request: APIRequestContext):
        self.request = _RetryingRequest(request)

    @allure.step("API: đăng nhập {username}")
    def login(self, username: str, password: str) -> APIResponse:
        return self.request.get(f"{BANK}login/{username}/{password}")

    @allure.step("API: lấy danh sách tài khoản của customer {customer_id}")
    def get_accounts(self, customer_id: int) -> APIResponse:
        return self.request.get(f"{BANK}customers/{customer_id}/accounts")

    @allure.step("API: lấy tài khoản {account_id}")
    def get_account(self, account_id: int) -> APIResponse:
        return self.request.get(f"{BANK}accounts/{account_id}")

    @allure.step("API: lấy giao dịch của tài khoản {account_id}")
    def get_transactions(self, account_id: int) -> APIResponse:
        return self.request.get(f"{BANK}accounts/{account_id}/transactions")

    @allure.step("API: mở tài khoản mới (type={account_type}) cho customer {customer_id}")
    def create_account(self, customer_id: int, account_type: int, from_account_id: int) -> APIResponse:
        return self.request.post(
            f"{BANK}createAccount",
            params={"customerId": customer_id, "newAccountType": account_type, "fromAccountId": from_account_id},
        )

    @allure.step("API: chuyển {amount} từ {from_id} sang {to_id}")
    def transfer(self, from_id: int, to_id: int, amount: float) -> APIResponse:
        return self.request.post(
            f"{BANK}transfer",
            params={"fromAccountId": from_id, "toAccountId": to_id, "amount": amount},
        )

    @allure.step("API: nạp {amount} vào tài khoản {account_id}")
    def deposit(self, account_id: int, amount: float) -> APIResponse:
        return self.request.post(f"{BANK}deposit", params={"accountId": account_id, "amount": amount})

    @allure.step("API: xin vay {amount} (trả trước {down_payment})")
    def request_loan(self, customer_id: int, amount: float, down_payment: float, from_account_id: int) -> APIResponse:
        return self.request.post(
            f"{BANK}requestLoan",
            params={"customerId": customer_id, "amount": amount, "downPayment": down_payment, "fromAccountId": from_account_id},
        )


class _RetryingRequest:
    """Bọc APIRequestContext: gặp HTTP 429 (Cloudflare rate limit) thì chờ rồi thử lại."""

    def __init__(self, request: APIRequestContext, retries: int = 4, wait: float = 15.0):
        self._request, self._retries, self._wait = request, retries, wait

    def _send(self, method: str, url: str, **kwargs) -> APIResponse:
        response = getattr(self._request, method)(url, **kwargs)
        for attempt in range(self._retries):
            if response.status != 429:
                break
            time.sleep(self._wait * (attempt + 1))
            response = getattr(self._request, method)(url, **kwargs)
        return response

    def get(self, url: str, **kwargs) -> APIResponse:
        return self._send("get", url, **kwargs)

    def post(self, url: str, **kwargs) -> APIResponse:
        return self._send("post", url, **kwargs)
