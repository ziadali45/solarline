# Runbook

## Daily checks

```bash
solarline --db solarline.db --actor boss health
solarline --db solarline.db --actor boss report diary --as-of 2027-02-01
solarline --db solarline.db --actor boss report faults --as-of 2027-02-01
```

Health must report `status=ok` with schema at the latest version.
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
