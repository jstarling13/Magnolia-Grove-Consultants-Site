#!/usr/bin/env node
/**
 * Builds the two fee data files the storefront prices from, out of the CSVs the
 * ESP+ fee collectors write (pricing-data/chunks/2A-*.csv, 2B-*.csv).
 *
 *   node scripts/buildProductFees.mjs "<dir with the fee CSVs>"
 *
 *   src/config/productFees.json   public: setup, run charge and carton figures per product slug.
 *                                 No supplier, no cost, no ESP id, because it ships to browsers.
 *   src/lib/productCosts.json     server only: our cost side (net cost per quantity break, setup
 *                                 cost) for the internal order email.
 *
 * Products with no row, or with missing carton/setup data, are not an error: the storefront
 * prices them from the high-side estimates in src/lib/allInPricing.ts and flags them estimated.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dir = process.argv[2];
if (!dir || !fs.existsSync(dir)) {
  console.error("usage: node scripts/buildProductFees.mjs <directory with the fee CSVs>");
  process.exit(1);
}

const DIM_DIVISOR = 139;
/** A single carton billing above this is treated as bad data (e.g. centimeters typed as inches). */
const MAX_PLAUSIBLE_CARTON_LB = 150;

function parseCsv(text) {
  const rows = [];
  let row = [];
  let field = "";
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') {
        field += '"';
        i++;
      } else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") {
      row.push(field);
      field = "";
    } else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field);
      field = "";
      if (row.length > 1 || row[0] !== "") rows.push(row);
      row = [];
    } else field += c;
  }
  if (field !== "" || row.length) {
    row.push(field);
    rows.push(row);
  }
  const [header, ...body] = rows;
  return body.map((r) => Object.fromEntries(header.map((h, i) => [h.trim(), (r[i] ?? "").trim()])));
}

const num = (v) => {
  if (v === undefined || v === "") return undefined;
  const n = Number(String(v).replace(/[$,]/g, ""));
  return Number.isFinite(n) ? n : undefined;
};
const round2 = (n) => Math.round(n * 100) / 100;

const files = fs
  .readdirSync(dir)
  .filter((f) => /^(2A|2B|esp-fees).*\.csv$/i.test(f))
  .sort();

const bySlug = new Map();
for (const f of files) {
  for (const r of parseCsv(fs.readFileSync(path.join(dir, f), "utf8"))) {
    if (!r.site_slug) continue;
    if (!bySlug.has(r.site_slug)) bySlug.set(r.site_slug, []);
    bySlug.get(r.site_slug).push(r);
  }
}

const fees = {};
const costs = {};
let withCarton = 0;
let withSetup = 0;
let qur = 0;

for (const [slug, all] of bySlug) {
  // The listed (default) variant is the first one in the file; the site prices that one.
  const variant = all[0].variant;
  const sameVariant = all.filter((r) => r.variant === variant);
  // One price grid reads as rising quantity with a falling (or flat) price. A quantity that
  // goes back down or a price that rises again means the rows after that point belong to a
  // different grid that happens to share the variant label, so the listed grid stops there.
  const rows = [];
  let prevQty = 0;
  let prevPrice = Infinity;
  for (const r of sameVariant) {
    const q = num(r.qty_break);
    const price = num(r.catalog_price);
    if (q !== undefined && price !== undefined && rows.length > 0) {
      if (q <= prevQty || price > prevPrice + 1e-9) break;
    }
    if (q !== undefined) prevQty = q;
    if (price !== undefined) prevPrice = price;
    rows.push(r);
  }
  const first = rows[0];
  const entry = {};
  let estimated = false;

  const setup = num(first.setup_price);
  if (setup !== undefined) {
    entry.setup = round2(setup);
    withSetup++;
  } else estimated = true;

  const run = num(first.run_charge_price);
  entry.run = run !== undefined ? round2(run) : 0;

  const perCarton = num(first.units_per_carton);
  const lb = num(first.carton_lb);
  const l = num(first.carton_l);
  const w = num(first.carton_w);
  const h = num(first.carton_h);
  if (perCarton && perCarton > 0 && lb && lb > 0) {
    const dim = l && w && h ? (l * w * h) / DIM_DIVISOR : 0;
    const billable = Math.max(lb, dim);
    // A "1 per carton" record with 1x1x1 dimensions is a single-unit placeholder, and a cheap item
    // is never packed one to a carton. Billing each piece as its own carton is wildly wrong, so
    // these fall back to the per-unit estimate like any other missing carton data.
    const minPrice = Math.min(
      ...rows.map((r) => num(r.catalog_price)).filter((v) => v !== undefined && v > 0),
      Infinity
    );
    const placeholder =
      perCarton === 1 && ((l && w && h && l <= 1 && w <= 1 && h <= 1) || minPrice < 15);
    if (!placeholder && billable <= MAX_PLAUSIBLE_CARTON_LB) {
      entry.perCarton = perCarton;
      entry.billableLb = round2(billable);
      withCarton++;
    } else estimated = true;
  } else estimated = true;

  // ESP+ catalog price at each quantity break for the listed (default) variant. The storefront
  // prices from these when they are plausible against the site's own tiers.
  const seenQty = new Set();
  const catalog = rows
    .map((r) => [num(r.qty_break), num(r.catalog_price)])
    .filter(([q, price]) => q !== undefined && price !== undefined && q > 0 && price > 0)
    .sort((a, b) => a[0] - b[0])
    .filter(([q]) => (seenQty.has(q) ? false : (seenQty.add(q), true)));
  if (catalog.length > 0) entry.catalog = catalog;

  entry.estimated = estimated;
  // Quote-only is for products ESP+ gives no usable price for at all, or no longer lists (a
  // NOT-FOUND / NOT-LOADED page means the item may be discontinued, so there is nothing to price). A quote-on-request setup,
  // die charge or far-out quantity tier is not: those stay on sale at the high-side estimates
  // (setup defaults to ESTIMATED_SETUP) rather than sending the customer away to ask for a price.
  const pageGone = rows.some((r) => /NOT-FOUND|NOT-LOADED/.test(r.notes ?? ""));
  if (pageGone || (rows.some((r) => r.data_status === "QUR") && catalog.length === 0)) {
    entry.qur = true;
    qur++;
  }
  fees[slug] = entry;

  costs[slug] = {
    setupCost: num(first.setup_cost) ?? null,
    netCost: rows
      .map((r) => [num(r.qty_break), num(r.net_cost)])
      .filter(([q, n]) => q !== undefined && n !== undefined),
  };
}

const out = (file, data) =>
  fs.writeFileSync(path.join(root, file), JSON.stringify(data, null, 2) + "\n");
out("src/config/productFees.json", fees);
out("src/lib/productCosts.json", costs);
console.log(
  `${bySlug.size} products from ${files.length} files: ${withSetup} with setup, ${withCarton} with usable carton data, ${qur} quote-on-request`
);
