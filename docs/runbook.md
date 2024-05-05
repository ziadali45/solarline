# Runbook

## Daily checks

```bash
solarline --db solarline.db --actor boss health
solarline --db solarline.db --actor boss metrics
solarline --db solarline.db --actor boss report diary --as-of 2027-02-01
solarline --db solarline.db --actor boss report faults --as-of 2027-02-01
```

Health must report `status=ok` with schema at the latest version.
Metrics gauges are Prometheus text; scrape or snapshot them daily
and watch `solarline_open_fault_tickets` and unpaid invoice cents.
The diary lists tasks, faults, maintenance, invoices, quotes and
permits due on or before the date.

## Backup and restore

```bash
solarline --db solarline.db --actor boss backup backups/solarline-2027-02-01.db
solarline --db solarline.db --actor boss restore backups/solarline-2027-02-01.db
```

Backup and restore require the staff-manage seat once the registry
is locked. Backups are integrity-checked and owner-only. Restore
closes the live connection before swapping the file and removes WAL
sidecars, then audits the restore in the restored database.

## Upgrades

1. Take a backup.
2. Install the new version.
3. Run `solarline init` to apply append-only migrations.
4. Run `solarline health` and confirm schema is latest.
5. Rollback is restoring the pre-upgrade backup; shipped migrations
   are never edited.

## Incident notes

- `permission_denied`: the actor seat lacks the operation; check the
  staff registry role. A viewer cannot mutate, back up or restore.
- `bad_transition`: the record lifecycle does not allow that move;
  show the record to see its state.
- `export_too_large`: export refuses past the stated cap instead of
  truncating; filter by state through list pagination instead.
- Import partial failures exit 1 and name each failed row with its
  error code; good rows have landed.

## Daily operations

1. `solarline diagnose --as-of <today>` — integrity, schema,
   backlog. Any integrity failure stops the day: restore from the
   last verified backup before writing.
2. `solarline check --as-of <today>` — reconciliation. Exit 1
   names the drifting records; fix the records, never the check.
3. Audited sweeps: `overdue-invoices`, `expire`,
   `nurture-stale-leads --stale-days 14`,
   `escalate-overdue-activities`, `expire-tariff-plans` and
   `flag-components-past-life`, each with `--as-of <today>`.
   Sweeps are idempotent; a re-run reporting zero is healthy.
4. `solarline report diary` — everything due, across areas.
5. `solarline backup <path>` — owner-only copy, integrity-checked.
   Backup and restore require the staff-manage seat once the
   registry is locked; a viewer cannot restore over the live file.

## Incident notes

- Performance alert raised: check the fault book and the site's
  meter readings before dispatching; unknown performance (no issued
  estimate) never raises an alert.
- Import partial failure: the answer lists line numbers and error
  codes; correct those rows and re-import — good rows already landed
  and duplicate ids fail their own row only.
- String overvoltage refusal: the message carries cold Voc and the
  inverter limit; shorten the string or choose another inverter.
- `plan_without_periods`: activate a priced tariff period before
  activating its plan; the previous active plan is superseded only
  once the new plan can stand.
- `commitment_exceeds_model`: a savings commitment cannot promise
  more than its optimisation run modelled; re-issue the run or
  lower the commitment.
- `terminal_state`: paid or void records refuse updates; raise a
  correcting record instead of editing history.
