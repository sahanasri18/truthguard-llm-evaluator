import { chromium } from "playwright";
import { mkdir } from "node:fs/promises";

const waitForService = async (url, attempts = 60) => {
  for (let i = 0; i < attempts; i += 1) {
    try {
      const response = await fetch(url);
      if (response.ok) return;
    } catch {}
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  throw new Error(`Service did not become ready: ${url}`);
};

await waitForService("http://localhost:8000/health");
await waitForService("http://localhost:5173");

const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1050 }, deviceScaleFactor: 1 });
  await page.goto("http://localhost:5173", { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await mkdir("screenshots", { recursive: true });
  await page.screenshot({ path: "screenshots/home.png", fullPage: true });

  await page.locator("textarea").nth(0).fill(
    "The service is available today. The service costs $100 per month. Saturn has a large ring system."
  );
  await page.locator("textarea").nth(1).fill(
    "The service is available today. The service costs $10 per month. The capital of France is Paris."
  );
  await page.getByRole("button", { name: /Check claims/i }).click();
  await page.locator(".report").waitFor({ state: "visible", timeout: 15000 });
  await page.screenshot({ path: "screenshots/verification-report.png", fullPage: true });
} finally {
  await browser.close();
}
