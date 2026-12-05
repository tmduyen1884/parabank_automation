# parabank_automation

![Playwright Automated Tests CI/CD](https://github.com/tmduyen1884/parabank_automation/actions/workflows/playwright.yml/badge.svg)

Tiếng Việt: [README_vi.md](README_vi.md)

A personal test automation project for the demo banking application [ParaBank](https://parabank.parasoft.com/parabank/index.htm), written with **Playwright** and **Pytest** (Python). It tests banking flows (registration, login, opening an account, fund transfers, bill payments, loan requests) on both the **UI** and the **REST API**, with **UI-to-API data reconciliation**, **risk-based testing**, **CI/CD** on GitHub Actions and Jenkins, and **Allure** reports. The same core scenarios are also written in **Playwright + TypeScript** and **Robot Framework**.

## Please read first

1. **ParaBank is a public demo application** published by Parasoft. This project is not affiliated with Parasoft and does not test any real bank. Results describe the behavior of the demo app only.
2. **The project was built with the help of AI tools** (coding assistants).
3. **Language:** this README is available in English and Vietnamese. Code comments, Allure labels, test case ids in `data/test_data.json` and `docs/risk_matrix.md` are in **Vietnamese**; function names, identifiers and technical terms are in English.
4. **Scale:** 43 Python tests plus 7 TypeScript and 6 Robot Framework tests. It demonstrates a framework design and a CI setup, not a large production suite.
5. **The defect found is a demo-app behavior.** ParaBank accepts a transfer larger than the balance and leaves the balance negative. The test for it is marked `xfail`; it is not a claim about real banking systems.
6. **CI uses a self-hosted ParaBank.** The public ParaBank is behind Cloudflare and rate-limits requests (HTTP 429, Cloudflare error 1015), including requests from CI servers. The pipelines therefore start ParaBank in Docker and point the tests to it with `PARABANK_URL`.

## Highlights

- **Risk-based testing:** every test is tagged `critical` / `high` / `medium` according to the [risk matrix](docs/risk_matrix.md) (impact x likelihood of failure). CI runs `critical` and `high` first to report serious problems early.
- **UI-to-API reconciliation:** balances shown on the UI are compared with data from the REST API; transactions created on the UI are checked again through the API.
- **A business defect found:** ParaBank accepts a transfer larger than the balance (the balance becomes negative). It is tracked with an `xfail` test (marker `known_defect`); details are in the [risk matrix](docs/risk_matrix.md).
- **Page Object Model**, data-driven tests (JSON + `parametrize`), session reuse (storage state), network mocking, device emulation.

## Tech stack

- Python 3.11+, Pytest, Playwright (sync API), `pytest-playwright`
- Playwright Test + TypeScript, Robot Framework + Browser library
- `allure-pytest` (reports)
- Docker (ParaBank in CI), GitHub Actions, Jenkins

Dependencies are pinned in `requirements.txt`.

## Test coverage

**43 Python test cases** (42 pass, 1 xfail for the business defect found). By risk level: 15 `critical`, 23 `high`, 5 `medium`.

| File | Scope |
|---|---|
| `tests/test_register_login.py` | Successful registration; 9 missing-required-field cases, duplicate username, password mismatch; login/logout; 3 invalid-login cases (data-driven); login on an iPhone 14 Pro Max in dark mode |
| `tests/test_accounts.py` | Open a savings account; total balance equals the sum of accounts; account details match the Overview page |
| `tests/test_money_flows.py` | Fund transfer (3 amounts, balances of both accounts checked); transfer above balance (`xfail`); bill payment and required-field checks; loan request (approved / denied); transaction search by amount |
| `tests/test_api.py` | REST API: valid and invalid login, account list, unknown account, transfer, deposit, transaction history, loan request (2 cases) |
| `tests/test_ui_api_consistency.py` | UI balances match the API; a transfer made on the UI shows up correctly in the API |
| `tests/test_resilience.py` | Block image requests, mock the accounts API response and check the UI shows the mocked data, reuse a saved session |

## Project structure

```
.
├── .github/workflows/playwright.yml   # GitHub Actions pipeline
├── Jenkinsfile                        # Jenkins pipeline
├── scripts/wait_for_parabank.py       # Waits until ParaBank (and its sample data) is ready
├── typescript/                        # Playwright + TypeScript tests
├── robot/                             # Robot Framework tests
├── requirements-robot.txt
├── api/parabank_api.py                # REST client (Playwright APIRequestContext), retries on HTTP 429
├── conftest.py                        # Fixtures: test data, registered user, session, API client, mobile
├── data/test_data.json                # Test data (negative cases, amounts, loan cases, payee details)
├── docs/risk_matrix.md                # Risk matrix and defects found
├── pages/                             # Page Objects (BasePage + one per page)
├── tests/
├── pytest.ini                         # base_url and risk markers
└── requirements.txt
```

## Additional suites: TypeScript and Robot Framework

The same business scenarios (login, API, UI-to-API reconciliation) are written again with two other tools to compare approaches:

| Folder | Tool | Tests | Run |
|---|---|---|---|
| `typescript/` | Playwright Test + TypeScript | 7 | `cd typescript && npm ci && npx playwright test` |
| `robot/` | Robot Framework + Browser library (Playwright) + RequestsLibrary | 6 | `pip install -r requirements-robot.txt && rfbrowser init chromium && robot --outputdir robot/results robot/tests` |

## Jenkins

The `Jenkinsfile` (Declarative Pipeline) runs: environment setup, ParaBank in Docker (parameter `USE_DOCKER_PARABANK`, on by default, port 8090 so it does not clash with Jenkins on 8080), Python tests (`critical` + `high`, then `medium`), TypeScript tests and Robot Framework tests; it publishes JUnit reports and archives artifacts (Allure, Robot, Playwright report). It supports Windows and Linux agents.

> It has run successfully (all stages green, all suites passing) on Jenkins 2.580.3 installed on a personal Windows machine, using *Pipeline script from SCM* pointing at the local repository.

## Design decisions

- **One registered user for the whole run.** The `registered_user` fixture (session scope) registers through the UI and saves the storage state; UI tests reuse that session instead of logging in again.
- **Prepare data with the API, verify with the UI.** The shared savings account is created through the API for speed; UI tests assert on the change in balance (delta), not on absolute balances.
- **Stable locators.** Prefer `id`, `name` and role; ids that contain dots (for example `customer.firstName`) use attribute selectors.
- **Handling rate limits.** The public ParaBank is behind Cloudflare and returns HTTP 429 under heavy use. The API client waits and retries; tests share data per session to reduce the number of requests; CI runs ParaBank in Docker.

## Installation

```bash
git clone https://github.com/tmduyen1884/parabank_automation.git
cd parabank_automation

python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

## Running the tests

```bash
# All tests
pytest tests/ -v

# High-risk tests only
pytest tests/ -v -m "critical or high"

# Headed mode (watch the browser)
pytest tests/test_register_login.py --headed

# Same options as CI, with Allure results
pytest tests/ -v --tracing=retain-on-failure --screenshot=only-on-failure --alluredir=allure-results
```

By default the tests call the public ParaBank, so an Internet connection is required. If you hit HTTP 429, wait a few minutes and run again.

For faster runs without rate limits, start ParaBank in Docker and point the tests at it. The `PARABANK_URL` variable is read by the Python, TypeScript and Robot suites:

```bash
docker run -d --name parabank -p 8080:8080 parasoft/parabank
# PowerShell: $env:PARABANK_URL = "http://localhost:8080/parabank/"
export PARABANK_URL=http://localhost:8080/parabank/
python scripts/wait_for_parabank.py
pytest tests/ -v
```

## Allure report

You need the [Allure command-line tool](https://allurereport.org/docs/install/) (it is not in `requirements.txt`).

```bash
pytest tests/ --alluredir=allure-results
allure serve allure-results
```

## CI/CD (GitHub Actions)

Workflow: `.github/workflows/playwright.yml`

- **Trigger:** push and pull request to `main` / `master`, or manual run (`workflow_dispatch`)
- **Runner:** `ubuntu-latest`, Python 3.11, pip cache enabled
- **Test environment:** the job starts ParaBank in Docker (`parasoft/parabank`, port 8080) and sets `PARABANK_URL=http://localhost:8080/parabank/`, so it does not depend on the public ParaBank (which blocks CI server IPs through Cloudflare)
- **Steps:** start ParaBank, install dependencies, install Chromium, run `critical` + `high`, then `medium`, then the TypeScript and Robot Framework suites
- **Artifacts (14 days):** `allure-results` is always uploaded; traces and screenshots are uploaded only when a test fails

The workflow uploads the raw `allure-results` only; it does not build or publish the HTML report.
