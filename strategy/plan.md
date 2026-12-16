# Georgia Power — Deal Strategy & Action Plan

_Oct 14, 2026 · budget $8,000 · prices = supplier catalog (no markup) · profit split 60% us / 40% partner · source: `strategy/optimize.py` (exhaustive search, results in `optimize_results.json`, `final_eval.json`, `packages.json`)_

## Bottom line

1. **The current PDF package does not fit if freight and tax come out of the $8,000.** $6,955.20 merchandise + $35.50 proof/handling + ~$545 freight + 8% GA tax (Harris County, freight taxable) = **$8,138.96 → $138.96 over**.
2. **Recommended (all-in safe):** keep every product and every "love" quantity (Leathermans 24, umbrellas 50, totes 20, pens 500, coozies 1,000 + 300, flashlights 100) and trim only two lines the client said could flex: **cups 150 → 100, pencil cases 75 → 65** (the supplier minimum). All-in total **$7,879.54, leaves $120.46** as a freight cushion. Profit **$2,589.80**, our 60% **$1,553.88**.
3. **If freight & tax are billed on top**, climb the upgrade ladder (cups back to 150, pencil cases 100, coozies 1,500, flashlights 200, pens 750): merchandise + fees **$7,998.70**, profit **$3,136.08**, our 60% **$1,881.65** (+$327.77 vs all-in, +$270.12 vs today's $1,611.53).
4. **Mix barely moves profit.** Every item earns 34–40% except the collapsible coozie (49.8%), so profit ≈ 39% of whatever we spend. Reshuffling within a fixed budget moves profit by ±$60. **The money is in (a) the budget definition (+$546 profit), (b) supplier asks (realistically +$200–275), (c) leading with coozies.**

### Assumptions

| Input                         | Value                                                                                                                    | Source                                                                                                                 |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| Sales tax                     | 8% on merchandise + fees + freight                                                                                       | Harris County / Hamilton GA 31811, GA DOR chart Oct–Dec 2026; GA taxes seller-billed freight; Georgia Power not exempt |
| Freight                       | per-product carton/zone estimate (`build_tracker.freight_est`) — $545.37 for current package (7.8%)                      | Tracker "Shipping & Tax"; 6 items lack an ESP ship point; coozie shipping is quote-on-request (likely overseas)        |
| Freight cushion test          | estimate +25%                                                                                                            | coozie QUR risk                                                                                                        |
| Fees not in catalog line      | coozie virtual proof $20 (cost $10), Leatherman paper proof $12.50 (cost ~$10), umbrella handling $3 (cost $2.70)        | fee audit; first two are now in the PDF                                                                                |
| Mix rules                     | ≥ 9 types, no line > 25% of spend, premium gifts at minimums, coozies ≤ 2,000 total, ponytail cap ≥ 100 if used          | brief                                                                                                                  |
| Client floors ("client-safe") | Leatherman ≥ 24, umbrellas ≥ 50, tote ≥ 20, pens ≥ 500, coozies ≥ 750 + 300, cups ≥ 75, pencil ≥ 65, flashlights 100–200 | client priorities                                                                                                      |

## The three packages

Quantities in brackets are changes vs the current PDF. "Max profit for us" ignores the client floors and is shown only to size the trade-off — **do not present it** (it halves the umbrellas the client loves for +$115 profit).

### A. ALL-IN (freight + 8% tax inside $8,000) — primary

#### Recommended balance

| Item                   |  Qty (vs now) |   Each |  Client total |      Our cost |        Profit |    Margin |
| ---------------------- | ------------: | -----: | ------------: | ------------: | ------------: | --------: |
| Leatherman® Rev        |            24 | $66.50 |     $1,666.00 |     $1,093.40 |       $572.60 |     34.4% |
| Stainless Steel Cup    |     100 (−50) |  $3.38 |       $388.00 |       $237.80 |       $150.20 |     38.7% |
| Rebel Umbrella         |            50 | $25.70 |     $1,441.00 |       $920.80 |       $520.20 |     36.1% |
| Collapsible Can Cooler |         1,000 |  $0.96 |     $1,010.00 |       $507.00 |       $503.00 |     49.8% |
| Slim Can Cooler        |           300 |  $0.62 |       $236.00 |       $161.60 |        $74.40 |     31.5% |
| Pencil Case            |      65 (−10) |  $7.12 |       $532.80 |       $333.68 |       $199.12 |     37.4% |
| Tres-Chic Pen          |           500 |  $0.96 |       $480.00 |       $288.00 |       $192.00 |     40.0% |
| 3-LED Flashlight       |           100 |  $2.58 |       $258.00 |       $154.80 |       $103.20 |     40.0% |
| Madelyn Tote           |            20 | $30.41 |       $703.20 |       $440.92 |       $262.28 |     37.3% |
| Proofs/handling (ESP+) |               |        |        $35.50 |        $22.70 |        $12.80 |           |
| **Total**              | **2,159 pcs** |        | **$6,750.50** | **$4,160.70** | **$2,589.80** | **38.4%** |

Our 60%: **$1,553.88** · Est. freight $545.37 · All-in grand total $7,879.54 → leftover **$120.46** (freight +25%: −$26.79) · If freight/tax billed on top: $6,750.50 → leftover $1,249.50

#### Max value for client

| Item                   |  Qty (vs now) |   Each |  Client total |      Our cost |        Profit |    Margin |
| ---------------------- | ------------: | -----: | ------------: | ------------: | ------------: | --------: |
| Leatherman® Rev        |            24 | $66.50 |     $1,666.00 |     $1,093.40 |       $572.60 |     34.4% |
| Stainless Steel Cup    |     100 (−50) |  $3.38 |       $388.00 |       $237.80 |       $150.20 |     38.7% |
| Rebel Umbrella         |            50 | $25.70 |     $1,441.00 |       $920.80 |       $520.20 |     36.1% |
| Collapsible Can Cooler |         1,000 |  $0.96 |     $1,010.00 |       $507.00 |       $503.00 |     49.8% |
| Slim Can Cooler        |           300 |  $0.62 |       $236.00 |       $161.60 |        $74.40 |     31.5% |
| Pencil Case            |      65 (−10) |  $7.12 |       $532.80 |       $333.68 |       $199.12 |     37.4% |
| Tres-Chic Pen          |           500 |  $0.96 |       $480.00 |       $288.00 |       $192.00 |     40.0% |
| 3-LED Flashlight       |    200 (+100) |  $1.84 |       $368.00 |       $220.80 |       $147.20 |     40.0% |
| Madelyn Tote           |            20 | $30.41 |       $703.20 |       $440.92 |       $262.28 |     37.3% |
| Proofs/handling (ESP+) |               |        |        $35.50 |        $22.70 |        $12.80 |           |
| **Total**              | **2,259 pcs** |        | **$6,860.50** | **$4,226.70** | **$2,633.80** | **38.4%** |

Our 60%: **$1,580.28** · Est. freight $545.37 · All-in grand total $7,998.34 → leftover **$1.66** (freight +25%: −$145.59) · If freight/tax billed on top: $6,860.50 → leftover $1,139.50

#### Max profit for us

| Item                   |  Qty (vs now) |   Each |  Client total |      Our cost |        Profit |    Margin |
| ---------------------- | ------------: | -----: | ------------: | ------------: | ------------: | --------: |
| Leatherman® Rev        |            24 | $66.50 |     $1,666.00 |     $1,093.40 |       $572.60 |     34.4% |
| Stainless Steel Cup    |           150 |  $3.38 |       $557.00 |       $339.20 |       $217.80 |     39.1% |
| Rebel Umbrella         |      25 (−25) | $25.70 |       $798.50 |       $522.80 |       $275.70 |     34.5% |
| Collapsible Can Cooler |  1,500 (+500) |  $0.96 |     $1,490.00 |       $748.00 |       $742.00 |     49.8% |
| Slim Can Cooler        |    500 (+200) |  $0.61 |       $355.00 |       $233.00 |       $122.00 |     34.4% |
| Pencil Case            |     100 (+25) |  $7.12 |       $782.00 |       $483.20 |       $298.80 |     38.2% |
| Tres-Chic Pen          |    250 (−250) |  $0.98 |       $245.00 |       $147.00 |        $98.00 |     40.0% |
| 3-LED Flashlight       |           100 |  $2.58 |       $258.00 |       $154.80 |       $103.20 |     40.0% |
| Madelyn Tote           |            20 | $30.41 |       $703.20 |       $440.92 |       $262.28 |     37.3% |
| Proofs/handling (ESP+) |               |        |        $35.50 |        $22.70 |        $12.80 |           |
| **Total**              | **2,669 pcs** |        | **$6,890.20** | **$4,185.02** | **$2,705.18** | **39.3%** |

Our 60%: **$1,623.11** · Est. freight $507.87 · All-in grand total $7,989.92 → leftover **$10.08** (freight +25%: −$127.04) · If freight/tax billed on top: $6,890.20 → leftover $1,109.80

### B. IF FREIGHT & TAX ARE BILLED ON TOP

#### Recommended balance

| Item                   |  Qty (vs now) |   Each |  Client total |      Our cost |        Profit |    Margin |
| ---------------------- | ------------: | -----: | ------------: | ------------: | ------------: | --------: |
| Leatherman® Rev        |            24 | $66.50 |     $1,666.00 |     $1,093.40 |       $572.60 |     34.4% |
| Stainless Steel Cup    |           150 |  $3.38 |       $557.00 |       $339.20 |       $217.80 |     39.1% |
| Rebel Umbrella         |            50 | $25.70 |     $1,441.00 |       $920.80 |       $520.20 |     36.1% |
| Collapsible Can Cooler |  1,500 (+500) |  $0.96 |     $1,490.00 |       $748.00 |       $742.00 |     49.8% |
| Slim Can Cooler        |           300 |  $0.62 |       $236.00 |       $161.60 |        $74.40 |     31.5% |
| Pencil Case            |     100 (+25) |  $7.12 |       $782.00 |       $483.20 |       $298.80 |     38.2% |
| Tres-Chic Pen          |    750 (+250) |  $0.96 |       $720.00 |       $432.00 |       $288.00 |     40.0% |
| 3-LED Flashlight       |    200 (+100) |  $1.84 |       $368.00 |       $220.80 |       $147.20 |     40.0% |
| Madelyn Tote           |            20 | $30.41 |       $703.20 |       $440.92 |       $262.28 |     37.3% |
| Proofs/handling (ESP+) |               |        |        $35.50 |        $22.70 |        $12.80 |           |
| **Total**              | **3,094 pcs** |        | **$7,998.70** | **$4,862.62** | **$3,136.08** | **39.2%** |

Our 60%: **$1,881.65** · Est. freight $657.98 · All-in grand total $9,349.21 → leftover **−$1,349.21** (freight +25%: −$1,526.87) · If freight/tax billed on top: $7,998.70 → leftover $1.30

#### Max value for client

| Item                   |  Qty (vs now) |   Each |  Client total |      Our cost |        Profit |    Margin |
| ---------------------- | ------------: | -----: | ------------: | ------------: | ------------: | --------: |
| Leatherman® Rev        |            24 | $66.50 |     $1,666.00 |     $1,093.40 |       $572.60 |     34.4% |
| Stainless Steel Cup    |     100 (−50) |  $3.38 |       $388.00 |       $237.80 |       $150.20 |     38.7% |
| Rebel Umbrella         |            50 | $25.70 |     $1,441.00 |       $920.80 |       $520.20 |     36.1% |
| Collapsible Can Cooler |  1,250 (+250) |  $0.96 |     $1,250.00 |       $627.50 |       $622.50 |     49.8% |
| Slim Can Cooler        |    500 (+200) |  $0.61 |       $355.00 |       $233.00 |       $122.00 |     34.4% |
| Pencil Case            |      65 (−10) |  $7.12 |       $532.80 |       $333.68 |       $199.12 |     37.4% |
| Tres-Chic Pen          |           500 |  $0.96 |       $480.00 |       $288.00 |       $192.00 |     40.0% |
| 3-LED Flashlight       |    200 (+100) |  $1.84 |       $368.00 |       $220.80 |       $147.20 |     40.0% |
| Madelyn Tote           |      50 (+30) | $26.44 |     $1,417.00 |       $869.20 |       $547.80 |     38.7% |
| Proofs/handling (ESP+) |               |        |        $35.50 |        $22.70 |        $12.80 |           |
| **Total**              | **2,739 pcs** |        | **$7,933.30** | **$4,846.88** | **$3,086.42** | **38.9%** |

Our 60%: **$1,851.85** · Est. freight $686.43 · All-in grand total $9,309.31 → leftover **−$1,309.31** (freight +25%: −$1,494.64) · If freight/tax billed on top: $7,933.30 → leftover $66.70

#### Max profit for us

| Item                   |  Qty (vs now) |   Each |  Client total |      Our cost |        Profit |    Margin |
| ---------------------- | ------------: | -----: | ------------: | ------------: | ------------: | --------: |
| Leatherman® Rev        |            24 | $66.50 |     $1,666.00 |     $1,093.40 |       $572.60 |     34.4% |
| Stainless Steel Cup    |     100 (−50) |  $3.38 |       $388.00 |       $237.80 |       $150.20 |     38.7% |
| Rebel Umbrella         |      25 (−25) | $25.70 |       $798.50 |       $522.80 |       $275.70 |     34.5% |
| Collapsible Can Cooler |  1,500 (+500) |  $0.96 |     $1,490.00 |       $748.00 |       $742.00 |     49.8% |
| Slim Can Cooler        |    500 (+200) |  $0.61 |       $355.00 |       $233.00 |       $122.00 |     34.4% |
| Pencil Case            |      65 (−10) |  $7.12 |       $532.80 |       $333.68 |       $199.12 |     37.4% |
| Tres-Chic Pen          |  1,000 (+500) |  $0.94 |       $940.00 |       $564.00 |       $376.00 |     40.0% |
| 3-LED Flashlight       |    200 (+100) |  $1.84 |       $368.00 |       $220.80 |       $147.20 |     40.0% |
| Madelyn Tote           |      50 (+30) | $26.44 |     $1,417.00 |       $869.20 |       $547.80 |     38.7% |
| Proofs/handling (ESP+) |               |        |        $35.50 |        $22.70 |        $12.80 |           |
| **Total**              | **3,464 pcs** |        | **$7,990.80** | **$4,845.38** | **$3,145.42** | **39.4%** |

Our 60%: **$1,887.25** · Est. freight $760.35 · All-in grand total $9,451.24 → leftover **−$1,451.24** (freight +25%: −$1,656.54) · If freight/tax billed on top: $7,990.80 → leftover $9.20

### Package comparison (one line each)

| Package                 | Budget case       |    Pieces | Client pays (merch + fees) |        Profit |       Our 60% |     Leftover |
| ----------------------- | ----------------- | --------: | -------------------------: | ------------: | ------------: | -----------: |
| Current PDF             | all-in            |     2,219 |                  $6,990.70 |     $2,685.88 |     $1,611.53 | **−$138.96** |
| **Recommended balance** | **all-in**        | **2,159** |              **$6,750.50** | **$2,589.80** | **$1,553.88** |  **$120.46** |
| Max value for client    | all-in            |     2,259 |                  $6,860.50 |     $2,633.80 |     $1,580.28 |        $1.66 |
| Max profit for us       | all-in            |     2,669 |                  $6,890.20 |     $2,705.18 |     $1,623.11 |       $10.08 |
| **Recommended balance** | **billed on top** | **3,094** |              **$7,998.70** | **$3,136.08** | **$1,881.65** |    **$1.30** |
| Max value for client    | billed on top     |     2,739 |                  $7,933.30 |     $3,086.42 |     $1,851.85 |       $66.70 |
| Max profit for us       | billed on top     |     3,464 |                  $7,990.80 |     $3,145.42 |     $1,887.25 |        $9.20 |

Why "Recommended" over "Max value" in the all-in case: Max value (flashlights 200) is worth +$44 profit and +100 lights but leaves only $1.66 against a freight _estimate_; the coozie's overseas shipping is unquoted. Offer the 200 flashlights as the first add-on once freight is quoted.

### Upgrade ladder (all-in Recommended → "billed on top" Recommended)

Apply in order as budget room appears (freight quote lower than estimate, waivers won, or client confirms freight/tax are extra).

| Step | Change                            | Client +$ | Profit + | Running merch + fees | Why this order                                      |
| ---: | --------------------------------- | --------: | -------: | -------------------: | --------------------------------------------------- |
|    1 | Cups 100 → 150                    |   $169.00 |   $67.60 |            $6,919.50 | restores what the client already saw                |
|    2 | Pencil cases 65 → 100             |   $249.20 |   $99.68 |            $7,168.70 | client "really likes" it; flat price, no break lost |
|    3 | Collapsible coozies 1,000 → 1,500 |   $480.00 |  $239.00 |            $7,648.70 | our best margin (49.8%); $0.96 each                 |
|    4 | Flashlights 100 → 200             |   $110.00 |   $44.00 |            $7,758.70 | twice the lights for $110; unit $2.58 → $1.84       |
|    5 | Pens 500 → 750                    |   $240.00 |   $96.00 |            $7,998.70 | cheapest per-recipient item                         |

With freight/tax inside the budget, each $100 of add-on costs ~$108 of budget plus a little freight; steps 1–2 fit only if freight quotes come in ~$300 under the estimate or waivers land.

## Profit levers memo

### Margin by product (catalog vs our net, at sensible quantities)

| Tier                    | Products                                                                                                                                                          | Margin | Comment                                                          |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | -----: | ---------------------------------------------------------------- |
| Best                    | Collapsible Can Cooler (WBPromotion)                                                                                                                              |  49.8% | catalog = 2× cost on goods **and** setup; push volume here first |
| Standard, no setup drag | Pens, Flashlights, Power Bank, Men's cap                                                                                                                          |  40.0% | no setup (or setup at the same 40%)                              |
| Standard                | Cups, Pencil Case, Tote at 50+, Dry Bag, Manicure, First Aid, Cleaner, Earbuds, Golf Towel/Kit, Tape, Ponytail cap                                                | 37–40% | 40% on goods, 20% on setups → small lines dilute                 |
| Thin                    | Umbrella (36.1% at 50, 34.5% at 25), Leatherman (34.4%, branded/MAP), BruMate (34%), Slim coozie (31.5% at 300 — its $50 setup is billed at cost), Notebook (30%) | 30–36% | keep at minimums; never add volume here to "use up" budget       |

**Push:** collapsible coozies (50%), then pens/flashlights (40%, zero setup, best per-recipient value).
**Hold at minimum:** Leatherman 24 (48 saves only $1/unit), umbrellas 50 (100 saves $0.90/unit), tote 20 (50 drops unit 13% but adds $714 — a value play, not a profit play), slim coozies 300.
**Don't add new product types for profit.** Under this budget a 10th item earns 38–40% at best — no better than adding volume to existing lines — and adds a setup, a proof and another shipment (~$15–90 freight). Only add one (Deluxe First Aid Kit 100, ~$583 with proof/PMS) if the client asks for a safety item.

### Honest client talking points

- **3-LED flashlights → storm readiness.** A utility handing out keychain lights is on-message for outage/storm season. "Double it to 200 for $110 — the price drops from $2.58 to $1.84 each."
- **Collapsible coozies → summer events, crew cookouts, community outreach.** Full-color logo, flat-packs (cheap to ship and store), under $1 each — lowest cost per impression in the package. Optional: front + back full color for $0.98 vs $0.964 (+$16 per 1,000) — same 50% margin for us, better look for them.
- **Stainless cups → field crews**, durable and reusable; 100 is plenty for crews, 150+ when budget allows.
- **Leatherman Rev → recognition/safety-milestone gift for lineworkers**; genuine brand, laser-engraved. Keep 24: volume barely lowers the price.
- **Rebel umbrellas, Madelyn tote, pencil case** → the client's favorites; keep them whole rather than chase price breaks.
- Don't claim "made in USA" (most items are China-origin; Leatherman is USA).

### Supplier negotiation (value at current quantities)

| Supplier / item                  | Ask                                                                                                                                                 |                                        Worth to us |
| -------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------: |
| WBPromotion / collapsible coozie | Freight quote + origin + lead time **now** (required QUR charge); waive $20 virtual proof; 2,500-tier net at 1,000–1,500                            | $10 proof + $10–15 EQP; protects the all-in budget |
| Peerless / Rebel umbrella        | Confirm the $156 4CP setup **replaces** (not stacks on) the $56 setup; waive/reduce setup (our cost $124.80); waive $3 handling; 600-tier net (EQP) |                         up to $125 setup + $54 EQP |
| Hit Promotional / Madelyn tote   | Confirm the $0.65/color extra-color run does **not** apply to full-color transfer; waive $95 setup (cost $76); 100-tier net                         |           $76 + $89 EQP; avoids up to $39 surprise |
| ANYTIME PROMO / flashlights      | Confirm setup really $0; freight from CA; 3,000-tier net                                                                                            |                                            $82 EQP |
| Compass / Leatherman             | 144-tier net (EQP); free e-proof instead of $12.50 paper proof                                                                                      |                                          $55 + $10 |
| Lifeel / cups                    | Confirm 1-color imprint included; 1,000-tier net; setup (cost $35)                                                                                  |                                       $29–43 + $35 |
| Gemline / pencil case            | Any current free-setup promotion; confirm 1-color (multi-color = +$134)                                                                             |                                                $56 |
| First Stage / slim coozie        | Setup is billed to us at full $50 — ask for the normal distributor discount                                                                         |                                               ~$10 |
| Goldstar / pens                  | Confirm no setup charge; standard laser (not Laser Max +$100)                                                                                       |                                  protects $0 setup |

Full upside on the current package ≈ $350 EQP + $423 setup + $23 proofs. Plan on 25–35% success → **+$200–275 profit (+$120–165 our share)**. Keep the catalog sell price when a supplier lowers our net (within the no-markup rule). Pass the **proof** waivers through to the client (they buy back budget room); keep **setup** waivers as margin unless needed to close.

### Risks

| Risk                                                                              | Impact                                                                                                            | Mitigation                                                                                                             |
| --------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Coozie shipping is quote-on-request, likely overseas                              | could exceed the whole $120 cushion; +25% freight puts Recommended $26.79 over                                    | get WBPromotion's quote before sending the final PDF; fallback: win the proof waivers, or trim cups 100 → 75 (−$59.00) |
| 6 items have no ESP ship point                                                    | freight estimate uncertain                                                                                        | ask each supplier for ship point + freight to 31811                                                                    |
| Lead times / China origin (coozies, slim coozies, umbrellas, pencil cases, totes) | holiday season; Chinese New Year (Feb 2027) shutdowns                                                             | get in-hands date from client; confirm production + transit times before PO                                            |
| Logo colors                                                                       | tote extra-color run ($0–39), pencil case multi-color (+$134), umbrella setup stacking (+$56), Leatherman art QUR | get the logo file and color count first                                                                                |
| Ship-to changes                                                                   | Atlanta delivery = 8.9% tax (≈ +$65)                                                                              | confirm single ship-to Hamilton, GA 31811                                                                              |
| Partner split                                                                     | numbers assume 60/40                                                                                              | confirm                                                                                                                |

## Action plan

### Top 5 (in order)

1. **Ask Georgia Power: is the $8,000 all-in (freight + sales tax) or merchandise only?** Also ship-to address, in-hands date, logo color count. Worth +$546 profit / +$328 our share.
2. **Update the PDF to the all-in Recommended package** (cups 100, pencil cases 65; everything else unchanged) so the proposal fits $8,000 all-in; include the upgrade ladder as the "if freight & tax are billed separately" option.
3. **Get the WBPromotion coozie freight quote and lead time** (largest freight unknown), plus ship points from the 6 suppliers ESP+ doesn't list.
4. **Negotiate waivers and EQP** in the order of the table above (Peerless setup, WBPromotion proof, Hit setup + extra-color, ANYTIME/Compass/Lifeel EQP).
5. **Lead with coozies and flashlights** when talking upgrades (best margin, best per-recipient value); don't cut umbrellas or totes to chase profit — that only adds $60–115.

### (a) PDF agent

Apply exactly:

```python
PACKAGE = {
    "Leatherman® Rev": 24,
    "Stainless Steel Cup": 100,
    "The Rebel Umbrella": 50,
    "Collapsible Can Cooler": 1000,
    "Slim Can Cooler": 300,
    "Mobile Office Pencil Case": 65,
    "Tres-Chic Metal Stylus Pen": 500,
    "3-LED Mini Flashlight": 100,
    "The Madelyn Cotton Canvas Tote Bag": 20,
}
```

- Expected PDF package total: $6,715.00 merchandise + $32.50 proofs = **$6,747.50**, leaving **$1,252.50** (covers est. freight $545.37 + 8% tax $583.67 + $3 handling, ~$120 spare).
- **SKIP: no change** (Power Bank, Platinum Golf Kit, BruMate, Earbuds stay advised-against).
- Wording: the leftover line should say it covers **shipping and sales tax** (est. ≈ $1,130), not shipping alone.
- Optional sentence for the next-steps block: _"If freight and sales tax are billed separately from the $8,000, we recommend adding 50 cups, 35 pencil cases, 500 collapsible coolers, 100 flashlights (drops them to $1.84 each) and 250 pens — $1,248.20 more, bringing the package to $7,995.70 including proof fees."_
- Keep this dict ready to swap in if the client confirms freight/tax are extra:

```python
PACKAGE = {
    "Leatherman® Rev": 24,
    "Stainless Steel Cup": 150,
    "The Rebel Umbrella": 50,
    "Collapsible Can Cooler": 1500,
    "Slim Can Cooler": 300,
    "Mobile Office Pencil Case": 100,
    "Tres-Chic Metal Stylus Pen": 750,
    "3-LED Mini Flashlight": 200,
    "The Madelyn Cotton Canvas Tote Bag": 20,
}
```

(merchandise $7,963.20 + $32.50 proofs = $7,995.70; the PDF's own budget check still passes.)

### (b) Spreadsheet agent — scenarios to add

1. Scenario rows for: Current PDF; Recommended all-in; Max value all-in; Max profit all-in; Recommended billed-on-top; Max value billed-on-top; Max profit billed-on-top (quantities in `strategy/packages.json`). Columns: merch, fees, est. freight, 8% tax, grand total, leftover, profit, our 60%, partner 40%, pieces.
2. A budget toggle: "Freight & tax inside $8,000? Y/N".
3. Sensitivities: freight +25% (coozie QUR) and Atlanta 8.9% tax.
4. The upgrade ladder (5 steps above) with cumulative totals.
5. Negotiation upside table (EQP net savings, setup-waiver cost, proof waivers) with a "won?" checkbox feeding profit.
   Check figures: current all-in $8,138.96; Recommended all-in $7,879.54 / profit $2,589.80; Recommended billed-on-top $7,998.70 / profit $3,136.08.

### (c) Alternatives agent — which swaps to accept

Accept a swap only if **all** hold: same product type and equal or better look (full-color logo where the PDF shows one); client price ≤ current catalog price at the package quantity; profit at package quantity ≥ current + $40 **or** margin ≥ current + 5 pts; total fees disclosed (setup, proof, run, freight point); lead time no worse; supplier not a one-off unknown.
Priority targets: **Slim Can Cooler** (31.5%, setup at cost), **Rebel Umbrella** (36%, $156 setup), **Madelyn Tote** ($95 setup, extra-color uncertainty), **Leatherman** (only a genuine Leatherman Rev from a supplier with a better discount — client asked for Leathermans by name). Reject anything that changes a client favorite's look (umbrella, tote, pencil case) without a mockup the client approves. Accept the WBPromotion **front + back full-color** coozie grid ($0.98) as an optional upgrade.
_No `strategy/alternatives.json` existed when this plan was written; re-check it and apply these rules._

### (d) The user — questions, in priority order

1. **Georgia Power:** Is $8,000 all-in or merchandise only? Ship-to address (one drop to Hamilton, GA 31811?) and in-hands date? How many logo colors / do they have vector art? Tax-exempt certificate (assumed no)?
2. **WBPromotion (coozie):** freight cost + origin + transit to 31811 for 1,000 and 1,500; lead time; waive $20 virtual proof; 2,500-tier pricing at 1,500; front + back full-color price confirmation.
3. **Peerless (umbrella):** does the $156 4CP setup replace the $56 setup? Waive/reduce setup, waive $3 handling; freight + lead time from China; 600-tier net.
4. **Hit Promotional (tote):** does $0.65/extra color apply to full-color transfer? Waive $95 setup; 100-tier net; freight from Largo, FL.
5. **ANYTIME PROMO (flashlights):** confirm no setup; freight to GA (listed only for CA); 3,000-tier net.
6. **Compass (Leatherman):** 144-tier net (EQP); e-proof instead of paper; lead time.
7. **Lifeel (cups), Gemline (pencil case), First Stage (slim coozie), Goldstar (pens):** ship point + freight, setup confirmation/discount, imprint included.
