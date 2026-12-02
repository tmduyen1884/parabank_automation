"""Các trang thao tác tiền: chuyển tiền, thanh toán hóa đơn, vay, tra cứu giao dịch."""
import allure
from pages.base_page import BasePage


class TransferPage(BasePage):
    AMOUNT = "#amount"
    FROM = "#fromAccountId"
    TO = "#toAccountId"
    SUBMIT = "input[value='Transfer']"
    RESULT = "#showResult"

    @allure.step("Mở trang Transfer Funds")
    def open(self) -> None:
        self.navigate("transfer.htm")
        self.wait_for_selector(f"{self.TO} option", state="attached")

    @allure.step("Chuyển {amount} từ {from_id} sang {to_id}")
    def transfer(self, from_id: str, to_id: str, amount) -> None:
        self.fill(self.AMOUNT, str(amount))
        self.page.select_option(self.FROM, from_id)
        self.page.select_option(self.TO, to_id)
        self.click(self.SUBMIT)

    @allure.step("Lấy kết quả chuyển tiền")
    def get_result(self) -> str:
        self.wait_for_selector(self.RESULT)
        return self.get_text(self.RESULT)


class BillPayPage(BasePage):
    SUBMIT = "input[value='Send Payment']"
    RESULT = "#billpayResult"
    FROM = "select[name='fromAccountId']"
    ERRORS = "#rightPanel span.error:visible"

    @allure.step("Mở trang Bill Pay")
    def open(self) -> None:
        self.navigate("billpay.htm")
        self.wait_for_selector(f"{self.FROM} option", state="attached")

    @allure.step("Thanh toán hóa đơn từ tài khoản {from_id}")
    def pay(self, payee: dict, from_id: str) -> None:
        values = {
            "payee.name": payee["name"],
            "payee.address.street": payee["street"],
            "payee.address.city": payee["city"],
            "payee.address.state": payee["state"],
            "payee.address.zipCode": payee["zip_code"],
            "payee.phoneNumber": payee["phone"],
            "payee.accountNumber": payee["account"],
            "verifyAccount": payee["account"],
            "amount": str(payee["amount"]),
        }
        for name, value in values.items():
            self.fill(f"input[name='{name}']", value)
        self.page.select_option(self.FROM, from_id)
        self.click(self.SUBMIT)

    @allure.step("Bấm Send Payment khi form trống")
    def submit_empty(self) -> list[str]:
        self.click(self.SUBMIT)
        self.wait_for_selector(self.ERRORS)
        return self.find(self.ERRORS).all_inner_texts()

    def get_result(self) -> str:
        self.wait_for_selector(self.RESULT)
        return self.get_text(self.RESULT)


class LoanPage(BasePage):
    AMOUNT = "#amount"
    DOWN = "#downPayment"
    FROM = "#fromAccountId"
    SUBMIT = "input[value='Apply Now']"
    STATUS = "#loanStatus"

    @allure.step("Mở trang Request Loan")
    def open(self) -> None:
        self.navigate("requestloan.htm")
        self.wait_for_selector(f"{self.FROM} option", state="attached")

    @allure.step("Xin vay {amount}, trả trước {down_payment}")
    def apply(self, amount, down_payment, from_id: str) -> str:
        self.fill(self.AMOUNT, str(amount))
        self.fill(self.DOWN, str(down_payment))
        self.page.select_option(self.FROM, from_id)
        self.click(self.SUBMIT)
        self.wait_for_selector(self.STATUS)
        return self.get_text(self.STATUS).strip()


class FindTransactionsPage(BasePage):
    ACCOUNT = "#accountId"
    AMOUNT = "#amount"
    BY_AMOUNT = "#findByAmount"
    ROWS = "#transactionTable tbody tr"

    @allure.step("Mở trang Find Transactions")
    def open(self) -> None:
        self.navigate("findtrans.htm")
        self.wait_for_selector(f"{self.ACCOUNT} option", state="attached")

    @allure.step("Tìm giao dịch theo số tiền {amount} của tài khoản {account_id}")
    def by_amount(self, account_id: str, amount) -> list[str]:
        self.page.select_option(self.ACCOUNT, account_id)
        self.fill(self.AMOUNT, str(amount))
        self.click(self.BY_AMOUNT)
        self.wait_for_selector(self.ROWS)
        return self.find(f"{self.ROWS} td:nth-child(2)").all_inner_texts()
