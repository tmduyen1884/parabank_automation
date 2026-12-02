import allure
import pytest
from playwright.sync_api import Page

from pages.accounts_page import AccountDetailsPage, OpenAccountPage, OverviewPage


@allure.feature("Tài khoản")
class TestAccounts:
    @pytest.mark.critical
    def test_open_savings_account(self, user_page: Page):
        open_page = OpenAccountPage(user_page)
        open_page.open()
        new_id = open_page.open_account(OpenAccountPage.SAVINGS)
        assert "Congratulations, your account is now open." in open_page.get_result()

        overview = OverviewPage(user_page)
        overview.open()
        assert new_id in overview.account_ids()

    @pytest.mark.high
    def test_overview_total_equals_sum_of_accounts(self, user_page: Page):
        overview = OverviewPage(user_page)
        overview.open()
        balances = [overview.balance(acc) for acc in overview.account_ids()]
        total_text = user_page.locator("#accountTable tr:has-text('Total') td").nth(1).inner_text()
        assert float(total_text.replace("$", "").replace(",", "")) == pytest.approx(sum(balances))

    @pytest.mark.high
    def test_account_details_match_overview(self, user_page: Page):
        overview = OverviewPage(user_page)
        overview.open()
        account_id = overview.account_ids()[0]
        expected_balance = overview.balance(account_id)
        overview.open_details(account_id)

        details = AccountDetailsPage(user_page).details()
        assert details["id"] == account_id
        assert details["balance"] == pytest.approx(expected_balance)
        assert details["available"] == pytest.approx(expected_balance)
