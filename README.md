**English** · [Français](README.fr.md)

# nordic-baltic-screen-awards v0.1.0

`nb_screen_awards` joins public film and TV award and tax-incentive records from official
Nordic, Baltic and Eurimages sources (2020–2026) and checks them. Version 0.1.0.

**Author:** Sergei Bondarev · Kulturell Fredsstrategi Bondarev Nordic Lab (Helsinki, Finland · Business ID 3560780-6 · ORCID https://orcid.org/0009-0001-6912-7216)

**License:** MIT for software/code ([LICENSE](LICENSE)) and Creative Commons Attribution 4.0 International (`CC-BY-4.0`) for compiled data tables, cross-programme joins, and documentation ([LICENSE-DATA](LICENSE-DATA)).

## What it does

- Bundles three tables: a 128-row pilot of award records with company register numbers
  (`pilot_r3.csv`), 408 award rows captured from official lists (`captures_r2.csv`), and the
  40 projects that appear in two or more programmes (`joins_r2_multi.csv`).
- Validates schema, stages, currencies and company IDs: Finnish Y-tunnus (mod-11), Swedish
  organisationsnummer (Luhn), Norwegian organisasjonsnummer (mod-11), Danish CVR (mod-11);
  format checks for Estonia, Latvia, Lithuania and Iceland.
- Joins records into projects by exact normalised title (alternate titles in brackets are
  aliases; no fuzzy matching) and counts each programme once per project:
  a commitment and a payment of the same award are never added together; the same award
  printed by several co-producers counts once; explicit instalments are summed; snapshots of
  one decision count only the latest; any other set of different amounts gives a floor and a
  ceiling; currencies are never added.

## Use

Python 3.10–3.14, standard library only. No network access.

```
python3 -m nb_screen_awards validate
python3 -m nb_screen_awards stats
python3 -m nb_screen_awards clusters --min-programmes 3
python3 -m nb_screen_awards clusters --title "Fjord"
python3 -m nb_screen_awards company-lookup "Zentropa Sweden"
python3 -m nb_screen_awards check-id SE 556808-3256
python3 -m nb_screen_awards export-csv clusters --out clusters.csv
python3 -m unittest discover -s tests -t .
```

## Register coverage (126 company rows)

| | Rows | Register opened (strict) | + name variants | + award-record IDs and one held match |
|---|---|---|---|---|
| All | 126 | 104 (82.5%) | 106 | 115 |

"Register opened" means the number was read in the official company register (in round 2 by
this project, or on 18 Dec 2026 on the author's machine through EU VIES for Sweden and the
Latvian Enterprise Register open data). Numbers printed only in the funder's own award
record are counted separately. Lithuanian codes from a secondary index are typed
`secondary_index_unconfirmed_jar_http500` and are never counted as register confirmation.
Two of the 128 pilot rows name no company. See `DATA_NOTES.md`.

## Limits

- Amounts are as published. A decision is not a payment; a pan-European award goes to the
  whole co-production, not to one company.
- Several lists print no currency; the tables say where the currency is inferred.
- Iceland: award rows come only from published Icelandic Film Centre lists and the Eurimages
  list. Icelandic register numbers (Skatturinn) are withheld from the bundle, because the
  Skatturinn API terms v1.0 (27 Apr 2026) bar bulk extraction, redistribution and publication
  as a dataset. Nothing was taken from the Skatturinn API.
- Coverage is partial by design. The research reports explain which programmes publish which
  fields.
