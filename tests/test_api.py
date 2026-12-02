import allure
import pytest

LOAN_CASES = [(1000, 200, True), (9000000, 1, False)]


@allure.feature("REST API")
class TestParaBankApi:
    @pytest.mark.high
    def test_login_returns_customer(self, api, registered_user):
        response = api.login(registered_user["username"], registered_user["password"])
        assert response.status == 200
        body = response.json()
        assert body["id"] == registered_user["customer_id"]
        assert body["firstName"] == "Duyen"

    @pytest.mark.high
    def test_login_invalid_returns_400(self, api, registered_user):
        response = api.login(registered_user["username"], "sai_mat_khau")
        assert response.status == 400
        assert "Invalid username and/or password" in response.text()

    @pytest.mark.high
    def test_get_accounts_contains_checking(self, api, registered_user):
        response = api.get_accounts(registered_user["customer_id"])
        assert response.status == 200
        accounts = response.json()
        assert any(a["type"] == "CHECKING" for a in accounts)
        assert all(a["customerId"] == registered_user["customer_id"] for a in accounts)

    @pytest.mark.medium
    def test_get_unknown_account_is_rejected(self, api):
        response = api.get_account(999999999)
        assert response.status == 400
        assert "Could not find account #999999999" in response.text()

    @pytest.mark.critical
    def test_transfer_moves_money_between_accounts(self, api, accounts):
        checking, savings = int(accounts[0]), int(accounts[1])
        before_from = api.get_account(checking).json()["balance"]
        before_to = api.get_account(savings).json()["balance"]

        response = api.transfer(checking, savings, 25)
        assert response.status == 200
        assert f"Successfully transferred $25 from account #{checking} to account #{savings}" in response.text()

        assert api.get_account(checking).json()["balance"] == pytest.approx(before_from - 25)
        assert api.get_account(savings).json()["balance"] == pytest.approx(before_to + 25)

    @pytest.mark.critical
    def test_deposit_increases_balance(self, api, accounts):
        savings = int(accounts[1])
        before = api.get_account(savings).json()["balance"]
        response = api.deposit(savings, 40)
        assert response.status == 200
        assert api.get_account(savings).json()["balance"] == pytest.approx(before + 40)

    @pytest.mark.high
    def test_transactions_record_transfer(self, api, accounts):
        checking, savings = int(accounts[0]), int(accounts[1])
        api.transfer(checking, savings, 7.77)
        transactions = api.get_transactions(checking).json()
        assert any(t["amount"] == 7.77 and t["type"] == "Debit" for t in transactions)

    @pytest.mark.critical
    @pytest.mark.parametrize("amount,down_payment,approved", LOAN_CASES, ids=["duoc_duyet", "bi_tu_choi"])
    def test_loan_request(self, api, registered_user, accounts, amount, down_payment, approved):
        response = api.request_loan(registered_user["customer_id"], amount, down_payment, int(accounts[0]))
        assert response.status == 200
        assert response.json()["approved"] is approved
