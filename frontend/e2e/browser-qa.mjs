import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const CHROME_CANDIDATES = [
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
];

const executablePath = CHROME_CANDIDATES.find((p) => fs.existsSync(p));
if (!executablePath) {
  console.error("NO_LOCAL_BROWSER_BINARY_FOUND");
  process.exit(2);
}

const BASE_URL = process.env.FRONTEND_URL || "http://localhost:3000";
const SAVE_SHOTS = process.env.SAVE_QA_SCREENSHOTS === "1";
const SHOTS_DIR = "e2e/.qa-shots";
if (SAVE_SHOTS) {
  fs.mkdirSync(SHOTS_DIR, { recursive: true });
}
const ROUTES = ["/", "/upload", "/eda", "/prediction", "/graph", "/explainability"];
const VIEWPORTS = [
  { name: "mobile", width: 375, height: 812 },
  { name: "tablet", width: 768, height: 1024 },
  { name: "desktop", width: 1280, height: 800 },
];

const consoleErrors = [];
const pageErrors = [];

async function readDownloadText(download) {
  const filePath = await download.path();
  assert.ok(filePath, `Expected downloaded file path for ${download.suggestedFilename()}`);
  return fs.readFileSync(filePath, "utf8");
}

const browser = await chromium.launch({
  executablePath,
  headless: true,
});

try {
  // 1. Responsive & zero-overflow check across all 6 routes and 3 viewports
  for (const vp of VIEWPORTS) {
    const context = await browser.newContext({
      viewport: { width: vp.width, height: vp.height },
    });
    const page = await context.newPage();
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(`[${vp.name}] ${msg.text()}`);
    });
    page.on("pageerror", (err) => {
      pageErrors.push(`[${vp.name}] ${err.message}`);
    });

    for (const route of ROUTES) {
      await page.goto(`${BASE_URL}${route}`, { waitUntil: "networkidle" });
      await page.waitForTimeout(300);
      const overflow = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
      }));
      assert.ok(
        overflow.scrollWidth <= overflow.innerWidth + 1,
        `Horizontal overflow on ${route} (${vp.name}): scrollWidth=${overflow.scrollWidth} > innerWidth=${overflow.innerWidth}`
      );
    }

    if (vp.name === "mobile") {
      await page.goto(`${BASE_URL}/prediction`, { waitUntil: "networkidle" });
      await page.getByRole("button", { name: "Open navigation menu" }).click();
      await page.waitForTimeout(250);
      const navLink = page.getByRole("link", { name: "Insights" }).first();
      await navLink.waitFor({ state: "visible", timeout: 5000 });
      await navLink.click();
      await page.waitForURL("**/eda", { timeout: 10000 });
    }

    await context.close();
  }
  console.log("RESPONSIVE_LAYOUT_ALL_ROUTES_OK: 3 viewports x 6 routes, zero overflow");

  // 2. Interactive end-to-end workflows on desktop viewport
  const desktopCtx = await browser.newContext({
    viewport: { width: 1280, height: 900 },
    acceptDownloads: true,
  });
  const page = await desktopCtx.newPage();
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(`[workflow] ${msg.text()}`);
  });
  page.on("pageerror", (err) => {
    pageErrors.push(`[workflow] ${err.message}`);
  });

  // Workflow 1: Dashboard live backend telemetry + Check Fraud modal
  await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle" });
  await page
    .getByRole("heading", { name: /Know the Risk/i })
    .waitFor({ timeout: 10000 });
  await page.getByText("Live Workspace Overview").waitFor({ timeout: 10000 });
  await page.getByText("Backend Connected").waitFor({ timeout: 15000 });
  await page.getByText("Sampled Transactions").waitFor({ timeout: 15000 });
  await page.getByRole("button", { name: "Check a Payment" }).first().click();
  await page.getByText("How would you like to check for fraud?").waitFor({ timeout: 5000 });
  await page.getByRole("heading", { name: "Enter Details Manually" }).waitFor({ timeout: 5000 });
  await page.getByRole("heading", { name: "Upload a CSV File" }).waitFor({ timeout: 5000 });
  await page.getByRole("button", { name: "Close" }).click();
  await page.waitForTimeout(200);
  if (SAVE_SHOTS) await page.screenshot({ path: path.join(SHOTS_DIR, "01_overview.png") });
  console.log("WORKFLOW_1_DASHBOARD_OK");

  // Workflow 2: Upload CSV (non-destructive preview + validation)
  await page.goto(`${BASE_URL}/upload`, { waitUntil: "networkidle" });
  const fileInput = page.locator('input[type="file"]');
  await fileInput.setInputFiles({
    name: "qa_sample.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("TransactionID,isFraud,TransactionAmt,card1\n1001,0,50.5,1111\n1002,1,120.0,1111\n"),
  });
  await page.getByRole("button", { name: "Preview File" }).click();
  await page.getByText("Preview Only", { exact: true }).waitFor({ timeout: 15000 });
  await page.getByText("Basic Columns Check").waitFor({ timeout: 5000 });
  if (SAVE_SHOTS) await page.screenshot({ path: path.join(SHOTS_DIR, "02_upload.png") });
  console.log("WORKFLOW_2_UPLOAD_OK");

  // Workflow 3: Data Insights (EDA) + header navigation & back/forward
  await page.getByRole("link", { name: "Insights" }).first().click();
  await page.waitForURL("**/eda", { timeout: 10000 });
  await page.getByText("Transactions Analyzed").waitFor({ timeout: 25000 });
  await page.getByRole("tab", { name: "Fraud & Amounts" }).click();
  await page.getByText("Fraud vs. Safe Transactions").waitFor({ timeout: 10000 });
  await page.getByRole("tab", { name: "Data Quality" }).click();
  await page.getByText("Column Formats").waitFor({ timeout: 10000 });
  await page.getByRole("tab", { name: "Field Explorer" }).click();
  await page.getByText("How Columns Relate to Each Other").waitFor({ timeout: 15000 });
  await page.goBack({ waitUntil: "networkidle" });
  await page.waitForURL("**/upload", { timeout: 10000 });
  await page.goForward({ waitUntil: "networkidle" });
  await page.waitForURL("**/eda", { timeout: 10000 });
  console.log("WORKFLOW_3_EDA_AND_NAV_OK");

  // Workflow 4: Fraud Check (single + manual 14-feature custom + JSON download + batch + CSV download)
  await page.goto(`${BASE_URL}/prediction`, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: "Check Fraud Risk" }).click();
  await page.getByText("Result:").waitFor({ timeout: 25000 });
  const [singleJsonDownload] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Download JSON" }).click(),
  ]);
  const singleJsonText = await readDownloadText(singleJsonDownload);
  const parsedSingle = JSON.parse(singleJsonText);
  assert.ok(typeof parsedSingle.fraud_probability === "number", "Expected fraud_probability in JSON download");

  await page.getByRole("button", { name: "Enter Custom Values" }).click();
  await page.getByRole("button", { name: "Fill Example Values" }).click();
  await page.getByRole("button", { name: "Check Custom Payment" }).click();
  await page.getByText("Custom Input").waitFor({ timeout: 25000 });

  await page.getByRole("tab", { name: "Check Many (CSV)" }).click();
  await page.getByRole("button", { name: "Check Batch Risk" }).click();
  await page.getByText("Batch Check Summary").waitFor({ timeout: 30000 });
  const [batchCsvDownload] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Download Results CSV" }).click(),
  ]);
  const batchCsvText = await readDownloadText(batchCsvDownload);
  assert.ok(batchCsvText.includes("prediction_label"), "Batch CSV must include prediction_label");
  console.log("WORKFLOW_4_PREDICTION_AND_DOWNLOADS_OK");

  // Workflow 5: Payment Connections / Graph (card1+addr1 + node select + tx details + group click + CSV download)
  await page.goto(`${BASE_URL}/graph`, { waitUntil: "networkidle" });
  const graphCanvas = page.locator("canvas").first();
  await graphCanvas.waitFor({ state: "visible", timeout: 25000 });
  const canvasBox = await graphCanvas.boundingBox();
  assert.ok(canvasBox && canvasBox.width > 200 && canvasBox.height > 200, "Graph canvas box too small");
  await page.selectOption("#graph-entity-col", "card1+addr1");
  await page.waitForTimeout(800);
  await page.getByText("Most Connected Payments").waitFor({ timeout: 15000 });
  // Click first hub in Most Connected Payments to test node selection & transaction details fetch
  await page.locator("button").filter({ hasText: "connected payment" }).first().click();
  await page.getByText("Transaction Details").waitFor({ timeout: 10000 });
  await page.getByRole("link", { name: "View Explanation" }).waitFor({ timeout: 10000 });
  const [graphCsvDownload] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Download Links CSV" }).click(),
  ]);
  const graphCsvText = await readDownloadText(graphCsvDownload);
  assert.ok(graphCsvText.startsWith("Source,Target,Relationship"), "Graph CSV header mismatch");
  console.log("WORKFLOW_5_GRAPH_AND_EXPORT_OK");

  // Workflow 6: Why Flagged / Explainability + CSV/JSON report downloads
  await page.goto(`${BASE_URL}/explainability`, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: "Explain This Decision" }).click();
  await page.getByText(/Why This Payment Was (Flagged|Considered Safe)/).first().waitFor({ timeout: 35000 });
  await page.getByText("What Influenced This Decision?").waitFor({ timeout: 10000 });
  const [explainCsvDownload] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Download Report (CSV)" }).click(),
  ]);
  const explainCsvText = await readDownloadText(explainCsvDownload);
  assert.ok(explainCsvText.includes("feature_importance"), "Explain CSV missing feature_importance");
  const [explainJsonDownload] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Download Data (JSON)" }).click(),
  ]);
  const explainJsonText = await readDownloadText(explainJsonDownload);
  const parsedExplain = JSON.parse(explainJsonText);
  assert.ok(Array.isArray(parsedExplain.feature_importance) && parsedExplain.feature_importance.length > 0);
  console.log("WORKFLOW_6_EXPLAINABILITY_AND_REPORTS_OK");

  await desktopCtx.close();
} finally {
  await browser.close();
}

assert.equal(pageErrors.length, 0, `Uncaught page errors: ${pageErrors.join("; ")}`);
assert.equal(consoleErrors.length, 0, `Console errors: ${consoleErrors.join("; ")}`);
console.log("BROWSER_QA_CLEAN: 0 console errors, 0 page errors");
