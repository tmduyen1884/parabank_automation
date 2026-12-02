import re
import allure
from pages.base_page import BasePage


def to_money(text: str) -> float:
    """'$1,234.50' -> 1234.5 ; '-$5.00' -> -5.0"""
    return float(re.sub(r"[^\d.\-]", "", text))


class OpenAccountPage(BasePage):
    TYPE = "#type"
    FROM = "#fromAccountId"
    SUBMIT = "input[value='Open New Account']"
    NEW_ID = "#newAccountId"
    RESULT = "#openAccountResult"
    CHECKING, SAVINGS = "0", "1"

    @allure.step("Mở trang Open New Account")
    def open(self) -> None:
        self.navigate("openaccount.htm")
        self.wait_for_selector(f"{self.FROM} option", state="attached")

    @allure.step("Mở tài khoản mới (type={account_type})")
    def open_account(self, account_type: str) -> str:
        self.page.select_option(self.TYPE, account_type)
        self.click(self.SUBMIT)
        self.wait_for_selector(self.NEW_ID)
        return self.get_text(self.NEW_ID)

    def get_result(self) -> str:
        return self.get_text(self.RESULT)


class OverviewPage(BasePage):
    TABLE = "#accountTable"
    LINKS = "#accountTable a"

    @allure.step("Mở trang Accounts Overview")
    def open(self) -> None:
        self.navigate("overview.htm")
        self.wait_for_selector(self.LINKS)

    @allure.step("Lấy danh sách số tài khoản")
    def account_ids(self) -> list[str]:
        return self.find(self.LINKS).all_inner_texts()

    @allure.step("Lấy số dư của tài khoản {account_id}")
    def balance(self, account_id: str) -> float:
        cell = self.find(f"{self.TABLE} tr:has(a:text-is('{account_id}')) td").nth(1)
        return to_money(cell.inner_text())

    @allure.step("Mở chi tiết tài khoản {account_id}")
    def open_details(self, account_id: str) -> None:
        self.find(f"{self.LINKS}:text-is('{account_id}')").click()


class AccountDetailsPage(BasePage):
    ID, TYPE, BALANCE, AVAILABLE = "#accountId", "#accountType", "#balance", "#availableBalance"
    TXN_ROWS = "#transactionTable tbody tr"

    @allure.step("Lấy thông tin chi tiết tài khoản")
    def details(self) -> dict:
        self.wait_for_selector(f"{self.ID}:not(:empty)")
        return {
            "id": self.get_text(self.ID),
            "type": self.get_text(self.TYPE),
            "balance": to_money(self.get_text(self.BALANCE)),
            "available": to_money(self.get_text(self.AVAILABLE)),
        }

    def transaction_descriptions(self) -> list[str]:
        self.wait_for_selector(self.TXN_ROWS)
        return self.find(f"{self.TXN_ROWS} td:nth-child(2)").all_inner_texts()
