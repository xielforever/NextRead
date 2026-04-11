const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  
  page.on('console', msg => console.log('PAGE LOG:', msg.text()));
  page.on('pageerror', err => console.log('PAGE ERROR:', err));

  await page.goto('http://localhost:5173');
  await page.waitForTimeout(1000);
  console.log("Clicking Login button");
  await page.click('button.primary-btn');
  await page.waitForTimeout(2000);
  const html = await page.content();
  console.log("Includes books:", html.includes("books"));
  console.log("Includes 为你推荐:", html.includes("为你推荐"));
  console.log("Includes 演示按钮:", html.includes("演示：为什么推荐这些书？"));
  console.log("Number of books rendered:", await page.evaluate(() => document.querySelectorAll('.book-item').length));
  await browser.close();
})();
