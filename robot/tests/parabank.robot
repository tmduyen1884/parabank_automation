*** Settings ***
Documentation     Kiểm thử ParaBank bằng Robot Framework + Browser library (Playwright): UI, API và đối soát.
Resource          ../resources/parabank.resource
Suite Setup       Prepare Suite
Suite Teardown    Close Browser    ALL
Test Setup        Start Clean Session
Test Teardown     Close Context
Force Tags        parabank

*** Variables ***
${USERNAME}     ${EMPTY}
${CHECKING}     ${EMPTY}
${SAVINGS}      ${EMPTY}
${CUSTOMER_ID}  ${EMPTY}

*** Test Cases ***
Login Success Then Logout
    [Tags]    critical
    Go To    ${BASE_URL}index.htm
    Log In    ${USERNAME}    ${PASSWORD}
    Get Url    matches    .*/overview\\.htm
    Get Text    css=#rightPanel h1.title >> nth=0    ==    Accounts Overview
    Click    text=Log Out
    Wait For Elements State    css=input[value='Log In']    visible

Login With Wrong Password Shows Error
    [Tags]    high
    Go To    ${BASE_URL}index.htm
    Log In    ${USERNAME}    sai_mat_khau
    Get Text    css=#rightPanel .error    contains    The username and password could not be verified.

Login With Empty Credentials Shows Error
    [Tags]    high
    Go To    ${BASE_URL}index.htm
    Log In    ${EMPTY}    ${EMPTY}
    Get Text    css=#rightPanel .error    contains    Please enter a username and password.

API Login Returns Customer
    [Tags]    high
    ${response}=    GET On Session    bank    services/bank/login/${USERNAME}/${PASSWORD}
    Should Be Equal As Integers    ${response.status_code}    200
    Should Be Equal As Integers    ${response.json()}[id]    ${CUSTOMER_ID}

API Transfer Updates Both Balances
    [Tags]    critical
    ${from_before}=    Get Account Balance    ${CHECKING}
    ${to_before}=      Get Account Balance    ${SAVINGS}
    ${response}=    POST On Session    bank    services/bank/transfer
    ...    params=fromAccountId=${CHECKING}&toAccountId=${SAVINGS}&amount=25
    Should Be Equal As Integers    ${response.status_code}    200
    ${from_after}=    Get Account Balance    ${CHECKING}
    ${to_after}=      Get Account Balance    ${SAVINGS}
    Should Be Equal As Numbers    ${from_after}    ${{ ${from_before} - 25 }}
    Should Be Equal As Numbers    ${to_after}      ${{ ${to_before} + 25 }}

UI Transfer Matches API Balance
    [Tags]    critical
    Go To    ${BASE_URL}index.htm
    Log In    ${USERNAME}    ${PASSWORD}
    ${api_before}=    Get Account Balance    ${SAVINGS}
    Go To    ${BASE_URL}transfer.htm
    Wait For Elements State    css=#toAccountId option >> nth=1    attached
    Fill Text         css=#amount    30
    Select Options By    css=#fromAccountId    value    ${{ str($CHECKING) }}
    Select Options By    css=#toAccountId      value    ${{ str($SAVINGS) }}
    Click    css=input[value='Transfer']
    Get Text    css=#showResult    contains    Transfer Complete!
    ${api_after}=    Get Account Balance    ${SAVINGS}
    Should Be Equal As Numbers    ${api_after}    ${{ ${api_before} + 30 }}

*** Keywords ***
Start Clean Session
    [Documentation]    Mỗi test dùng context riêng, chưa đăng nhập.
    New Context    baseURL=${BASE_URL}
    New Page       ${BASE_URL}index.htm

Prepare Suite
    Open ParaBank
    ${username}=    Register New User
    Set Suite Variable    ${USERNAME}    ${username}
    Create API Session
    ${login}=    GET On Session    bank    services/bank/login/${username}/${PASSWORD}
    Set Suite Variable    ${CUSTOMER_ID}    ${login.json()}[id]
    ${accounts}=    GET On Session    bank    services/bank/customers/${CUSTOMER_ID}/accounts
    Set Suite Variable    ${CHECKING}    ${accounts.json()}[0][id]
    ${created}=    POST On Session    bank    services/bank/createAccount
    ...    params=customerId=${CUSTOMER_ID}&newAccountType=1&fromAccountId=${CHECKING}
    Set Suite Variable    ${SAVINGS}    ${created.json()}[id]
