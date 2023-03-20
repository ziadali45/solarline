# Solarline guide

Every command in this guide is executed by the test suite against a
fresh database, so the examples cannot drift from the CLI.

## 1. Initialise and register the first admin

```bash
solarline --db $DB --actor boss init
solarline --db $DB --actor boss staff create boss --full-name "Boss" --role admin --email boss@example.com
```

Registering the first staff member locks the registry; the first
member must be an admin.

## 2. Customer and site

```bash
solarline --db $DB --actor boss customer create acme --name Acme --kind commercial --email ops@acme.example --credit-limit-cents 50000.00
solarline --db $DB --actor boss customer transition acme --to active
solarline --db $DB --actor boss site create site1 --customer-id acme --address "1 Solar Way" --latitude-microdeg 30044000 --longitude-microdeg 31235700 --mounting roof --usable-area-m2 400 --grid-region north
```

Money is decimal at the boundary and integer cents inside:
`50000.00` is stored as 5000000 cents. Fractional cents are refused.

## 3. Survey and yield estimate

```bash
solarline --db $DB --actor boss survey create sv1 --site-id site1 --surveyor-id boss --surveyed-on 2026-12-20 --roof-pitch-deg 30 --azimuth-deg 180 --shading-loss-bp 1000 --structure sound
solarline --db $DB --actor boss yield_estimate create ye1 --site-id site1 --survey-id sv1 --capacity-w 10000 --specific-yield-wh-per-w 1500 --system-loss-bp 1400 --annual-yield-wh 11610000 --confidence-bp 9000
solarline --db $DB --actor boss yield_estimate transition ye1 --to issued
```

## 4. Equipment and quote

```bash
solarline --db $DB --actor boss panel_model create p550 --manufacturer Helios --model-code H-550 --watt-peak 550 --area-cm2 22700 --efficiency-bp 2130 --voc-mv 49800 --isc-ma 13900 --unit-price-cents 120.00 --warranty-years 25
solarline --db $DB --actor boss quote create q1 --customer-id acme --site-id site1 --capacity-w 10000 --subtotal-cents 10000.00 --discount-bp 1000 --tax-bp 2000 --total-cents 10800.00 --valid-until 2027-01-31 --finance cash
solarline --db $DB --actor boss quote transition q1 --to sent
solarline --db $DB --actor boss quote transition q1 --to accepted
```

## 5. Permit, grid and project

```bash
solarline --db $DB --actor boss permit create pm1 --site-id site1 --kind building --authority "City Council" --fee-cents 250.00
solarline --db $DB --actor boss grid_connection create gc1 --site-id site1 --network-operator GridCo --export-limit-w 8000 --connection-type three_phase --connection-fee-cents 900.00
solarline --db $DB --actor boss project create pr1 --site-id site1 --manager-id boss --capacity-w 10000 --planned-start 2027-02-01 --planned-finish 2027-02-12 --budget-cents 9000.00 --progress-bp 0
```

## 6. Reports, diary and search

```bash
solarline --db $DB --actor boss report pipeline
solarline --db $DB --actor boss report diary --as-of 2027-02-01
solarline --db $DB --actor boss search Acme
solarline --db $DB --actor boss --json report quote-conversion
```

## 7. Audit and health

```bash
solarline --db $DB --actor boss audit --entity customer
solarline --db $DB --actor boss health
```
