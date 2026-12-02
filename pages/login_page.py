import allure
from pages.base_page import BasePage


class LoginPage(BasePage):
    """Khung đăng nhập nằm ở cột trái của trang chủ ParaBank."""

    USERNAME = "input[name='username']"
    PASSWORD = "input[name='password']"
    LOGIN_BTN = "input[value='Log In']"
    ERROR = "#rightPanel .error"
    LOGOUT = "a:has-text('Log Out')"

    @allure.step("Mở trang chủ ParaBank")
    def open(self) -> None:
        self.navigate("index.htm")

    @allure.step("Đăng nhập với user '{username}'")
    def login(self, username: str, password: str) -> None:
        self.fill(self.USERNAME, username)
        self.fill(self.PASSWORD, password)
        self.click(self.LOGIN_BTN)

    @allure.step("Đăng xuất")
    def logout(self) -> None:
        self.click(self.LOGOUT)

    @allure.step("Lấy thông báo lỗi đăng nhập")
    def get_error(self) -> str:
        self.wait_for_selector(self.ERROR)
        return self.get_text(self.ERROR)
