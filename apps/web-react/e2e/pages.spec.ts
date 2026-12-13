import { expect, test } from "@playwright/test";
import { openFromMenu, signInToDashboard } from "./helpers.ts";

// The pages the other specs do not reach: the Turkey asset returns card on /portfoy, every tab of /piyasa (4.4),
// /yonetim for a user who is not an admin, and the public pages (forgot password, unknown address).
// Needs the running stack (Identity, Finance Profile, Financial IQ, Portfolio Service, Edge Gateway, `npm run dev`)
// and the demo accounts from `python infra/seed/seed_demo_users.py`. Run: npm run e2e. One sign-in for the file.

const DEMO_EMAIL = "demo.low@ainvest.local";

test("public pages: forgot password asks for an e-mail, an unknown address shows the not-found page", async ({ page }) => {
  await page.goto("/sifremi-unuttum");
  await expect(page.getByRole("heading", { name: "Şifremi unuttum" })).toBeVisible();
  await expect(page.getByLabel("E-posta")).toBeVisible();

  await page.goto("/boyle-bir-sayfa-yok");
  await expect(page.getByText("Sayfa bulunamadı").first()).toBeVisible();
});

test("demo.low: Turkey asset returns, every 4.4 tab and the admin page", async ({ page }) => {
  test.setTimeout(120_000);
  await signInToDashboard(page, DEMO_EMAIL);

  await test.step("unverified e-mail: the sign-in is not stopped, a reminder can be put off for the session", async () => {
    // the demo accounts never entered a code; "Doğrula" would mail one, so only "Sonra" is pressed here
    const reminder = page.getByTestId("verify-reminder");
    await expect(reminder).toContainText("E-posta adresin doğrulanmadı");
    await expect(reminder.getByRole("button", { name: "Doğrula" })).toBeVisible();
    await reminder.getByRole("button", { name: "Sonra" }).click();
    await expect(reminder).toHaveCount(0);
    await page.reload();
    await expect(page.getByTestId("verify-reminder")).toHaveCount(0);
  });

  await test.step("portfolio: asset returns by period, the chosen basket, assets without data", async () => {
    await openFromMenu(page, "Portföy", /\/portfoy$/);
    const card = page.getByRole("region", { name: "Türkiye'de hangi varlık ne kazandırdı?" });
    const lump = card.locator("table").first();

    // the default period is 5 years; all six assets have data for it
    await expect(card.getByRole("radio", { name: "Son 5 yıl" })).toBeChecked();
    await expect(lump.locator("tbody tr")).toHaveCount(6);
    await expect(card.locator("table").nth(1).locator("tbody tr")).toHaveCount(6);
    await expect(card.getByText("Sepetini görmek için ilk tablodan varlık seç.")).toBeVisible();

    await card.getByRole("radio", { name: "Son 10 yıl" }).check();
    await expect(card.getByText(/Dönem: son 10 yıl/)).toBeVisible();

    await lump.getByLabel("Gram altın").check();
    await lump.getByLabel("Dolar").check();
    await expect(card.getByRole("heading", { name: "Seçtiğin sepet (eşit ağırlık)" })).toBeVisible();
    await expect(card.getByText(/Gram altın, Dolar: bir kerede yatırılan 1 TL/)).toBeVisible();

    // Bitcoin's prices start in 2014, so it drops out of the 20-year view and is listed as missing
    await card.getByRole("radio", { name: "Son 20 yıl" }).check();
    await expect(card.getByText(/Bu dönemde verisi olmayan: .*Bitcoin \(TL\)/)).toBeVisible();
    await expect(lump.locator("tbody tr")).toHaveCount(5);
  });

  await test.step("4.4: every tab opens; both rehearsals show the balance by IQ", async () => {
    await openFromMenu(page, "Piyasa (4.4)", /\/piyasa$/);
    await expect(page.getByRole("heading", { level: 1, name: "Piyasa (4.4)" })).toBeVisible();

    for (const name of [/^İşlemler/, /^İstatistik/, /^Genel bakış/]) {
      const tab = page.getByRole("tab", { name });
      await tab.click();
      await expect(tab).toHaveAttribute("aria-selected", "true");
    }

    for (const name of ["Geçen yılın testi", "Son 3 yılın testi"]) {
      await page.getByRole("tab", { name }).click();
      const byIq = page.getByRole("region", { name: "IQ'ya göre kasa" });
      await expect(byIq).toBeVisible();
      for (const iq of ["IQ 50", "IQ 60", "IQ 100"]) {
        await expect(byIq.getByRole("cell", { name: iq, exact: true })).toBeVisible();
      }
    }
  });

  await test.step("admin: a user who is not an admin does not get the user list", async () => {
    await page.goto("/yonetim");
    await expect(page.getByRole("alert").filter({ hasText: "Veriler yüklenemedi" })).toBeVisible();
    await expect(page.getByTestId("admin-table")).toHaveCount(0);
    await expect(page.getByTestId("admin-stats")).toHaveCount(0);
  });
});
