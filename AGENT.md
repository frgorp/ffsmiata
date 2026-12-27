# AGENT.md — Tuning Context & Maintenance Guide (`ffsmiata`)

This file preserves the full hardware specification, tuning decisions, Speeduino `202501` INI rules, and safety constraints for this repository so any future AI assistant or contributor can pick up cleanly when reviewing datalogs or adjusting the tune.

---

## 1. Repository Structure

- `1990_Miata_1.6_SpeedyEFI_Drivable_Basemap.msq` — Active Speeduino `202501` TunerStudio tune file (built from official `speeduino/Tunes` `Mazda/NA6 PNP base tune.msq`, validated against `speeduino 202501.7` `speeduino.ini`).
- `scripts/render_previews.py` — Pure-Python (stdlib-only) SVG renderer that reads the `.msq` and generates all 2D heatmaps, 3D surface plots, 1D curve panels, and the AI-guesstimate dyno comparison chart into `docs/`.
- `docs/*.svg` — Rendered previews embedded in `README.md`. Always regenerate via `python3 scripts/render_previews.py` after any `.msq` change.
- `README.md` — User-facing documentation, setup checklist, Spartan 3 wiring notes, and AI usage disclosure.

---

## 2. Exact Vehicle & Hardware Specification (Ground Truth)

| Subsystem | Confirmed Hardware / Configuration |
| :--- | :--- |
| **Vehicle / Engine** | 1990 Mazda Miata (NA6), 1.6L B6ZE (9.4:1 CR) |
| **Supercharger** | **Fast Forward Superchargers (FFS) coldside Eaton TVS900** (4-lobe 160° high-helix, non-intercooled, standard ~10 psi / ~170 kPa target) |
| **Intake & Exhaust** | Cold air intake (1990 barn-door AFM deleted), aftermarket tubular header (two collector O2 bungs), aftermarket catalytic converter retained |
| **Fuel** | **91 octane** pump gas |
| **ECU** | **Older SpeedyEFI 90–93 NA6 PnP** (`pinLayout = "NA6 MX5 PNP"` — **NOT** Fishdog/UA4C), running patched Speeduino branch **`frgorp/speeduino@202501.7-ffsmiata-fixes`** (`signature="speeduino 202501"`, tag `202501.7` + backports for `#1582`, `#1528`, `#1783`, `a3ef10e`) |
| **Primary Fuel System** | **4 × Flow Force 380cc EV14** injectors (3 bar / 43.5 psi stock NA6 FPR, paired batch fire `1+3 & 2+4`, `divider = 2`, `Alternating`, `Req_Fuel = 7.1 ms`, `injOpen = 1.1 ms` @ 13.2V + EV14 voltage compensation curve) + **DeatschWerks DW200 (255 LPH)** in-tank pump |
| **FFS Piggybacks** | **FFS timing retard card DISABLED / REMOVED** (SpeedyEFI controls 100% of spark). **FFS eCool 5th-injector fuel card KEPT ACTIVE** for light upstream charge cooling in **positive boost only** (vacuum, tip-in, and standalone RPM fuel modes disabled on the card). *(Optional future upgrade: wire 5th injector trigger to empty ECU connector slot `2Y` [`INJ3`] + Speeduino Staged Injection to remove the last piggyback box.)* |
| **Ignition** | Stock 1990 1.6L wasted-spark coils & igniter (`IgInv = "Going Low"`, `dwellcrank = 4.5 ms`, `dwellrun = 3.8 ms` [~3.5 ms @ 14.2V], `dwellLim = 8.0 ms`), stock 4G63 optical CAS (`TrigEdge/Sec = RISING`, `FixAng = 10.0°`). Recommend 1-step colder plugs (e.g., NGK BKR7E) gapped `0.025–0.028"`. |
| **Wideband O2** | **14Point7 Spartan 3** (heated Bosch LSU 4.9 in header collector bung #1; 0–5V linear: `0V = 10.0 AFR / 0.68 λ`, `5V = 20.0 AFR / 1.36 λ`, TunerStudio `14Point7` preset). Switched IG1 12V via unused interior fuse box `AIR BAG` slot (5A fuse); **split grounds** (White heater ground → chassis/block, Black electronics ground → SpeedyEFI sensor ground). Separate dash AFR gauge uses collector bung #2. |
| **Other Sensors** | **Variable TPS (VTPS)** (`CTPSEnabled = "Off"`), **GM open-element IAT mounted PRE-blower** (~4–8" upstream of TB in CAI/silicone coupler), stock Mazda CLT, internal 2.5-bar MAP. |
| **Idle Control** | **Stock 2-wire PWM IACV active** (`iacAlgorithm = "PWM Open loop"`, `160 Hz`, `iacPWMrun = "Yes"`, warmup duty `68% @ -20°C → 30% @ 85°C+`, cranking duty `75% → 42%`, `4.0 s` taper). **Throttle-body thermowax coolant passage is blocked off** by the FFS IACV adapter plate. Paired with **Idle Advance (`Added`, TPS)** targeting `900 RPM` warm. |

---

## 3. Owner Priorities & Intentional Calibration Decisions

Do **not** silently undo these intentional choices without confirming with the owner:

1. **Reliability & drivability over peak dyno numbers:** Owner is happy around ~165–175 whp with wide 91-octane knock margin and stock 1.6L drivetrain/6" diff longevity—do not push aggressive boost timing unless explicitly requested alongside knock-verified logs/det cans.
2. **No lean cruise (`14.7` flat):** Owner does not care about highway MPG and retains a catalytic converter. Keep light-cruise `afrTable` capped at **`14.7`** (idle `14.2`, 102 kPa `12.6`, boost `11.5–11.8`).
3. **Keep `afrTable` honest (`11.5–11.8` in boost):** Never raise boost `afrTable` to `~12.7` to "leave room for the 5th injector" (doing so tricks VE Analyze Live / AFR Error into leaning combined AFR out to `12.7` in boost!). Instead, split fuel by adjusting `116–200 kPa` **`veTable`** rows slightly (~5–8% down from primary-only VE) and dialing the FFS fuel card lightly so **~90% of boost fuel comes evenly from the 4 Flow Force EV14 port injectors** and ~8–10% comes from the upstream eCool 5th injector.
4. **Keep `egoMAPMax = 86 kPa` while FFS 5th-injector card is active:** Prevents closed-loop EGO from fighting the unmonitored 5th injector in boost. Only raise `egoMAPMax` (e.g., to `96 kPa`) if the FFS fuel card is removed or migrated to SpeedyEFI `INJ3` Staged Injection.
5. **Pre-blower GM IAT compensation:** Because the GM IAT is pre-blower and cannot see TVS900 compression heat, `iatRetBins` is intentionally shifted early (**`25°C: 0° → 32°C: -1° → 38°C: -2° → 45°C: -4° → 55°C: -6° → 65°C: -8°`**). If the owner ever locates/taps a post-blower manifold bung, move `iatRetBins` up to **`50–90°C`**.
6. **Cat-safe engine protection:** `engineProtectType = "Both"` (cuts spark AND primary fuel—never `"Spark Only"`, which dumps raw fuel into the hot tubular header and catalytic converter). Overboost ceiling is `boostLimit = 194 kPa` (~13.6 psi) with `engineProtectMaxRPM = 2000`.
7. **Known rich first-boost expectation:** Because pre-blower IAT misses ~30–50°C of post-blower temperature rise, the 4 × 380cc primaries alone are already close to `11.6 AFR` at 9–10 psi; with the FFS 5th-injector card active, initial boost pulls will likely read rich (`~9.5–10.8 AFR`). Advise trimming the FFS fuel card light first (and/or gently nudging boost VE rows) rather than slashing primary VE down to 50–60%.

---

## 4. Technical Guardrails for Editing the `.msq` (Speeduino `202501.7` INI)

Always respect these firmware/INI constraints when programmatically editing the `.msq`:

- **XML Header & Namespace:** `<?xml version='1.0' encoding='ISO-8859-1'?>`, `<msq xmlns="http://www.msefi.com/:msq">`, `signature="speeduino 202501"`.
- **Never alter critical hardware polarity/layout silently:** Keep `pinLayout = "NA6 MX5 PNP"`, `IgInv = "Going Low"`, `TrigPattern = "4G63 / Miata / 3000GT"`, `sparkMode = "Wasted Spark"`, `injLayout = "Paired"`, `inj4CylPairing = "1+3 & 2+4"`.
- **Sync `afrTable` and `lambdaTable`:** Both exist in Page 4; whenever `afrTable` changes, recompute `lambdaTable = round(afr / 14.7, 4)`.
- **Table orientation in `.msq`:** 16 rows = load ascending (`row 0 = 20 kPa`, `row 15 = 200 kPa`), 16 cols = RPM ascending (`col 0 = 600 RPM`, `col 15 = 7400 RPM`).
- **Speeduino Idle Advance sign convention:** `CLIdleDelta = CLIdleTarget − RPM` (opposite of MegaSquirt!). Positive `idleAdvBins` = RPM sagging *below* target → positive `idleAdvValues` to catch stalls. Current symmetric curve: `[-200, -100, -40, 40, 100, 200]` → `[-3, -1, 0, 0, 3, 6]`.
- **Exact INI enum strings & quantization:**
  - `SoftLimitMode` enum for relative retard has a literal trailing space: `"Relative "`.
  - `rpmBins` / `rpmBins2` / `rpmBinsAFR` / `SoftRevLim` / `hardRevLim` / `engineProtectMaxRPM`: multiples of **`100`**.
  - `fuelLoadBins` / `mapBins1` / `loadBinsAFR` / `egoMAPMin` / `egoMAPMax` / `boostLimit` / `idleFreq`: multiples of **`2`**.
  - `rollingProtRPMDelta` / `taeBins` / `aeTime` / `idleAdvBins` / `iacCLValues` / `dfcoRPM`: multiples of **`10`**.
  - `crankingEnrichValues`: multiples of **`5`**.
  - `idleKP` / `idleKI`: multiples of **`0.03125`**.
- **After any `.msq` edit:**
  1. Validate XML well-formedness, axis monotonicity, and quantization.
  2. Run `python3 scripts/render_previews.py` and verify all SVGs in `docs/` parse cleanly as XML.
  3. Update `README.md` if any key spec or safety limit changed.

---

## 5. Audit & Changelog Context (Already Fixed)

An independent zero-context audit against `speeduino 202501.7` caught and resolved these leftover bugs from the official `speeduino/Tunes` NA6 starter map:
- `taeRates` was `97–113%` in `PW Adder` mode (fixed to `6–30%`).
- `egoTemp` was `158°C` (Fahrenheit entered in Celsius; fixed to `65°C`).
- `aseTaperTime` was `25.5 s` (`0xFF` leftover; fixed to `4.0 s`).
- `airDenRates` had an `83%` kink at `62°C` (fixed to `88%` per ideal gas law).
- Rolling rev cut (`-300 RPM`) overlapped `SoftRevLim` and used `Spark Only` cut (fixed to `Both`, `SoftLimitMode = "Relative "`, `Soft = 6800`, `Hard = 7200`, deltas `-150/-100/-60/-20`).
- `dwellrun` raised from `3.3 ms` → `3.8 ms` (~3.5 ms @ 14.2V; `dwellLim = 8.0 ms`) to avoid rich-boost spark blowout on stock 1.6L coils.
- `FixAng` pre-set to `10.0°`, `fanSP = 94°C` / `fanHyster = 4°C`, `fanWhenOff = "No"`, `rpmwarn/rpmdang = 6500/7000`, `afrProtectDeviation = 2.0`.

---

## 6. Pending Real-World Next Steps (When User Returns With Logs)

When the user finishes hardware install and shares TunerStudio `.mlg`/`.msl` logs or symptoms:
1. Confirm **base timing verified at `10° BTDC`** with a timing light across 1000–4000 RPM, and verify `tpsMin`/`tpsMax`, GM IAT, Mazda CLT, and Spartan 3 calibrations are burned.
2. Check warm idle (~900 RPM at `30%` IACV open-loop duty, ~`14.2 AFR`, `~2.1 ms` PW) and cold-start idle RPM (adjust cold `iacOLPWMVal` if needed since thermowax is blocked).
3. Dial in vacuum VE (`20–94 kPa`) and TPS AE tip-in (`taeRates`), then enable `dfcoEnabled = "On"` and `egoAlgorithm = "Simple"` (or `"PID"`).
4. Review gradual boost logs (`3 psi → 6 psi → 10 psi`) checking Spartan 3 AFR (`11.5–11.8`), injector DC, coil misfires/blowout, and GM IAT; help balance FFS 5th-injector card vs. boost VE rows (or migrate the 5th injector to `2Y` / `INJ3` Staged Injection if the owner chooses to remove the final piggyback).
