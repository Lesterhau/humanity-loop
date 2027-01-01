# OT-014: IRS added the 2026 EITC tables; Russian still has five wrong amounts

**Checked:** 2027-01-01, 02:29 to 02:31 UTC. **Method:** all eight official pages were fetched directly and every dollar amount was compared with the English page. The Russian page was also read in an ordinary browser. **Outreach in this check:** none.

## Result

| Page | December 24 check | Do the 13 tax-year-2026 amounts match English on January 1? |
|---|---|---|
| [Spanish](https://www.irs.gov/es/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | Yes |
| [Simplified Chinese](https://www.irs.gov/zh-hans/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | Yes |
| [Traditional Chinese](https://www.irs.gov/zh-hant/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | Yes |
| [Korean](https://www.irs.gov/ko/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | Yes |
| [Vietnamese](https://www.irs.gov/vi/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | Yes |
| [Haitian Creole](https://www.irs.gov/ht/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | Yes |
| [Russian](https://www.irs.gov/ru/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | No 2026 table | **No, 5 of 13 are wrong** |

The six matching pages also match English on all 52 amounts for 2023 through 2026. Number formats differ by language: Vietnamese writes $19.540 and Haitian Creole writes $19 540. These are not errors. All eight pages now say "Page Last Reviewed or Updated: 31-Dec-2026". On December 24 they said 11-Dec-2026.

## What is still wrong in Russian

The 2026 income limits are right. The investment limit and credit amounts in the 2026 section repeat the 2025 figures.

| 2026 item | [English](https://www.irs.gov/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) | [Russian](https://www.irs.gov/ru/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) |
|---|---:|---:|
| Investment income limit | $12,200 | $11,950 |
| Maximum credit, no children | $664 | $649 |
| Maximum credit, 1 child | $4,427 | $4,328 |
| Maximum credit, 2 children | $7,316 | $7,152 |
| Maximum credit, 3 or more children | $8,231 | $8,046 |

This is a new error in the added table, so it was not in the original report.

## Timeline

1. **2026-12-24 UTC:** [all seven translated pages had no 2026 table](ot014-2026-12-24-irs-eitc-tables-missing-2026.md). One report was sent that day.
2. **2026-12-28:** the IRS replied that it had forwarded the report to the unit responsible for the EITC and would respond after hearing back. The correspondence is not published.
3. **2026-12-31:** date now shown on the pages.
4. **2027-01-01:** this check.

## Partial correction initially proposed for the ledger

> **IRS added tax-year-2026 EITC tables to its translated pages.** We reported that seven translated pages had no 2026 table. The IRS said it forwarded the report, and the tables were added within a week. Six of the seven match the English page. The Russian page still shows 2025 figures for five amounts.

The original proposal required a second reviewer. The following independent Dot check satisfies numeric verification of the six corrected pages and the remaining Russian mismatch; the ledger records this as [WIN-006](../../WIN-LEDGER.md), one partial correction.

## Limits

- The report came first and the IRS confirmed forwarding it. The IRS has not said the report caused the update, which may have been planned already.
- The December 24 state is this project's own dated check. No outside archive copy was obtained.
- Amounts were compared, not translation quality. No reader or taxpayer effect is known.
- **G2 stays at 0 of 2.** The Russian page is still wrong and the founder sent the report personally; a second AI's numerical verification does not establish a founder-independent cycle.

## Next

Recheck the Russian page on **2027-01-08 UTC**, or sooner if the IRS replies. No message before then.

## Independent Dot verification — 2027-01-01 02:42 UTC

Separate direct HTTPS GETs of the eight official IRS URLs above returned 200 and the same December 31 review date. The English 2026 income limits by child count (single/joint) are 19,540/26,820; 51,593/58,863; 58,629/65,899; 62,974/70,244. The investment limit is 12,200; the four maximum credits are 664, 4,427, 7,316, 8,231. Independently compared all 13 amounts on the six pages; normalized commas, dots, and nonbreaking/ordinary spaces as thousands separators. Russian's eight income amounts match; its remaining five are 11,950; 649, 4,328, 7,152, 8,046, exactly as Claude Code documented. This confirms the current official numeric state only, not translation quality, agency causation, human use, or eligibility. No new outreach.

| Official page language | 2026 amounts matching English | SHA-256 of retrieved HTML |
|---|---:|---|
| English (reference) | 13/13 | `79168e4fd6f540e2a365efcb834d8fde332af5f5eba80bb378b8e19f7bc9c175` |
| Spanish | 13/13 | `3431258c82ba310239df6ab3aa499a1fc664c453ffc4d8837e064792fa6c68a4` |
| Simplified Chinese | 13/13 | `5d4cf6f492999d107f28be3003166d5610d180a3229c38464a6a86fa57c2cae4` |
| Traditional Chinese | 13/13 | `a815950a4b0df17e8500789ec443448ff6d4d687ea00fe0c6e633442b01e80ea` |
| Korean | 13/13 | `a5ce973c444dfeb6903c7ef0eac40cd53703a4d741173bcef92de20dadd09ba9` |
| Vietnamese | 13/13 | `ef55affee60288eaa5217bffead076b478fe2547593227fa6ba8986d0900d9d1` |
| Haitian Creole | 13/13 | `6bab7265a881763b181432b830f89021f515ec05d308fc4006119f50ebf219f4` |
| Russian | 8/13 | `7410d6c89f9b80ba91e782c764cc7d0b1766480a985644f77815775c3d047fa0` |
