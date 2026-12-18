# Data notes (v0.1.0, 18 Dec 2026)

## Tables
- `pilot_r3.csv`: round-2 pilot table (`03_PILOT_VERIFIED_PRODUCTIONS_AND_PARTNERS_r2.csv`)
  plus four r3 columns: `r3_local_registry_id`, `r3_registry_status`,
  `r3_registry_provenance`, `r3_checksum`. Round-2 columns are unchanged, except that
  Icelandic register numbers are replaced by `WITHHELD_IS_SKATTURINN_TERMS` (26 fields).
- `captures_r2.csv`: `04_R2_CAPTURED_AWARD_ROWS.csv`, unchanged.
- `joins_r2_multi.csv`: the 40 rows of `work_r2/joins_r2.csv` with two or more programmes.
  The joiner reproduces the same 40 programme sets from the two tables above.
- `register_coverage_r3.csv`: coverage counts by country.

## r3 register status
- `PRIMARY_REGISTER_R2` (92): number read in the official register in round 2.
- `PRIMARY_REGISTER_MAC_2026_12_18` (12 rows, 9 companies): Swedish numbers reported by the
  author from macOS verification host's live EU VIES check on 18 Dec 2026, Luhn PASS, name matches the
  award record. Not re-opened in this build (the build machine has no internet).
- `PRIMARY_REGISTER_MAC_NAME_VARIANT` (2 rows): Vaja Filmproduktion AB; the register name
  reported is "Vaja filmproductions AB". Luhn PASS. Counted only in the "name variants" total.
- `FIRST_PARTY_AWARD_RECORD` (8): number printed in the funder's own award record (3 SE, 5 LT).
- `HELD_NAME_MISMATCH` (1): COMP-P08, "LOCOMOTIVE PRODUCTIONS" on the award record; the
  number reported (40003442349) belongs to SIA "Studija Lokomotīve". Format PASS. Not counted
  as register confirmation until the award record and the register name are linked.
- `secondary_index_unconfirmed_jar_http500` (7 rows, 6 companies): Lithuanian codes from a
  secondary JAR index; the official JAR API returned HTTP 500 on 18 Dec 2026.
- `NONE` (4), `NO_COMPANY_ROW` (2).

Cinenic Film AB and Cinenic Films AB (two spellings in two award records) were reported with
one number, 556808-3256.
