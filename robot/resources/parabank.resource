*** Settings ***
Library     Browser
Library     RequestsLibrary
Library     String
Library     DateTime
Library     Collections

*** Variables ***
${BASE_URL}     %{PARABANK_URL=https://parabank.parasoft.com/parabank/}
${PASSWORD}     Pass@123

*** Keywords ***
Open ParaBank
    [Documentation]    Mở trình duyệt headless và trang chủ ParaBank.
    New Browser    chromium    headless=True
    New Context    baseURL=${BASE_URL}
    New Page       ${BASE_URL}index.htm

Register New User
    [Documentation]    Đăng ký 1 user mới qua UI, trả về username.
    ${suffix}=    Generate Random String    6    [LOWER]
    ${epoch}=     Get Current Date    result_format=epoch
    ${epoch}=     Convert To Integer    ${epoch}
    ${username}=    Set Variable    rf${epoch}${suffix}
    Go To    ${BASE_URL}register.htm
    Fill Text    id=customer.firstName          Duyen
    Fill Text    id=customer.lastName           Doan
    Fill Text    id=customer.address.street     1 Pho Hue
    Fill Text    id=customer.address.city       Ha Noi
    Fill Text    id=customer.address.state      HN
    Fill Text    id=customer.address.zipCode    100000
    Fill Text    id=customer.phoneNumber        0900000000
    Fill Text    id=customer.ssn                123456
    Fill Text    id=customer.username           ${username}
    Fill Text    id=customer.password           ${PASSWORD}
    Fill Text    id=repeatedPassword            ${PASSWORD}
    Click        css=input[value='Register']
    Get Text     css=#rightPanel h1.title    ==    Welcome ${username}
    RETURN    ${username}

Log In
    [Arguments]    ${username}    ${password}
    Fill Text    css=input[name='username']    ${username}
    Fill Text    css=input[name='password']    ${password}
    Click        css=input[value='Log In']

Create API Session
    Create Session    bank    ${BASE_URL}    headers={"Accept": "application/json"}    verify=${True}

Get Account Balance
    [Arguments]    ${account_id}
    ${response}=    GET On Session    bank    services/bank/accounts/${account_id}
    RETURN    ${response.json()}[balance]
