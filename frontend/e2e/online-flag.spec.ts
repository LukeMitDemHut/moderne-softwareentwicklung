import { expect, test } from '@playwright/test'

test('the page reports connectivity from the backend container', async ({ page }) => {
  await page.goto('/')

  await expect(page.locator('[data-online="true"]')).toHaveCount(1)
})
