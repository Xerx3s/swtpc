import { expect, test } from '@playwright/test';

const API = 'https://api.sustainable-water.de';

test('menu leads to the analysis, which suggests treatment methods', async ({ page }) => {
	await page.goto('/', { waitUntil: 'networkidle' });
	await expect(page.locator('h1')).toHaveText('Welcome');
	await page.getByRole('button', { name: 'Menu' }).click();
	await page.getByRole('menuitem', { name: 'Analysis' }).click();
	await expect(page).toHaveURL('/analysis');

	await page.getByLabel('Cases of Diarrhea or Stomach Pain').check();
	await page.getByRole('button', { name: 'Analyze' }).click();
	await expect(page.getByRole('cell', { name: 'SODIS' })).toBeVisible();
	await expect(page.getByText('Required treatment methods')).toBeVisible();
});

test('shows a prediction', async ({ page }) => {
	await page.route(`${API}/bsf/`, (route) =>
		route.fulfill({
			json: { final_turbidity: 3.2 },
			headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' }
		})
	);
	await page.goto('/methods/bsf/predict', { waitUntil: 'networkidle' });
	await page.getByRole('button', { name: 'Analyze' }).click();
	await expect(page.getByText('a residual turbidity of 3 NTU')).toBeVisible();
});

test('says so when the server cannot be reached instead of showing a value', async ({ page }) => {
	await page.route(`${API}/**`, (route) => route.abort());
	await page.goto('/methods/flocculation/predict', { waitUntil: 'networkidle' });
	await page.getByRole('switch').click();
	await page.getByRole('button', { name: 'Predict' }).click();
	await expect(page.getByText('The server cannot be reached')).toBeVisible();
	await expect(page.getByText('residual turbidity is approximately')).toBeHidden();
});
