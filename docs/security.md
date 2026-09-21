# Security

## Actor model

The `--actor` name is attribution, not authentication. Solarline is
designed for a trusted host where the operating-system account is the
authentication boundary; every mutation records the claimed actor in
the audit trail. Do not expose the CLI to untrusted callers.

While the staff registry is empty the tool is in single-operator
mode and every seat is open. Registering the first staff member, who
must be an admin, locks the registry permanently. Seats then gate
creates, updates, transitions, reads, backup and restore. A viewer
seat is read-only and cannot restore over the live database.

Write seats create records; manage seats approve lifecycle moves.
Commercial staff create leads but qualification, conversion and
tariff activation need the commercial-manage seat, mirroring the
engineering split where issuing an optimisation run needs
engineering-manage. Sweeps carry the same seat as the workflow
they automate, so a viewer cannot expire plans or escalate work.

## Threat model (STRIDE per boundary)

- **CLI boundary.** Spoofing: actor names are claimed, mitigated by
  host trust and audit. Tampering: input is parsed at the boundary
  with typed refusals; SQL values are always bound and identifiers
  pass closed allowlists. Repudiation: audit rows land in the same
  transaction as the mutation. Information disclosure: reads require
  the read seat once locked. Denial of service: list and export caps
  refuse rather than truncate. Elevation: seat checks run before
  every mutation, including backup and restore.
- **Database file.** Tampering and disclosure are mitigated by
  owner-only permissions (0600) and integrity-checked backups.
  Restore refuses corrupt sources and same-file swaps.
- **Import files.** Rows are validated through the same engine path
  with a savepoint per row; failures are reported, never skipped
  silently.
- **Environment.** Secrets come from the environment
  (`SOLARLINE_SENTRY_DSN`) or from HashiCorp Vault when
  `SOLARLINE_VAULT_ADDR` is configured; a configured but unreachable
  Vault is a typed refusal, never a silent fallback. No secret is
  stored in the database, written to logs, or committed; `.env`
  files are gitignored and a guard test pins the tracked tree.

## Secret handling and rotation

The only secret is the optional Sentry DSN, resolved from the
environment or from Vault (`solarline/secrets.py`). Rotate it by
issuing a new DSN in Sentry, updating the environment or the Vault
KV entry where Solarline runs, restarting the process, and revoking
the old DSN. There is no
fallback secret and no silent degradation: without a DSN, error
tracking is simply off and structured logs remain.

## Residual risks

- A caller with host access can claim any actor name; the audit
  trail shows the claim, not proof of identity.
- SQLite file access bypasses seat checks; protect the file with
  operating-system permissions and encrypted backups at rest.

## Seat enforcement points

Authorization is checked in the engine for create, update and
transition, in services for cross-record operations, and for reads
once the registry locks. Backup and restore require the
staff-manage seat of the destination registry; restore checks the
seat before closing the live connection or swapping any file, and
refuses corrupt sources and the live database itself. The first
staff member must be an admin; registration then locks permanently
and an empty registry is single-operator mode, documented as such.

## Data protection

Database and backup files are owner-only (0600). SQL uses bound
parameters everywhere; identifiers are closed-shape or catalog
names; LIKE wildcards in caller text are escaped so search matches
literally. Secrets come from the environment only and are never
stored in the database or logs. Structured logs go to stderr so
stdout JSON stays machine-readable.
The container image runs as the unprivileged `solarline` system
user, never root; the database volume is owned by that user.
