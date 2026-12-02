import { test as base, expect, APIRequestContext } from '@playwright/test';

export type TestUser = { username: string; password: string; customerId: number };

type WorkerFixtures = { user: TestUser; accounts: { checking: number; savings: number } };

const PASSWORD = 'Pass@123';
const BASE_URL = (process.env.PARABANK_URL ?? 'https://parabank.parasoft.com/parabank/').replace(/\/+$/, '') + '/';

async function getJson<T>(request: APIRequestContext, url: string): Promise<T> {
  const response = await request.get(url);
  expect(response.status(), `GET ${url}`).toBe(200);
  return (await response.json()) as T;
}

export const test = base.extend<{}, WorkerFixtures>({
  // Đăng ký 1 user qua UI cho cả phiên chạy (ParaBank chỉ cho đăng ký qua giao diện)
  user: [
    async ({ browser }, use) => {
      const username = `ts${Date.now()}${Math.random().toString(36).slice(2, 7)}`;
      const context = await browser.newContext({ baseURL: BASE_URL });
      const page = await context.newPage();
      await page.goto('register.htm');
      const fields: Record<string, string> = {
        'customer.firstName': 'Duyen',
        'customer.lastName': 'Doan',
        'customer.address.street': '1 Pho Hue',
        'customer.address.city': 'Ha Noi',
        'customer.address.state': 'HN',
        'customer.address.zipCode': '100000',
        'customer.phoneNumber': '0900000000',
        'customer.ssn': '123456',
        'customer.username': username,
        'customer.password': PASSWORD,
        repeatedPassword: PASSWORD,
      };
      for (const [id, value] of Object.entries(fields)) {
        await page.locator(`[id='${id}']`).fill(value);
      }
      await page.locator("input[value='Register']").click();
      await expect(page.locator('#rightPanel h1.title')).toHaveText(`Welcome ${username}`);

      const login = await context.request.get(`services/bank/login/${username}/${PASSWORD}`, {
        headers: { Accept: 'application/json' },
      });
      const customer = await login.json();
      await context.close();
      await use({ username, password: PASSWORD, customerId: customer.id });
    },
    { scope: 'worker' },
  ],

  // Mở thêm 1 tài khoản tiết kiệm bằng API để có cặp tài khoản chuyển tiền
  accounts: [
    async ({ playwright, user }, use) => {
      const request = await playwright.request.newContext({
        baseURL: BASE_URL,
        extraHTTPHeaders: { Accept: 'application/json' },
      });
      const list = await getJson<{ id: number; type: string }[]>(request, `services/bank/customers/${user.customerId}/accounts`);
      const checking = list.find((a) => a.type === 'CHECKING')!.id;
      const created = await request.post('services/bank/createAccount', {
        params: { customerId: user.customerId, newAccountType: 1, fromAccountId: checking },
      });
      expect(created.ok()).toBeTruthy();
      const savings = (await created.json()).id as number;
      await request.dispose();
      await use({ checking, savings });
    },
    { scope: 'worker' },
  ],
});

export { expect };
