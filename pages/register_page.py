import allure
from pages.base_page import BasePage


def _id(field: str) -> str:
    # id của field chứa dấu chấm (customer.firstName) nên phải dùng attribute selector
    return f"[id='{field}']"


class RegisterPage(BasePage):
    SUBMIT = "input[value='Register']"
    FIELDS = {
        "customer.firstName": "first_name",
        "customer.lastName": "last_name",
        "customer.address.street": "street",
        "customer.address.city": "city",
        "customer.address.state": "state",
        "customer.address.zipCode": "zip_code",
        "customer.phoneNumber": "phone",
        "customer.ssn": "ssn",
    }
    HEADING = "#rightPanel h1.title"

    @allure.step("Mở trang đăng ký")
    def open(self) -> None:
        self.navigate("register.htm")

    @allure.step("Điền form đăng ký cho user '{username}'")
    def fill_form(self, customer: dict, username: str, password: str,
                  confirm: str | None = None, skip: str | None = None) -> None:
        """Điền form; truyền skip=<id field> để bỏ trống đúng field đó (negative test)."""
        for field, key in self.FIELDS.items():
            if field != skip:
                self.fill(_id(field), customer[key])
        if skip != "customer.username":
            self.fill(_id("customer.username"), username)
        if skip != "customer.password":
            self.fill(_id("customer.password"), password)
        self.fill(_id("repeatedPassword"), password if confirm is None else confirm)

    @allure.step("Bấm Register")
    def submit(self) -> None:
        self.click(self.SUBMIT)

    @allure.step("Đăng ký tài khoản '{username}'")
    def register(self, customer: dict, username: str, password: str) -> None:
        self.open()
        self.fill_form(customer, username, password)
        self.submit()

    def field_error(self, field: str) -> str:
        """Lấy thông báo lỗi của một field (id dạng '<field>.errors')."""
        selector = _id(f"{field}.errors")
        self.wait_for_selector(selector)
        return self.get_text(selector)

    @allure.step("Lấy tiêu đề trang sau khi đăng ký")
    def get_heading(self) -> str:
        return self.get_text(self.HEADING)
