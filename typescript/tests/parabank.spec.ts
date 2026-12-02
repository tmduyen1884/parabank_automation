import { test, expect } from './fixtures';

const money = (text: string) => parseFloat(text.replace(/[^\d.\-]/g, ''));

test.describe('Đăng nhập', () => {
  test('@critical đăng nhập thành công rồi đăng xuất', async ({ page, user }) => {
    await page.goto('index.htm');
    await page.locator("input[name='username']").fill(user.username);
    await page.locator("input[name='password']").fill(user.password);
    await page.locator("input[value='Log In']").click();
    await expect(page).toHaveURL(/overview\.htm/);
    await expect(page.getByRole('heading', { name: 'Accounts Overview' })).toBeVisible();
    await page.getByRole('link', { name: 'Log Out' }).click();
    await expect(page.locator("input[value='Log In']")).toBeVisible();
  });

  const invalid = [
    { name: 'sai password', username: '{user}', password: 'wrong', error: 'The username and password could not be verified.' },
    { name: 'để trống cả hai', username: '', password: '', error: 'Please enter a username and password.' },
  ];
  for (const c of invalid) {
    test(`@high đăng nhập sai: ${c.name}`, async ({ page, user }) => {
      await page.goto('index.htm');
      await page.locator("input[name='username']").fill(c.username === '{user}' ? user.username : c.username);
      await page.locator("input[name='password']").fill(c.password);
      await page.locator("input[value='Log In']").click();
      await expect(page.locator('#rightPanel .error')).toContainText(c.error);
    });
  }
});

test.describe('REST API', () => {
  test('@high lấy danh sách tài khoản của customer', async ({ request, user }) => {
    const response = await request.get(`services/bank/customers/${user.customerId}/accounts`);
    expect(response.status()).toBe(200);
    const accounts = await response.json();
    expect(accounts.some((a: { type: string }) => a.type === 'CHECKING')).toBeTruthy();
  });

  test('@critical chuyển tiền cập nhật số dư hai tài khoản', async ({ request, accounts }) => {
    const balance = async (id: number) => (await (await request.get(`services/bank/accounts/${id}`)).json()).balance as number;
    const [fromBefore, toBefore] = [await balance(accounts.checking), await balance(accounts.savings)];

    const response = await request.post('services/bank/transfer', {
      params: { fromAccountId: accounts.checking, toAccountId: accounts.savings, amount: 25 },
    });
    expect(response.status()).toBe(200);

    expect(await balance(accounts.checking)).toBeCloseTo(fromBefore - 25, 2);
    expect(await balance(accounts.savings)).toBeCloseTo(toBefore + 25, 2);
  });

  test('@high đăng nhập API sai mật khẩu trả về 400', async ({ request, user }) => {
    const response = await request.get(`services/bank/login/${user.username}/sai_mat_khau`);
    expect(response.status()).toBe(400);
  });
});

test.describe('Đối soát UI - API', () => {
  test('@critical chuyển tiền trên UI khớp số dư từ API', async ({ page, request, user, accounts }) => {
    await page.goto('index.htm');
    await page.locator("input[name='username']").fill(user.username);
    await page.locator("input[name='password']").fill(user.password);
    await page.locator("input[value='Log In']").click();

    const apiBefore = (await (await request.get(`services/bank/accounts/${accounts.savings}`)).json()).balance as number;

    await page.goto('transfer.htm');
    await page.locator('#amount').fill('30');
    await page.locator('#fromAccountId').selectOption(String(accounts.checking));
    await page.locator('#toAccountId').selectOption(String(accounts.savings));
    await page.locator("input[value='Transfer']").click();
    await expect(page.locator('#showResult')).toContainText('Transfer Complete!');

    await page.goto('overview.htm');
    const uiBalance = money(
      await page.locator(`#accountTable tr:has(a:text-is('${accounts.savings}')) td`).nth(1).innerText(),
    );
    expect(uiBalance).toBeCloseTo(apiBefore + 30, 2);
  });
});
