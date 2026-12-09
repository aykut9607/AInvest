import { expect, test } from "@playwright/test";
import { signInToDashboard } from "./helpers.ts";

// Needs the running stack (Identity, Finance Profile, Financial IQ, Notification Service :8083, AI/RAG, Edge Gateway,
// `npm run dev`) and the demo accounts from `python infra/seed/seed_demo_users.py`. Run: npm run e2e.
// The payment items below add up to demo.medium's seeded totals (expenses 30.000, installment 8.000), so the score
// does not change; the spending added here is deleted again at the end.

const DEMO_EMAIL = "demo.medium@ainvest.local";

const nav = (page: import("@playwright/test").Page) => page.getByRole("navigation", { name: "Ana menü", exact: true });

test("demo.medium: monthly payments and salary day are saved, an extra spending raises warnings, Bildirimler shows them", async ({ page }) => {
  // the Coach step may wait up to a minute for the local model
  test.setTimeout(180_000);
  await signInToDashboard(page, DEMO_EMAIL);

  await test.step("profile: each payment in its own field, totals derived from them", async () => {
    await nav(page).getByRole("link", { name: "Profil", exact: true }).click();
    await expect(page).toHaveURL(/\/profil$/);

    await page.getByLabel("Maaş günü").selectOption("1");
    await page.getByLabel("Kira tutarı").fill("15000");
    await page.getByLabel("Kira ödeme günü").selectOption("1");
    await page.getByLabel("Fatura tutarı").fill("3000");
    await page.getByLabel("Fatura açıklaması").fill("Elektrik ve doğalgaz");
    await page.getByLabel("Fatura ödeme günü").selectOption("20");
    await page.getByLabel("Diğer tutarı").fill("12000");
    await page.getByLabel("Kredi tutarı").fill("8000");
    await page.getByLabel("Kredi ödeme günü").selectOption("15");

    // the expense and installment fields now follow the items
    await expect(page.getByLabel("Aylık gider")).toBeDisabled();
    await expect(page.getByLabel("Aylık gider")).toHaveValue("30.000");
    await expect(page.getByLabel("Aylık taksit")).toHaveValue("8.000");
    await expect(page.getByTestId("payment-totals")).toContainText("38.000");

    await page.getByRole("button", { name: "Kaydet ve hesapla" }).click();
    await expect(page).toHaveURL(/\/panel$/);
  });

  await test.step("profile: the saved items come back after a reload", async () => {
    await nav(page).getByRole("link", { name: "Profil", exact: true }).click();
    await page.reload();
    await expect(page.getByLabel("Kira tutarı")).toHaveValue("15.000");
    await expect(page.getByLabel("Kredi ödeme günü")).toHaveValue("15");
    await expect(page.getByLabel("Fatura açıklaması")).toHaveValue("Elektrik ve doğalgaz");
    await expect(page.getByLabel("Maaş günü")).toHaveValue("1");
  });

  await test.step("profile: 'Ekstra harcama yaptın mı?' checks right away and shows the new warnings", async () => {
    const card = page.getByRole("region", { name: "Ekstra harcama yaptın mı?" });
    await card.getByLabel("Harcama tutarı").fill("45000");
    await card.getByRole("button", { name: "Harcamayı ekle ve kontrol et" }).click();
    const alerts = card.getByTestId("spending-alerts");
    await expect(alerts).toBeVisible();
    await expect(alerts.getByText("Büyük bir harcama yaptın").first()).toBeVisible();
    await expect(nav(page).getByTestId("nav-unread")).toBeVisible();
  });

  await test.step("Bildirimler: forecast numbers, current warnings, inbox, this month's spending", async () => {
    await nav(page).getByRole("link", { name: /^Bildirimler/ }).click();
    await expect(page).toHaveURL(/\/bildirimler$/);
    await expect(page.getByTestId("notification-summary")).toContainText("45.000");
    await expect(page.getByTestId("current-alerts")).toBeVisible();
    await expect(page.getByTestId("inbox")).toContainText("okunmamış");
    await expect(page.getByTestId("spending-table")).toContainText("45.000");

    // the Coach retells the current warnings on request (a template answer, Ollama off, is an answer too)
    const coach = page.getByTestId("alerts-coach");
    await coach.getByRole("button", { name: "Koç bu uyarıları açıklasın" }).click();
    await expect(coach.getByTestId("ai-answer")).toBeVisible({ timeout: 90_000 });
    await expect(coach.locator(".ai-answer-text p").first()).not.toBeEmpty();

    await page.getByRole("button", { name: "Hepsini okundu say" }).click();
    await expect(page.getByTestId("inbox")).toContainText("Hepsi okundu.");
    await expect(nav(page).getByTestId("nav-unread")).toHaveCount(0);

    // leave the demo account as it was
    await page.getByRole("button", { name: /45\.000.*harcamayı sil/ }).click();
    await expect(page.getByText("Bu ay harcama girmedin.")).toBeVisible();
  });
});
