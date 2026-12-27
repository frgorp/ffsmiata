# 1990 Mazda Miata (NA6 1.6L) — SpeedyEFI Drivable Basemap

A cleaned-up, drivable starter tune (`.msq`) for a **1990 Mazda Miata (NA6, 1.6L B6ZE)** running an older-style **SpeedyEFI NA6 Plug-and-Play (Speeduino)** ECU on patched firmware branch **[`frgorp/speeduino@202501.7-ffsmiata-fixes`](https://github.com/frgorp/speeduino/tree/202501.7-ffsmiata-fixes)** (`speeduino 202501` signature).

> **AI Usage Notice:** The tune modifications, `speeduino.ini` validation, and documentation in this repository were generated with AI assistance (Google Antigravity / Gemini), starting from the official [`speeduino/Tunes` `Mazda/NA6 PNP base tune.msq`](https://github.com/speeduino/Tunes) and verified against the official Speeduino `202501.7` `speeduino.ini`. This is a **starting basemap**, not a final dyno-verified tune—you must verify sensor calibrations, sync base timing with a timing light, and monitor a wideband O2 sensor before putting the engine under heavy load.

> [!IMPORTANT]
> **Boosted FFS TVS900 Starting Tune (`20–200 kPa`, Flow Force 380cc + DW200 + FFS eCool 5th-Injector Card):** This `.msq` is scaled for **4 × Flow Force 380cc EV14 primaries + DW200 fuel pump** on an **FFS TVS900** coldside supercharger with the **FFS timing retard card disabled** and the **FFS eCool 5th-injector fuel card kept active** for upstream charge cooling. It includes ultra-safe 91-octane boost spark retard (`13–14°` peak @ 9–10 psi), early pre-blower IAT spark retard (`25–65°C`, up to `-8°`), a **`194 kPa` (~13.6 psi)** Spark+Fuel overboost cut, and EGO capped at `86 kPa` so it won't fight the 5th injector. **Verify 10° BTDC base timing with a timing light** (`FixAng` is already pre-set to `10°`), cross-check your Flow Force kit's serial-matched deadtime card, and **ease into boost gradually while watching your Spartan 3 wideband** (`11.5–11.8 AFR`) before full-throttle pulls.

---

## Complete Vehicle & Hardware Setup

| Item | Configuration |
| :--- | :--- |
| **Engine & Induction** | 1.6L B6ZE + **Fast Forward Superchargers (FFS) TVS900** coldside supercharger + aftermarket tubular header + cold air intake (AFM deleted) |
| **ECU / Board Layout** | Older SpeedyEFI 90–93 NA6 PnP (`pinLayout = NA6 MX5 PNP`, not Fishdog/UA4C) |
| **Firmware Signature** | `speeduino 202501` — recommended: build/flash patched branch [`frgorp/speeduino@202501.7-ffsmiata-fixes`](https://github.com/frgorp/speeduino/tree/202501.7-ffsmiata-fixes) (backports 4 drivability fixes onto `202501.7`: `#1582` atomic overdwell, `#1528` 71.6-min `micros()` rollover in overdwell & AE, `#1783` pending fuel wraparound, and `a3ef10e` DFCO-during-ASE guard) |
| **Fuel System** | 91 octane pump gas; **Flow Force 380cc EV14** primary injectors (`Req_Fuel = 7.1 ms`, `injOpen = 1.1 ms` @ 13.2V + EV14 voltage compensation, batch fire 1+3 & 2+4) + **DeatschWerks DW200 (255 LPH)** in-tank pump + **FFS eCool 5th-injector fuel card kept active** for boost charge cooling (can be dialed light since the 380cc primaries handle the bulk of fueling evenly per cylinder) |
| **Ignition & Timing** | Stock 1.6L coils & igniter (`Wasted Spark`, `Going Low`, `4.5 ms` crank / `3.8 ms` run dwell [`~3.5 ms` @ 14.2V], `8.0 ms` max limit), stock 4G63 CAS; **FFS timing retard card disabled / removed** (SpeedyEFI controls 100% of spark timing) |
| **Wideband O2 & Monitoring** | **14Point7 Spartan 3** wired to SpeedyEFI (0–5V linear: `0V = 10.0 AFR / 0.68 λ`, `5V = 20.0 AFR / 1.36 λ`, TunerStudio `14Point7` preset) + separate dash AFR gauge for live monitoring |
| **Other Sensors** | Variable TPS (VTPS), **GM open-element IAT (pre-blower in CAI)**, stock Mazda CLT, internal 2.5-bar MAP |
| **Idle Control** | Stock 2-wire PWM IACV (`PWM Open loop`, `160 Hz`, throttle-body thermowax coolant passage blocked off) + **Idle Advance** stall catch |
| **Closed-Loop EGO** | Pre-configured for **`26–86 kPa`** (`±10%`, min CLT `65°C`, kept off before boost so EGO never fights the FFS 5th-injector card); left on `No correction` until Spartan 3 is calibrated and verified |

---

## Files

- [`1990_Miata_1.6_SpeedyEFI_Drivable_Basemap.msq`](./1990_Miata_1.6_SpeedyEFI_Drivable_Basemap.msq) — Ready-to-load TunerStudio tune file (`speeduino 202501` signature).
- [`scripts/render_previews.py`](./scripts/render_previews.py) — Script to regenerate the SVG table previews below directly from the `.msq` file.
- [`AGENT.md`](./AGENT.md) — Full vehicle/tuning context and Speeduino `202501` guardrails for future sessions.
- **Recommended Firmware Fork:** [`frgorp/speeduino@202501.7-ffsmiata-fixes`](https://github.com/frgorp/speeduino/tree/202501.7-ffsmiata-fixes) — Official `202501.7` + 4 backported drivability fixes (`#1582`, `#1528`, `#1783`, `a3ef10e`).

---

## Table & Curve Previews

### VE Fuel Table (%)
![VE Fuel Table](docs/ve_table.svg)

![3D VE Fuel Table](docs/ve_table_3d.svg)

### Ignition Advance Table (° BTDC — Boosted 91 Octane)
![Ignition Advance Table](docs/ignition_table.svg)

![3D Ignition Advance Table](docs/ignition_table_3d.svg)

### Target AFR Table
![Target AFR Table](docs/afr_table.svg)

![3D Target AFR Table](docs/afr_table_3d.svg)

### Idle, Enrichment, Boost & Spark Retard Curves
![Idle, Enrichment, Boost & Spark Retard Curves](docs/curves_overview.svg)

### Estimated WHP & Torque Comparison *(Just Some Rando AI Guess — Not Real Dyno Data!)*
> **Disclaimer:** The chart below is strictly a back-of-the-envelope AI guesstimate for rough intuition—**not** real dyno measurements. Actual output depends heavily on pulley size, blower health, header/exhaust, ambient temp, eCool spray rate, and engine condition.

![Estimated WHP & Torque Comparison](docs/estimated_dyno_comparison.svg)

---

## Key Changes Over the Stock GitHub NA6 Base Tune

The official `speeduino/Tunes` NA6 starter map is only rough enough to get the engine running. This tune fixes several drivability bugs and tailors it for the setup above:

1. **Boost-Scaled 16×16 Axes, Smooth VE & AFR Tables (`20–200 kPa`, `incorporateAFR = Yes`):**
   - Rescaled all three tables to `600–7400 RPM` × `20–200 kPa` (~14.5 psi ceiling), replacing the stock GitHub map's duplicate RPM bins (`6600/6600`), lean overrun holes (`14%`), and WOT spikes (`155%`).
   - Target AFR: **14.2** at idle, **14.7** flat across light cruise, **12.6** at atmospheric WOT (`102 kPa`), ramping smoothly to **11.5–11.8** in boost (`146–200 kPa`).
   - Scaled for **Flow Force 380cc EV14 injectors** (`Req_Fuel = 7.1 ms`, `injOpen = 1.1 ms` @ 13.2V, EV14 voltage compensation curve `8.5–15.6V`) + **DW200** pump + **FFS eCool 5th-injector fuel card**. Boost VE rows (`116–200 kPa`) taper gently (`94% → 82%`) since `multiplyMAP = Fixed` scales the 4 × 380cc primaries by `MAP / 100` while the FFS 5th injector sprays eCool charge-cooling fuel on top—biased rich/safe to dial in cleanly with the Spartan 3 wideband.
2. **Ultra-Safe 91-Octane Boosted Ignition Map (`advTable1`) + Pre-Blower IAT Retard:**
   - **FFS timing card disabled**—SpeedyEFI controls 100% of spark timing: **12°** base idle, **31–36°** light cruise, **10–26°** at `102 kPa`, then conservative boost retard for initial pulls (**9–14°** at `162 kPa / ~9 psi`, **8–12°** at `180 kPa / ~11.6 psi`, **7–10°** at `200 kPa / ~14.5 psi`).
   - Early **pre-blower IAT spark retard** (`0°` @ 25°C, `-1°` @ 32°C, `-2°` @ 38°C, `-4°` @ 45°C, `-6°` @ 55°C, `-8°` @ 65°C) to protect against hot ambient air / underhood heatsoak since pre-blower IAT doesn't see TVS900 compression heat *(if you later relocate the GM IAT post-blower into the FFS manifold, shift `iatRetBins` up to `50–90°C`)*, plus **`194 kPa` (~13.6 psi) Spark+Fuel overboost protection**.
3. **Fixed TPS Acceleration Enrichment:**
   - The stock map had `taeRates = 97–113%` in `PW Adder` mode (effectively doubling fuel on tip-in). Corrected to **`6–30%`** across `50–700 %/s` (`taeThresh = 45 %/s`, `aeTime = 160 ms`) for crisp VTPS response.
4. **Stock 2-Wire PWM IACV (Thermowax Coolant Passage Blocked) + VTPS:**
   - Configured **`iacAlgorithm = PWM Open loop`** at **`160 Hz`** (`1` channel, `Normal` polarity, `Run valve before cranking = Yes`) with a full cold-to-warm duty curve (`68%` at `-20°C` → `48%` at `20°C` → `30%` warm at `85°C+`) and cranking duty (`75% → 42%`, `4.0 s` taper) to replace the blocked-off thermowax fast-idle valve without PID hunting.
   - Pre-configured safe closed-loop limits (`22%–75%` duty, avoiding the NA6 valve's bottom dead/inversion zone) and gentle PID gains (`P=1.5, I=0.25, D=0`) if you later switch to `PWM Closed+Open loop`.
   - Set `CTPSEnabled = Off` (for VTPS) and enabled **Idle Advance (`Added`, TPS mode)** tracking the CLT idle target curve (`1450 RPM` cold → `900 RPM` warm; `CLIdleDelta = Target - RPM`: adds up to **+6°** on a 200 RPM dip, pulls **-3°** on a 200 RPM flare).
   - Added **Cold Advance** (`+2° to +4°` below 60°C CLT) and smoothed cranking/ASE/WUE curves.
5. **Coils, Redline, Cooling Fan, Air Density, ASE & EGO Fixes (including blind-audit catches):**
   - Set dwell to **`4.5 ms` crank / `3.8 ms` run** (`~3.5 ms` @ 14.2V; `dwellLim = 8.0 ms`) for reliable boost spark on stock 1.6L coils (pair with 1-step colder NGK BKR7E plugs gapped to `0.028"`).
   - Fixed rev limiter & engine protection: switched `engineProtectType` from `Spark Only` → **`Both`** (cuts spark + primary fuel so raw fuel isn't dumped into the hot tubular header), set `SoftLimitMode = Relative` (`-10°` at `6800 RPM`), `hardRevLim = 7200 RPM`, and tightened rolling cut deltas (`-150 / -100 / -60 / -20 RPM`) so rolling cut doesn't overlap the soft limiter.
   - Fixed leftover stock GitHub map bugs: `aseTaperTime` (`25.5 s` → **`4.0 s`**), `airDenRates` kink at `62°C` (`83%` → **`88%`**), `FixAng` pre-set to **`10.0°`**, `fanWhenOff = No`, symmetric Idle Advance deadband (`±40 RPM = 0°`), and tach warning (`6500 / 7000 RPM`).
   - Fixed radiator fan trigger from `80°C` to **`94°C` on / `90°C` off** (matches the stock 88°C thermostat).
   - Fixed EGO min coolant temp (stock map had `158°C` → now **`65°C`**) and pre-configured safe **EGO** (`26–86 kPa`, `±10%`, off before boost/5th-injector activation) and **DFCO** (`1800 RPM`) settings—left **Off / No correction** until TPS and wideband are calibrated.

---

## Pre-Drive Setup Checklist (TunerStudio)

1. **Back up your current tune first** (`File → Save Tune As`) and confirm `Settings → Engine Constants → Board Layout` matches **`NA6 MX5 PNP`**.
2. **Build & flash the patched firmware branch [`frgorp/speeduino@202501.7-ffsmiata-fixes`](https://github.com/frgorp/speeduino/tree/202501.7-ffsmiata-fixes)** before loading this `.msq`:
   - **PlatformIO:** `pio run -e megaatmega2560 -t upload`
   - **Arduino IDE:** Open `speeduino/speeduino.ino`, select **Arduino Mega or Mega 2560**, and upload.
   - *(It keeps the exact `speeduino 202501` signature and EEPROM layout—compatible with stock `202501.7` TunerStudio INI.)*
3. **Calibrate sensors:**
   - `Tools → Calibrate TPS` (closed throttle and WOT).
   - `Tools → Calibrate Temperature Tables`: **IAT → GM**, **CLT → Mazda/Miata**.
   - `Tools → Calibrate AFR Table` to match your wideband controller.
4. **Verify base ignition timing with a timing light:**
   - Lock timing to **10° fixed**, start the engine, adjust **Trigger Angle** until the crank pulley aligns at 10° BTDC, then switch back to **Use Table**.
5. **Dial in warm idle baseline:**
   - At operating temp (>80°C CLT), with the IACV sitting at its `30%` warm open-loop duty, adjust the throttle body idle air bypass screw so warm idle settles at **~900 RPM** (matching the Idle Advance target). If cold idle is slightly high or low with the thermowax blocked off, nudge the cold `iacOLPWMVal` points up/down by a few percent.
   - Once VE and warm open-loop idle are dialed in, you can optionally switch `iacAlgorithm` to **`PWM Closed+Open loop`** (limits and gentle PID gains are already pre-filled).
6. **Enable DFCO & EGO after calibration:**
   - Once VTPS is calibrated: set **DFCO → On**.
   - Once wideband is wired and verified against TunerStudio: set **EGO Control → Simple** (or `PID`) and use VE Analyze Live / datalogs to fine-tune the VE table.

---

## Wideband O2 Wiring Notes (NA6)

- **Do not power the Spartan 3 from the Speeduino/SpeedyEFI board**—the Bosch LSU 4.9 heater pulls 3–5A+ PWM current.
- **Switched 12V tap:** On non-airbag / SRS-deleted 1990 Miatas, the interior fuse box **AIR BAG** slot is a switched **IG1** circuit (live in ON & START). Use an ATO/ATC Add-A-Circuit fused to **5A** (verify the hot side with a multimeter first).
- **Split grounds (critical on Spartan 3):** Connect **Heater Ground (White)** to a solid chassis/engine block ground, and **Electronics Ground (Black)** to the **SpeedyEFI sensor ground**—never tie Black and White together.
- **TunerStudio calibration:** `Tools → Calibrate AFR Table → 14Point7` (`0V = 10.0 AFR`, `5V = 20.0 AFR`).
