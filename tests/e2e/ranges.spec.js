// The page itself, opened in a browser: the calculations have their own checks, but only this notices a page that
// does not start.
import { readFile } from "node:fs/promises";
import { expect, test } from "@playwright/test";

let errors;
test.beforeEach(({ page }) => {
  errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
});
test.afterEach(() => expect(errors).toEqual([]));

test("the sample employer gives ranges and an Excel file", async ({ page }) => {
  await page.goto("./?lang=en");
  await page.locator("#esempio").click();
  await page.locator("#esegui").click();
  await expect(page.locator("#scarica")).toBeVisible();
  const [file] = await Promise.all([page.waitForEvent("download"), page.locator("#scarica").click()]);
  expect(file.suggestedFilename()).toMatch(/\.xlsx$/);
  expect((await readFile(await file.path())).subarray(0, 2).toString()).toBe("PK");
});

test("a payroll with decimal commas gives the same ranges as one with points", async ({ page }) => {
  const sample = await readFile(new URL("../../web/sample_payroll.csv", import.meta.url), "utf8");
  const italian = sample.replace(/,/g, ";").replace(/(\d)\.(\d)/g, "$1,$2");
  const results = [];
  for (const text of [sample, italian]) {
    await page.goto("./?lang=en");
    await page.locator("#file-paghe").setInputFiles({ name: "payroll.csv", mimeType: "text/csv", buffer: Buffer.from(text) });
    await page.locator("#file-griglia").setInputFiles("web/sample_job_evaluation.csv");
    await page.locator("#esegui").click();
    await expect(page.locator("#scarica")).toBeVisible();
    results.push(await page.locator("#risultati").innerText());
  }
  expect(results[1]).toBe(results[0]);
});

test("Italian, on a phone, without sideways scrolling", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("./?lang=it");
  await page.locator("#esempio").click();
  await page.locator("#esegui").click();
  await expect(page.locator("#scarica")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
});
