import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  // ParaBank công khai nằm sau Cloudflare và giới hạn số request, nên chạy tuần tự
  workers: 1,
  retries: 1,
  timeout: 60_000,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: (process.env.PARABANK_URL ?? 'https://parabank.parasoft.com/parabank/').replace(/\/+$/, '') + '/',
    extraHTTPHeaders: { Accept: 'application/json' },
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [{ name: 'chromium', use: { browserName: 'chromium' } }],
});
