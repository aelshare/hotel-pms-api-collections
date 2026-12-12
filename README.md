# Hotel PMS API collections

Postman collections that walk a guest stay through hotel property management system (PMS) APIs, step by step, the way a front desk would. Built by a hotel manager with 12+ years in operations (front of house to running a property) learning hotel-tech integrations.

## Mews: guest stay (demo environment)

Each request is one desk step, in the order of a phone booking. Each call hands the next one the Id it needs.

| # | Request | Mews endpoint | What it does at the desk |
|---|---|---|---|
| 1 | Hotel settings | `configuration/get` | Finds the hotel's time zone and currency before any dates or charges are sent |
| 2 | Find the rooms service | `services/getAll` | Finds the accommodation service; most later calls need its Id |
| 3 | Room types | `resourceCategories/getAll` | Lists the room types (Mews calls them resource categories) |
| 4 | Suite availability | `services/getAvailability` | Shows how many rooms are free each night |
| 5 | Rates | `rates/getAll` | Lists the rates that can be sold |
| 6 | Create guest | `customers/add` | Creates the guest profile |
| 7 | Guest types | `ageCategories/getAll` | Gets the adult and child categories Mews uses to count people |
| 8 | Book Omar | `reservations/add` | Books a suite for 2 adults, 3 nights, using the Ids from requests 2 to 7 |
| 9 | Recent bookings | `reservations/getAll/2023-06-06` | Lists confirmed bookings created in the last month |
| 10a | Tax codes | `taxations/getAll` | Finds the tax codes needed to post a charge |
| 10b | Post champagne (fails) | `orders/add` | Posts a £95 champagne to the guest's bill. Fails on the shared demo with "Invalid ServiceId": the charge went to the accommodation service, and the demo has no bar or F&B service to post to. Diagnosed, not fixed |
| 10c | Order items | `orderItems/getAll` | Lists the charges posted in a date range |

**Worth knowing about Mews:** every call is a POST, the tokens go in the body, and times are in UTC. The demo hotel is in Budapest, so in winter a night starts at 23:00 UTC the day before.

## How to run it

1. Import the `.postman_collection.json` file into Postman.
2. Create an environment with `baseUrl` = `https://api.mews-demo.com/api/connector/v1`, plus `clientToken` and `accessToken` from Mews's public demo tokens ([Mews environments page](https://docs.mews.com/connector-api/guidelines/environments)).
3. Run the requests in order. Save each Id you get back into the environment: `serviceId`, `suiteId`, `rateId`, `customerId`, `adultCategoryId`, `fnbServiceId`.

The dates are set for December 2026; change them to future dates. The demo is shared by many developers, so its data changes.

No tokens or credentials are stored in this repo.

## Data migration test
Mapping guest profiles from an old PMS export into Mews, with verification: [data-migration-mapping.md](data-migration-mapping.md)

## Tomorrow's arrivals script (Python, Mews demo)
A short script that prints tomorrow's arrivals from the Mews demo: reservation number, guest name and room category. It makes three API calls, each passing the next the Ids it needs: reservations, then guest names, then room categories. Written with Claude Code and reviewed by me. The tokens are read from environment variables and never stored in the file. Known limit: "tomorrow" is counted in UTC, while the demo hotel is in Budapest (UTC+1).

## Coming next

An Apaleo collection: offers, booking, check-in, OAuth tokens and webhooks.
