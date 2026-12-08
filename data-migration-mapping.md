# Data migration test: guest profiles from an old PMS into Mews

A small-scale version of the first step of any PMS migration: map each field from the old system's export to the new system's format, send the record, and verify it landed. All guest data below is made up.

Target: Mews Connector API, `customers/add` on the Mews demo environment. The rules come from the Mews [Add customer](https://docs.mews.com/connector-api/operations/customers#add-customer) documentation.

## How each field is handled

Every field gets one of five rules:

| Rule | Meaning | Example |
|---|---|---|
| Copy | Same format in both systems | Email |
| Reformat | Same information, different layout | `14/03/1988` → `1988-03-14` |
| Translate | The old system's word becomes the new system's code | `Mrs` → `Misses`, `UK` → `GB` |
| Split | One old field becomes two new ones | Preferences → `Notes` + `DietaryRequirements` |
| Don't send | The new system creates its own value | Old profile Id → kept in a cross-reference list |

## Worked example: Sara Haddad

| Old field | Old value | Mews field | New value | Rule |
|---|---|---|---|---|
| LAST_NAME | HADDAD | `LastName` | `Haddad` | Reformat (capitals fixed) |
| FIRST_NAME | Sara | `FirstName` | `Sara` | Copy |
| TITLE | Mrs | `Title` | `Misses` | Translate (Mews accepts only `Mister`, `Miss`, `Misses`) |
| NATIONALITY | British | `NationalityCode` | `GB` | Translate (ISO 3166-1 two-letter code) |
| LANGUAGE | E | `PreferredLanguageCode` | `en-GB` | Translate (language-culture code) |
| DOB | 14/03/1988 | `BirthDate` | `1988-03-14` | Reformat (ISO 8601) |
| EMAIL | sara.haddad@example.com | `Email` | same | Copy |
| PHONE | 07700 900461 | `Phone` | `+447700900461` | Reformat (international format, leading 0 dropped) |
| ADDRESS1, CITY, POSTCODE | 12 Elm Row, Edinburgh, EH7 4AA | `Address.Line1`, `Address.City`, `Address.PostalCode` | same | Copy (nested inside `Address`) |
| COUNTRY | UK | `Address.CountryCode` | `GB` | Translate (the ISO code is GB, not UK) |
| VIP | V2 | `Classifications` | `["VeryImportant"]` | Translate (Mews has no "VIP" value; the level mapping is a hotel decision) |
| PREFERENCES | Feather-free pillows; Halal | `Notes` + `DietaryRequirements` | `Feather-free pillows` + `Halal` | Split |
| MKT_OPTIN | Y | `Options` | `["SendMarketingEmails"]` | Translate |
| PROFILE_ID | 884213 | none | none | Don't send; keep in the cross-reference list |

## Test migration: James O'Brien

| Old field | Old value | Mews field | New value | Rule |
|---|---|---|---|---|
| LAST_NAME | O'BRIEN | `LastName` | `O'Brien` | Reformat |
| FIRST_NAME | James | `FirstName` | `James` | Copy |
| TITLE | Mr | `Title` | `Mister` | Translate |
| NATIONALITY | Irish | `NationalityCode` | `IE` | Translate |
| LANGUAGE | E | `PreferredLanguageCode` | `en-IE` | Translate |
| DOB | 02/11/1975 | `BirthDate` | `1975-11-02` | Reformat |
| EMAIL | james.obrien@example.com | `Email` | unique test address | Copy (made unique for the shared demo) |
| PHONE | 085 555 0142 | `Phone` | `+353855550142` | Reformat |
| ADDRESS1, CITY, POSTCODE | 4 Harbour Road, Cork, T12 X5R2 | `Address.Line1`, `Address.City`, `Address.PostalCode` | same | Copy |
| COUNTRY | IRL | `Address.CountryCode` | `IE` | Translate (three-letter code to two-letter) |
| VIP, PREFERENCES | none | not sent | none | Empty fields are left out |
| MKT_OPTIN | N | not sent | none | No consent, so no `SendMarketingEmails` option |

## What happened when it was sent

1. **First send: 400 "Invalid JSON".** The outer closing `}` was missing, so Mews couldn't read the request at all. A 400 that says "Invalid JSON" means the shape is broken; a 400 that names a field means a value is wrong.
2. **Fixed and resent: 200 OK.** Mews created the customer and returned its new Id.
3. **Verified in the new system** with `customers/getAll`, filtered by email: exactly one customer, as expected.

## Cross-reference list

| Old system | Guest | New Mews Id |
|---|---|---|
| test record | James O'Brien | `be24fd7e-8f78-4e5c-82a0-b51a003efb30` |

## What a real migration adds

- A **lookup list built once** (country names to ISO codes, old VIP levels to Mews classifications), applied to every record with a formula rather than by hand.
- **Decisions signed off by the hotel** where there is no one-to-one match, such as VIP levels.
- **Counts checked on both sides**: the number of profiles exported must equal the number created plus the number rejected, each rejection with its reason.
- **Duplicates handled first**: Mews matches on email, and `OverwriteExisting: false` refuses a second profile with the same address.
