# Command reference

Generated from the entity catalog by `tools/command_reference.py`.

Global options: `--db PATH`, `--actor NAME`, `--json`.

System commands: `init`, `health`, `healthcheck`, `metrics`, `audit`, `report <name>`,
`search <text>`, `backup <path>`, `restore <path>`,
`export <entity> <path>`, `import <entity> <path>`.

Reports: pipeline, quote-conversion, capacity, performance, faults, warranties, stock, invoices, diary, ageing, export, maintenance, assets, contracts, procurement, safety, crews, projects, billing, metering, quotes, maintenance-due, fault-age, suppliers, contract-expiry, training, incidents, alerts, documents, tasks, permits, customers, staff, catalog, surveys, grid, returns, rma-logistics, claim-decisions, dispatch, portal, fieldops, dataops, crm-pipeline, lead-funnel, campaigns, sales-activities, components, asset-transfers, retirements, valuations, tariffs, optimisation, commitments, communities, allocations, charging, roaming, land, easements, bonds, insurance, claims, firmware, security, workforce, fleet, calibration, quality, environment, eol, audit, drone, obsolescence, access, water, flexibility, repowering, protection, gridcode, roofing, fire, trading, carbon, care, fleetops, warehouse, design, storm, academy, legal, treasury, logistics, telemetryops, engagement, mounting, inverterops, ecology, billingops, landops, gridops, panelops, safetyops, commercialops, batteryops, evops, waterops, assetops, thermalops, trackerops, cableops, earthingops, lightningops, floodops, seismicops, windops, hailops, cleaningops, vegetationops, imageryops, scadaops, settlementops, exportops, capacityops, reserveops, ancillaryops, offsetops, recyclingops, decommissioningops, retrofitops, microgridops, snowops, corrosionops, pestops, harmonicsops, insulationops, connectorops, switchgearops, transformerops, relayops, commsops, sensorops, ivcurveops, degradationops, securityops, fencingops, erosionops, ventilationops, generatorops, lockoutops, snaggingops, privacyops, customsops, stocktakeops, liaisonops, wasteops, competencyops, archiveops, leaseops, drainageops, accessops, heritageops, noiseops, glareops.

## Service commands

Workflow commands beyond entity actions:

- `accept-ancillary-revenue-settlement`
- `accept-availability-capacity-claim`
- `accept-backtracking-review`
- `accept-ballast`
- `accept-cable-ageing-review`
- `accept-cable-route-survey`
- `accept-capacitor-bank`
- `accept-capacity-factor-review`
- `accept-cleaning-contract-review`
- `accept-cleaning-water-account`
- `accept-consent-condition-review`
- `accept-contingency-reserve-fund`
- `accept-corrosion-rate-review`
- `accept-deemed-generation-estimate`
- `accept-degradation-rate-review`
- `accept-drawing-register-review`
- `accept-embodied-carbon`
- `accept-end-of-life-provision`
- `accept-event-record-review`
- `accept-flicker-assessment`
- `accept-flood-plan-review`
- `accept-frequency-response`
- `accept-ground-cover-assessment`
- `accept-ground-cover-sowing`
- `accept-hail-protection-review`
- `accept-health-test`
- `accept-heat-derating-review`
- `accept-import-declaration-record`
- `accept-insurance-reserve-estimate`
- `accept-inverter-loading-balance`
- `accept-isolation-verification`
- `accept-land-restoration-survey`
- `accept-lease-obligation-review`
- `accept-lightning-risk-review`
- `accept-net-zero-ledger-entry`
- `accept-network-latency-review`
- `accept-offset-project-diligence`
- `accept-panel-defect-classification`
- `accept-potential-induced-review`
- `accept-power-quality-report`
- `accept-punch-item-review`
- `accept-quote`
- `accept-racking-seismic-review`
- `accept-recycling-contractor-audit`
- `accept-renewal`
- `accept-retention-review-record`
- `accept-retrofit-yield-uplift-review`
- `accept-room-temperature-review`
- `accept-snag-list-record`
- `accept-snow-load-review-record`
- `accept-stored-energy-review`
- `accept-string-balance`
- `accept-tariff-classification-review`
- `accept-telemetry-gap`
- `accept-uplift-review`
- `accept-variance-review-record`
- `accept-voltage-dip`
- `accept-winding-temperature-review`
- `accept-winter-yield-review`
- `acknowledge-claim`
- `acknowledge-curtailment-capacity-notice`
- `acknowledge-curtailment-instruction-log`
- `acknowledge-outage`
- `action-obsolescence-notice`
- `activate-alarm-threshold`
- `activate-ancillary-contract`
- `activate-bank-mandate`
- `activate-bond`
- `activate-charge-point`
- `activate-charging-tariff`
- `activate-community`
- `activate-credit-facility`
- `activate-data-logger`
- `activate-direct-debit`
- `activate-export-limit`
- `activate-framework`
- `activate-grazing`
- `activate-lease`
- `activate-load-management`
- `activate-plan`
- `activate-policy`
- `activate-ppa`
- `activate-scada-point`
- `activate-tracker-drive`
- `admit-member`
- `agree-insurance-valuation`
- `agree-price-review`
- `agree-rent-review`
- `agree-roaming-settlement`
- `allocate-period`
- `apply-endorsement`
- `apply-inertia-emulation-setting`
- `apply-late-charge`
- `apply-protection-setting`
- `apply-rent-review`
- `apply-sla-credit`
- `apply-tariff-rate-application`
- `approve-augmentation`
- `approve-connection-agreement-renewal`
- `approve-curtailment-compensation-claim`
- `approve-decommissioning`
- `approve-design-review`
- `approve-drainage-plan`
- `approve-earthing-design`
- `approve-expense`
- `approve-flight-permission-grant`
- `approve-freight-invoice`
- `approve-grid-disconnection-certificate`
- `approve-last-time-buy`
- `approve-lifting-plan`
- `approve-payment-run`
- `approve-refund`
- `approve-release`
- `approve-rma`
- `approve-roof-load`
- `approve-route-survey`
- `approve-runaway-plan`
- `approve-scada-access-review`
- `approve-subcontractor`
- `approve-switching-order`
- `approve-timesheet`
- `approve-vehicle-replacement`
- `approve-vendor-risk`
- `approve-write-off`
- `assess-performance`
- `authorise-alarm-threshold-tuning`
- `bill-session`
- `book-delivery`
- `book-shipment`
- `build-quote`
- `certify-asbestos-sheet-clearance`
- `certify-availability-payment-calculation`
- `certify-diesel-displacement-account`
- `certify-erosion-control-works`
- `certify-grid-compliance-certificate`
- `check-string`
- `checkout-tool`
- `clear-customs-entry`
- `clear-storm-damage`
- `close-audit-finding`
- `close-connector-inspection`
- `close-consultation`
- `close-derating-event`
- `close-escalation`
- `close-fence-inspection`
- `close-fire-break`
- `close-hotspot-scan`
- `close-incident`
- `close-membrane-inspection`
- `close-permit-audit`
- `close-safety-drill`
- `close-site-handover-inspection`
- `close-soiling-measurement`
- `close-spares-audit`
- `close-thermal-check`
- `close-track-inspection`
- `close-vehicle-service`
- `commission-inverter-upgrade`
- `commission-tracker-controller-retrofit`
- `commit-saving`
- `complete-access-review`
- `complete-activity`
- `complete-aluminium-frame-recovery`
- `complete-anchor-retorque`
- `complete-anode-replacement-record`
- `complete-apprenticeship`
- `complete-array-mowing-round`
- `complete-audit-programme`
- `complete-authorisation-renewal-record`
- `complete-aviation-glare-notice`
- `complete-bifacial-panel-retrofit`
- `complete-biodiversity`
- `complete-biodiversity-offset-plan`
- `complete-bird-deterrent-install`
- `complete-bonded-warehouse-record`
- `complete-breach-drill-record`
- `complete-cable-replacement`
- `complete-campaign`
- `complete-capacity-upgrade-plan`
- `complete-clamp-replacement`
- `complete-cleaning`
- `complete-comms-cabinet-service`
- `complete-community-meeting-record`
- `complete-complaint-handling-record`
- `complete-connector-replacement-batch`
- `complete-cracked-module-swap`
- `complete-culvert-clearance`
- `complete-cycle-count-record`
- `complete-data-logger-service`
- `complete-data-subject-request`
- `complete-decommissioning`
- `complete-decommissioning-waste-plan`
- `complete-defect-closure-batch`
- `complete-drone-survey-flight`
- `complete-earth-grid-extension`
- `complete-filter-change-record`
- `complete-filter-tuning-record`
- `complete-finds-processing-record`
- `complete-gate-maintenance-record`
- `complete-gate-motor-service`
- `complete-generator-service-visit`
- `complete-grid-support-dispatch`
- `complete-gully-repair-batch`
- `complete-handover-walk-record`
- `complete-hasp-replacement-batch`
- `complete-hazardous-consignment-record`
- `complete-hedgerow-trimming`
- `complete-induction-completion-record`
- `complete-joint-replacement-record`
- `complete-land-restoration-check`
- `complete-licence-check`
- `complete-load-bank-run-record`
- `complete-mechanism-service-visit`
- `complete-mesh-repair-batch`
- `complete-module-ageing-sample`
- `complete-module-dismantling-batch`
- `complete-module-flash-test-batch`
- `complete-neighbour-notice-record`
- `complete-night-noise-monitoring`
- `complete-noise-complaint-investigation`
- `complete-panel-recycling-batch`
- `complete-patrol-round-record`
- `complete-post-replacement-record`
- `complete-receptor-complaint-review`
- `complete-refresher-training-batch`
- `complete-relay-firmware-update`
- `complete-replacement-programme`
- `complete-reserve-replacement-schedule`
- `complete-retention-disposal-record`
- `complete-retirement`
- `complete-retrieval-audit-record`
- `complete-robot-cleaner-service`
- `complete-rodent-control-visit`
- `complete-rust-treatment-batch`
- `complete-scada-alarm-triage`
- `complete-screening-planting-round`
- `complete-session`
- `complete-silt-trap-service`
- `complete-snow-clearing-round`
- `complete-soiling-sensor-cleaning`
- `complete-spill-response-drill`
- `complete-stakeholder-visit-record`
- `complete-stock-adjustment-record`
- `complete-surge-replacement`
- `complete-switchgear-cleaning-record`
- `complete-tap-changer-service`
- `complete-tool-calibration`
- `complete-topsoil-restoration-record`
- `complete-track-repair-record`
- `complete-tracker-battery-swap`
- `complete-transfer`
- `complete-wash-cycle`
- `complete-watching-brief-record`
- `complete-water-sampling-round`
- `complete-winter-gritting-round`
- `comply-curtailment`
- `confirm-array-disconnection-record`
- `confirm-carbon-offset-purchase`
- `confirm-crew-reserve-roster`
- `confirm-grid-capacity-reservation`
- `confirm-guarantee-origin-transfer`
- `confirm-imagery-archive-transfer`
- `confirm-payment-run-authorisation`
- `confirm-renewable-certificate-sale`
- `confirm-sheep-grazing-rotation`
- `confirm-wildflower`
- `consign-battery-recycling-shipment`
- `convert-lead`
- `deliver-frequency-response-delivery`
- `deliver-orthomosaic-delivery`
- `deliver-peak-capacity-dispatch`
- `deliver-thermography`
- `deploy-fast-frequency-reserve`
- `disburse-benefit-fund`
- `dispatch-drone-battery-rotation`
- `dispatch-inverter-control-command`
- `dispatch-microgrid-dispatch-schedule`
- `dispatch-reactive-power-dispatch`
- `energise-battery-storage-retrofit`
- `enter-confined-space`
- `eradicate-invasive-species-treatment`
- `escalate-overdue-activities`
- `establish-hedgerow`
- `execute-dispatch`
- `expire`
- `expire-certificates`
- `expire-charging-tariffs`
- `expire-portal-access`
- `expire-tariff-plans`
- `expire-training`
- `extract-mounting-post-extraction`
- `fault-charge-point`
- `fill-pond`
- `flag-components-past-life`
- `flag-overdue-biodiversity`
- `flag-stale-sessions`
- `fly-drone`
- `generate-export`
- `grade-panel-reuse-grading`
- `grant-watercourse-consent`
- `hold-battery-reserve-hold`
- `inspect-bat-box`
- `inspect-lightning-protection`
- `inspect-mounting-rail`
- `inspect-silt-control`
- `install-optimizer-retrofit-batch`
- `investigate-export-limit-breach-review`
- `issue-arc-flash-study`
- `issue-avoided-statement`
- `issue-cable-schedule`
- `issue-carbon-credit-issuance`
- `issue-coordination-study`
- `issue-fire-assessment`
- `issue-flood-assessment`
- `issue-goods`
- `issue-guarantee-of-origin`
- `issue-habitat-survey`
- `issue-harmonic-assessment`
- `issue-ppa-invoice-run`
- `issue-repowering-assessment`
- `issue-roof-survey`
- `issue-run`
- `issue-service-credit`
- `issue-snow-assessment`
- `issue-spare-forecast`
- `issue-structural`
- `issue-valuation`
- `make-supersession-effective`
- `mark-location-full`
- `measure-commitment`
- `measure-network-latency-probe`
- `move-abnormal-load`
- `nurture-stale-leads`
- `open-access-track`
- `open-vegetation-action`
- `overdue-invoices`
- `overdue-member-bills`
- `pass-air-terminal-audit`
- `pass-antenna-alignment-check`
- `pass-barbed-wire-check`
- `pass-battery-trip-test`
- `pass-black-start-drill`
- `pass-bonding-audit`
- `pass-breaker-timing-test`
- `pass-bridge-inspection-record`
- `pass-buchholz-relay-test`
- `pass-bund-inspection`
- `pass-busbar-inspection-record`
- `pass-bypass-diode-test`
- `pass-cable-gnaw-inspection`
- `pass-capacitor-bank-check`
- `pass-competency`
- `pass-connector-torque-check`
- `pass-crimp-quality-check`
- `pass-dc-isolator`
- `pass-earth-resistance-test`
- `pass-export-capacity-test`
- `pass-fence-line-inspection`
- `pass-fibre-loss-test`
- `pass-flood-defence-check`
- `pass-fuel-tank-inspection`
- `pass-galvanising-audit`
- `pass-generator-start-test`
- `pass-ice-dam-inspection`
- `pass-image-georeferencing-run`
- `pass-insulation-resistance-test`
- `pass-insulation-test`
- `pass-intruder-alarm-test`
- `pass-islanding-test-record`
- `pass-iv-curve-trace`
- `pass-junction-box-inspection`
- `pass-louvre-inspection-record`
- `pass-post-event-inspection`
- `pass-pyranometer-calibration`
- `pass-ramp-rate-assessment`
- `pass-relay-injection-test`
- `pass-retrofit-commissioning-test`
- `pass-rtu-polling-audit`
- `pass-sediment-fence-check`
- `pass-sheath-integrity-check`
- `pass-tracer-calibration-record`
- `pass-tracker-angle-audit`
- `pass-tracker-stow-test`
- `pass-tree-canopy-assessment`
- `pass-vehicle-inspection`
- `pass-wind-uplift`
- `pay-claim`
- `pay-member-bill`
- `pay-timesheet`
- `pick-pallet`
- `post-fuel-log`
- `process-module-recycling-batch`
- `process-recycling-batch`
- `propose-rent-review`
- `protect-limitation`
- `publish-data-completeness-report`
- `publish-release`
- `qualify-lead`
- `raise-fault`
- `receive-goods`
- `receive-waste-note`
- `reconcile-community-load-metering`
- `reconcile-cycle-count`
- `reconcile-settlement-reconciliation`
- `record-camera-calibration-record`
- `record-campaign-spend`
- `record-export-meter-reading`
- `record-herbicide-application-record`
- `record-laydown-use`
- `record-modules-replaced`
- `recover-buried-cable-recovery`
- `register-easement`
- `register-metering-point`
- `reimburse-expense`
- `reinforce-roof-rail-reinforcement`
- `release-bond`
- `release-credit-note-issuance`
- `release-decommissioning-bond-release`
- `renew-calibration`
- `renew-certification`
- `replace-component`
- `replace-surge-device`
- `report-abstraction`
- `report-glare`
- `report-lab-test`
- `report-noise`
- `report-power-quality`
- `report-runoff-sample`
- `report-satisfaction`
- `report-water-quality`
- `resolve-complaint`
- `resolve-defect`
- `resolve-session-dispute`
- `respond-to-objection`
- `restore-charge-point`
- `retire-offset`
- `retire-offset-retirement-certificate`
- `return-tool`
- `return-vehicle`
- `reverse-payment`
- `review-abstraction-meter-reading`
- `review-access-audit-record`
- `review-acoustic-survey-record`
- `review-aerial-shading-capture`
- `review-battery-cycles`
- `review-bin-location-audit`
- `review-capacity-shortfall-notice`
- `review-charger-uptime`
- `review-competency-assessment-record`
- `review-consent-record-audit`
- `review-contact-resistance-survey`
- `review-erosion-survey-record`
- `review-exclusion-zone-audit`
- `review-foundation-movement-survey`
- `review-frequency-response-event`
- `review-glint-assessment-record`
- `review-hail-assessment`
- `review-handover-pack-audit`
- `review-harmonic-survey`
- `review-heritage-condition-survey`
- `review-imbalance-charge-review`
- `review-inverter-hum-audit`
- `review-lockout-audit-record`
- `review-mating-audit-record`
- `review-nesting-survey`
- `review-obligation`
- `review-offset-shortfall-notice`
- `review-oil-analysis-record`
- `review-packaging-waste-record`
- `review-partial-discharge-survey`
- `review-permit-holder-audit`
- `review-radio-survey-record`
- `review-security-lighting-audit`
- `review-setting-audit-record`
- `review-signage-audit-record`
- `review-silicon-recovery-trial`
- `review-strike-counter-reading`
- `review-string-current-comparison`
- `review-tag-mapping-review`
- `review-tank-level`
- `review-temperature-sensor-audit`
- `review-thermal-scan`
- `review-vegetation-shading-survey`
- `review-waste-transfer-audit`
- `review-wayfinding-sign-audit`
- `review-wayleave-audit-record`
- `review-wind-damage-survey`
- `rewire-dc-combiner-rewiring`
- `schedule-visits`
- `seal-penetrations`
- `send-imagery`
- `send-neighbour-notification`
- `send-outage-notification-dispatch`
- `serve-break`
- `serve-legal-notice`
- `settle-assessment`
- `settle-balancing-action`
- `settle-dispute`
- `settle-duty-payment-record`
- `settle-fx-hedge`
- `settle-imbalance`
- `settle-material-recovery`
- `settle-metered-generation-settlement`
- `settle-output-warranty-claim`
- `settle-period`
- `settle-rent-review-record`
- `ship-rma`
- `sign-settlement`
- `start-campaign`
- `submit-ancillary-service-offer`
- `submit-capacity-bid`
- `submit-flexibility-offer`
- `submit-rebate-claim`
- `submit-reserve-capacity-bid`
- `submit-tender-bid`
- `submit-timesheet`
- `supply-reactive-power-support`
- `synchronise-grid-resynchronisation-test`
- `validate-monitoring-gateway-retrofit`
- `validate-scada-time-sync-check`
- `verify-acoustic-barrier-check`
- `verify-anchorage-check`
- `verify-anemometer-check`
- `verify-anemometer-check-record`
- `verify-boundary-inspection-record`
- `verify-cable-joint-record`
- `verify-carbon-inventory`
- `verify-cctv-camera-check`
- `verify-clamp-torque`
- `verify-cleaning-water-reserve`
- `verify-coating-thickness-check`
- `verify-completion-certificate-check`
- `verify-cooling-check`
- `verify-cooling-fan-check`
- `verify-corrective-action`
- `verify-defect-annotation-batch`
- `verify-ditch-clearance`
- `verify-drainage-check`
- `verify-drainage-inspection-record`
- `verify-earthing-test`
- `verify-electrode-inspection`
- `verify-emissions-offset-audit`
- `verify-fan-replacement`
- `verify-firebreak-clearance`
- `verify-firmware-config`
- `verify-fuel-quality-check`
- `verify-genset-fuel-reserve`
- `verify-glass-integrity-check`
- `verify-glass-recovery-yield`
- `verify-hail-resistance`
- `verify-hail-sensor-check`
- `verify-hazardous-waste-manifest`
- `verify-historian-data-backfill`
- `verify-humidity-control-check`
- `verify-incident-action`
- `verify-inverter-decommissioning-record`
- `verify-inverter-spare-stock`
- `verify-inverter-upgrade-record`
- `verify-light-induced-loss-check`
- `verify-lightning-down-conductor-check`
- `verify-listed-structure-check`
- `verify-meltwater-drainage-check`
- `verify-nameplate-capacity-audit`
- `verify-obsolescence-check-record`
- `verify-origin-certificate-check`
- `verify-pest-treatment-record`
- `verify-power-factor-correction`
- `verify-power-quality-survey`
- `verify-room-airflow-check`
- `verify-scan-quality-check`
- `verify-screening-fence-check`
- `verify-sf6-pressure-check`
- `verify-soiling-recovery-check`
- `verify-spare-module-reserve`
- `verify-storm-securing`
- `verify-surge-device-check`
- `verify-tag-station-check`
- `verify-thermal-remediation`
- `verify-tracker-drive-check`
- `verify-trench-inspection`
- `verify-voltage-control-service`
- `verify-wash-water`
- `verify-water-level-sensor-check`
- `verify-yield-uplift`
- `win-opportunity`
- `withdraw-release`

## abnormal_load

States: notified, approved, moved, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| load_ref | text | yes |
| mass_kg | int | yes |
| length_m | int | yes |
| movement_on | date | yes |
| escort_ref | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## abstraction_meter_reading

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kilolitres_used | int | yes |
| kilolitres_licensed | int | yes |
| read_on | date | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## access_audit_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| accounts_checked | int | yes |
| accounts_stale | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## access_review

States: scheduled, in_progress, completed, overdue.

| Field | Kind | Required |
|---|---|---|
| system | text | yes |
| reviewer_id | ref:staff | yes |
| due_on | date | yes |
| accounts_reviewed | int | yes |
| accounts_revoked | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## access_track

States: planned, built, in_use, reinstated.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| name | text | yes |
| length_m | int | yes |
| load_rating_kg | int | yes |
| surface | enum:stone/concrete/grass_reinforced/tarmac | yes |
| inspected_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## access_track_inspection

States: scheduled, inspected, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inspected_on | date | yes |
| rut_depth_mm | int | yes |
| limit_mm | int | yes |
| verdict | enum:pass/repair/close | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## acoustic_barrier_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_checked | int | yes |
| panels_damaged | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## acoustic_survey_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| decibels_measured | int | yes |
| decibels_limit | int | yes |
| surveyed_on | date | yes |
| consultant | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## aerial_shading_capture

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| shade_images_captured | int | yes |
| shade_images_planned | int | yes |
| capture_due_on | date | yes |
| altitude_m | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## air_terminal_audit

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| terminals_checked | int | yes |
| terminals_damaged | int | yes |
| audited_on | date | yes |
| coverage_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## alarm_threshold

States: draft, active, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| metric | text | yes |
| warn_value | int | yes |
| alarm_value | int | yes |
| hysteresis | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## alarm_threshold_tuning

States: draft, authorised, applied.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| threshold_changes | int | yes |
| changes_approved | int | yes |
| tuned_on | date | yes |
| engineer_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## allocation_period

States: draft, allocated, settled, cancelled.

| Field | Kind | Required |
|---|---|---|
| community_id | ref:energy_community | yes |
| period_start | date | yes |
| period_end | date | yes |
| generated_wh | int | yes |
| allocated_wh | int | yes |
| price_cents_per_kwh | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## aluminium_frame_recovery

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| frames_recovered | int | yes |
| frames_stripped | int | yes |
| stripped_on | date | yes |
| kg_recovered | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## anchor_retorque

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| anchors_torqued | int | yes |
| anchors_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## anchorage_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| anchors_checked | int | yes |
| anchors_loose | int | yes |
| checked_on | date | yes |
| zone_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## ancillary_contract

States: draft, active, expired, terminated.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| service | enum:frequency_response/reserve/voltage_support | yes |
| capacity_w | int | yes |
| availability_cents_per_mw_month | cents | yes |
| starts_on | date | yes |
| ends_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## ancillary_revenue_settlement

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| settled_cents | cents | yes |
| invoiced_cents | cents | yes |
| settled_on | date | yes |
| statement_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## ancillary_service_offer

States: draft, submitted, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| offered_mw | int | yes |
| cap_mw | int | yes |
| offered_on | date | yes |
| offer_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## anemometer_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| reading_error_bp | int | yes |
| error_limit_bp | int | yes |
| checked_on | date | yes |
| sensor_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## anemometer_check_record

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| reading_kmh | int | yes |
| reference_kmh | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## anode_replacement_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| anodes_replaced | int | yes |
| anodes_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## antenna_alignment_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| antennas_checked | int | yes |
| antennas_misaligned | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## apprenticeship_record

States: enrolled, in_progress, completed, withdrawn.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| programme | text | yes |
| started_on | date | yes |
| hours_logged | int | yes |
| hours_required | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## arc_flash_study

States: commissioned, in_progress, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| studied_on | date | yes |
| incident_energy_cal_x100 | int | yes |
| working_distance_mm | int | yes |
| ppe_category | enum:cat1/cat2/cat3/cat4 | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## array_disconnection_record

States: planned, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| strings_isolated | int | yes |
| strings_connected | int | yes |
| isolated_on | date | yes |
| isolation_permit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## array_mowing_round

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hectares_mown | int | yes |
| hectares_planned | int | yes |
| due_on | date | yes |
| mowing_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## asbestos_sheet_clearance

States: planned, certified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sheets_removed | int | yes |
| sheets_identified | int | yes |
| cleared_on | date | yes |
| removal_contractor_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## asset_component

States: in_service, degraded, failed, replaced, removed.

| Field | Kind | Required |
|---|---|---|
| asset_id | ref:installed_asset | yes |
| kind | enum:module/inverter_board/fan/sensor/cable/mount | yes |
| serial_number | text | no |
| installed_on | date | yes |
| expected_life_days | int | yes |
| replacement_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## asset_retirement

States: proposed, approved, completed, rejected.

| Field | Kind | Required |
|---|---|---|
| asset_id | ref:installed_asset | yes |
| retired_on | date | yes |
| method | enum:recycled/resold/scrapped/returned | yes |
| residual_value_cents | cents | yes |
| disposal_cost_cents | cents | yes |
| certificate_reference | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## asset_transfer

States: planned, in_transit, completed, cancelled.

| Field | Kind | Required |
|---|---|---|
| asset_id | ref:installed_asset | yes |
| from_site_id | ref:site | yes |
| to_site_id | ref:site | yes |
| moved_on | date | yes |
| reason | enum:redeploy/repair/upgrade/decommission | yes |
| transport_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## asset_valuation

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| asset_id | ref:installed_asset | yes |
| valuer_id | ref:staff | yes |
| valued_on | date | yes |
| book_value_cents | cents | yes |
| market_value_cents | cents | yes |
| basis | enum:cost/market/insurance/impairment | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## assignment

States: booked, on_site, done, cancelled.

| Field | Kind | Required |
|---|---|---|
| project_id | ref:project | yes |
| crew_id | ref:crew | yes |
| starts_on | date | yes |
| ends_on | date | yes |
| role | enum:install/electrical/commissioning/inspection | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## audit_finding

States: open, action_agreed, closed.

| Field | Kind | Required |
|---|---|---|
| programme_id | ref:audit_programme | yes |
| severity | enum:major/minor/observation | yes |
| clause | text | yes |
| summary | text | yes |
| raised_on | date | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## audit_programme

States: planned, in_progress, completed, cancelled.

| Field | Kind | Required |
|---|---|---|
| standard | text | yes |
| year | int | yes |
| auditor | text | yes |
| planned_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## authorisation_renewal_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| renewals_done | int | yes |
| renewals_due | int | yes |
| due_on | date | yes |
| assessor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## availability_capacity_claim

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| available_bp | bp | yes |
| contracted_bp | bp | yes |
| claimed_on | date | yes |
| claim_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## availability_payment_calculation

States: draft, certified, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| availability_score_bp | bp | yes |
| availability_threshold_bp | bp | yes |
| calculated_on | date | yes |
| availability_payment_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## aviation_glare_notice

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| notices_sent | int | yes |
| notices_required | int | yes |
| due_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## avoided_emissions_statement

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| period_start | date | yes |
| generation_mwh | int | yes |
| grid_factor_kg_per_mwh | int | yes |
| avoided_kg | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## backtracking_review

States: draft, accepted, applied.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| shading_saved_bp | bp | yes |
| shading_target_bp | bp | yes |
| reviewed_on | date | yes |
| rows | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## balancing_action

States: instructed, delivered, settled, failed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| action_on | date | yes |
| direction | enum:turn_up/turn_down | yes |
| instructed_wh | int | yes |
| delivered_wh | int | yes |
| settlement_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## ballast_block

States: placed, checked, accepted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| block_ref | text | yes |
| mass_kg | int | yes |
| required_mass_kg | int | yes |
| block_count | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## bank_mandate

States: draft, active, revoked.

| Field | Kind | Required |
|---|---|---|
| bank | text | yes |
| account_ref | text | yes |
| signatory_count | int | yes |
| required_signatures | int | yes |
| review_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## barbed_wire_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| spans_checked | int | yes |
| spans_broken | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## bat_box

States: installed, inspected, occupied, removed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| box_ref | text | yes |
| height_m_x10 | int | yes |
| minimum_height_m_x10 | int | yes |
| installed_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## battery_augmentation

States: proposed, approved, installed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| added_kwh | int | yes |
| required_kwh | int | yes |
| cost_cents | cents | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## battery_cycle_record

States: recorded, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| recorded_on | date | yes |
| cycles | int | yes |
| warranty_cycles | int | yes |
| depth_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## battery_model

States: listed, preferred, discontinued, cancelled.

| Field | Kind | Required |
|---|---|---|
| manufacturer | text | yes |
| model_code | text | yes |
| capacity_wh | int | yes |
| max_discharge_w | int | yes |
| depth_of_discharge_bp | bp | yes |
| cycle_life | int | yes |
| chemistry | enum:lfp/nmc/lead_acid/sodium | yes |
| unit_price_cents | cents | yes |
| warranty_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## battery_recycling_shipment

States: packed, consigned, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cells_shipped | int | yes |
| cells_stored | int | yes |
| consigned_on | date | yes |
| route | enum:road/rail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## battery_reserve_hold

States: scheduled, held, released.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| charge_bp | bp | yes |
| reserve_floor_bp | bp | yes |
| held_on | date | yes |
| mwh_held | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## battery_storage_retrofit

States: installed, energised, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| storage_kwh_added | int | yes |
| storage_kwh_designed | int | yes |
| energised_on | date | yes |
| storage_retrofit_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## battery_thermal_check

States: scheduled, checked, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| checked_on | date | yes |
| max_temp_c | int | yes |
| limit_c | int | yes |
| verdict | enum:pass/watch/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## battery_trip_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| voltage_mv | int | yes |
| minimum_mv | int | yes |
| tested_on | date | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## bifacial_panel_retrofit

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bifacial_panels_fitted | int | yes |
| monofacial_panels_removed | int | yes |
| swapped_on | date | yes |
| rear_gain_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## bin_location_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bins_checked | int | yes |
| bins_wrong | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## biodiversity_action

States: planned, in_progress, completed, overdue.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| action_kind | enum:planting/nesting_box/pond/hedge_restoration | yes |
| due_on | date | yes |
| area_m2 | int | yes |
| completed_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## biodiversity_offset_plan

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hectares_restored | int | yes |
| hectares_required | int | yes |
| due_on | date | yes |
| restoration_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## bird_deterrent_install

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| units_installed | int | yes |
| units_planned | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## black_start_drill

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| start_seconds | int | yes |
| start_limit_seconds | int | yes |
| drilled_on | date | yes |
| genset_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## bonded_warehouse_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| pallets_stored | int | yes |
| pallets_capacity | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## bonding_audit

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bonds_checked | int | yes |
| bonds_missing | int | yes |
| audited_on | date | yes |
| coverage_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## borehole_abstraction

States: recorded, reported, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| recorded_on | date | yes |
| cubic_metres | int | yes |
| limit_m3 | int | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## boundary_inspection_record

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| markers_checked | int | yes |
| markers_missing | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## breach_drill_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| actions_done | int | yes |
| actions_required | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## breaker_timing_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| open_ms | int | yes |
| open_limit_ms | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## bridge_inspection_record

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bridges_checked | int | yes |
| bridges_failed | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## buchholz_relay_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| trips_tested | int | yes |
| trips_failed | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## bund_inspection

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bund_volume_l | int | yes |
| required_volume_l | int | yes |
| inspected_on | date | yes |
| bund_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## buried_cable_recovery

States: open, recovered, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cable_metres_recovered | int | yes |
| cable_metres_buried | int | yes |
| recovered_on | date | yes |
| copper_scrap_value_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## busbar_inspection_record

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| joints_checked | int | yes |
| joints_hot | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## bypass_diode_test

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| diodes_tested | int | yes |
| diodes_failed | int | yes |
| tested_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cable_ageing_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| ageing_bp | bp | yes |
| ageing_limit_bp | bp | yes |
| reviewed_on | date | yes |
| cable_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## cable_gnaw_inspection

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cables_checked | int | yes |
| cables_damaged | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cable_joint_record

States: recorded, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| joints_made | int | yes |
| joints_tested | int | yes |
| jointed_on | date | yes |
| jointer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## cable_replacement

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| metres_replaced | int | yes |
| metres_required | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cable_route_survey

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| length_m | int | yes |
| planned_length_m | int | yes |
| surveyed_on | date | yes |
| deviation_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## cable_schedule

States: draft, checked, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| circuit_ref | text | yes |
| length_m | int | yes |
| size_mm2_x10 | int | yes |
| voltage_drop_bp | int | yes |
| limit_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## calibration_certificate

States: issued, expired, withdrawn.

| Field | Kind | Required |
|---|---|---|
| instrument | text | yes |
| serial | text | yes |
| calibrated_on | date | yes |
| due_on | date | yes |
| lab | text | yes |
| result | enum:pass/adjust/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## camera_calibration_record

States: drafted, recorded, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| lens_drift_units | int | yes |
| lens_drift_limit | int | yes |
| calibrated_on | date | yes |
| lens_type | enum:wide/thermal/rgb | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## campaign

States: draft, running, paused, completed, cancelled.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| channel | enum:search/social/referral/event/partner | yes |
| budget_cents | cents | yes |
| spent_cents | cents | yes |
| target_leads | int | yes |
| starts_on | date | yes |
| ends_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## capacitor_bank

States: installed, tested, accepted, replaced.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bank_ref | text | yes |
| capacitance_uf | int | yes |
| minimum_uf | int | yes |
| tested_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## capacitor_bank_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cans_checked | int | yes |
| cans_failed | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## capacity_bid

States: draft, submitted, accepted, rejected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| auction_ref | text | yes |
| bid_kw | int | yes |
| available_kw | int | yes |
| price_cents_per_kw | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## capacity_factor_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| factor_bp | bp | yes |
| forecast_bp | bp | yes |
| reviewed_on | date | yes |
| revenue_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## capacity_shortfall_notice

States: issued, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| shortfall_kw | int | yes |
| tolerance_kw | int | yes |
| notified_on | date | yes |
| surcharge_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## capacity_upgrade_plan

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| added_kw | int | yes |
| planned_kw | int | yes |
| due_on | date | yes |
| upgrade_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## carbon_credit_issuance

States: draft, issued, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| credits_issued | int | yes |
| credits_verified | int | yes |
| issued_on | date | yes |
| credit_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## carbon_inventory

States: draft, verified, published.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| year | int | yes |
| scope1_kg | int | yes |
| scope2_kg | int | yes |
| scope3_kg | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## carbon_offset_purchase

States: draft, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tonnes_bought | int | yes |
| tonnes_pledged | int | yes |
| bought_on | date | yes |
| purchase_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## cctv_camera_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cameras_working | int | yes |
| cameras_total | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## certification_renewal

States: due, renewed, lapsed.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| certification | text | yes |
| expires_on | date | yes |
| renewed_on | date | yes |
| new_expires_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## charge_point

States: planned, active, faulted, retired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| code | text | yes |
| rated_w | int | yes |
| connector | enum:type2/ccs/chademo | yes |
| installed_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## charger_uptime_record

States: recorded, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| recorded_on | date | yes |
| uptime_bp | bp | yes |
| target_bp | bp | yes |
| faults | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## charging_session

States: open, completed, billed, cancelled.

| Field | Kind | Required |
|---|---|---|
| charge_point_id | ref:charge_point | yes |
| customer_id | ref:customer | yes |
| started_on | date | yes |
| energy_wh | int | yes |
| idle_minutes | int | yes |
| amount_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## charging_tariff

States: draft, active, superseded, expired.

| Field | Kind | Required |
|---|---|---|
| partner_id | ref:roaming_partner | no |
| name | text | yes |
| price_cents_per_kwh | cents | yes |
| idle_fee_cents_per_hour | cents | yes |
| valid_from | date | yes |
| valid_until | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## claim_assessment

States: draft, issued, disputed, settled, withdrawn.

| Field | Kind | Required |
|---|---|---|
| warranty_id | ref:warranty | yes |
| rma_id | ref:rma | no |
| assessor_id | ref:staff | yes |
| assessed_on | date | yes |
| decision | enum:covered/part_covered/refused | yes |
| assessed_value_cents | cents | yes |
| deductible_cents | cents | yes |
| rationale | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## claim_notice

States: notified, acknowledged, investigating, settled, rejected, withdrawn.

| Field | Kind | Required |
|---|---|---|
| policy_id | ref:insurance_policy | yes |
| incident_on | date | yes |
| notified_on | date | yes |
| reserve_cents | cents | yes |
| description | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## claim_payment

States: approved, paid, reversed.

| Field | Kind | Required |
|---|---|---|
| claim_id | ref:claim_notice | yes |
| kind | enum:interim/final/recovery | yes |
| amount_cents | cents | yes |
| paid_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## clamp_record

States: fitted, torqued, verified.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| clamp_ref | text | yes |
| torque_nm_x10 | int | yes |
| required_torque_nm_x10 | int | yes |
| clamp_count | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## clamp_replacement

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| clamps_replaced | int | yes |
| clamps_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cleaning_contract_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| saving_bp | bp | yes |
| saving_target_bp | bp | yes |
| reviewed_on | date | yes |
| value_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## cleaning_visit

States: scheduled, in_progress, completed, verified, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| crew_id | ref:crew | no |
| scheduled_on | date | yes |
| completed_on | date | no |
| method | enum:water/dry/robotic | yes |
| water_litres | int | yes |
| soiling_before_bp | int | yes |
| soiling_after_bp | int | no |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cleaning_water_account

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| litres_used | int | yes |
| litres_budget | int | yes |
| accounted_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## cleaning_water_reserve

States: recorded, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tank_litres | int | yes |
| reserve_litres | int | yes |
| measured_on | date | yes |
| level_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## coating_thickness_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| thickness_um | int | yes |
| minimum_um | int | yes |
| checked_on | date | yes |
| gauge_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## commissioning_test

States: recorded, passed, failed, retest.

| Field | Kind | Required |
|---|---|---|
| project_id | ref:project | yes |
| tester_id | ref:staff | yes |
| kind | enum:insulation_resistance/earth_continuity/polarity/string_voc/inverter_function/anti_islanding/rcd_trip | yes |
| measured_value | int | yes |
| unit | text | yes |
| pass_threshold | int | yes |
| tested_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## comms_cabinet_service

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cabinets_serviced | int | yes |
| cabinets_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## community_benefit_fund

States: established, disbursing, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| annual_cents | cents | yes |
| disbursed_cents | cents | yes |
| year | int | yes |
| administrator | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## community_load_metering

States: open, reconciled, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| households_metered | int | yes |
| households_connected | int | yes |
| metered_on | date | yes |
| community_tariff_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## community_meeting_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| attendees | int | yes |
| invited | int | yes |
| held_on | date | yes |
| chair | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## community_member

States: applicant, active, suspended, exited.

| Field | Kind | Required |
|---|---|---|
| community_id | ref:energy_community | yes |
| customer_id | ref:customer | yes |
| shares | int | yes |
| allocation_bp | bp | yes |
| joined_on | date | yes |
| exited_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## competency_assessment

States: booked, assessed, passed, failed.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| skill | text | yes |
| assessed_on | date | yes |
| score_bp | int | yes |
| pass_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## competency_assessment_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed | int | yes |
| passed | int | yes |
| assessed_on | date | yes |
| assessor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## complaint_case

States: open, investigating, resolved, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| opened_on | date | yes |
| category | enum:billing/performance/damage/delay/other | yes |
| severity | enum:low/medium/high | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## complaint_handling_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| complaints_closed | int | yes |
| complaints_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## completion_certificate_check

States: open, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| conditions_met | int | yes |
| conditions_total | int | yes |
| due_on | date | yes |
| retention_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## compliance_obligation

States: active, suspended, retired.

| Field | Kind | Required |
|---|---|---|
| title | text | yes |
| source | enum:permit/standard/contract/regulation | yes |
| owner | text | yes |
| review_on | date | yes |
| review_interval_days | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## confined_space_entry

States: planned, entered, exited.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| space_ref | text | yes |
| entered_on | date | yes |
| oxygen_bp | int | yes |
| minimum_oxygen_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## connection_agreement_renewal

States: pending, approved, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| clauses_agreed | int | yes |
| clauses_required | int | yes |
| due_on | date | yes |
| legal_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## connector_inspection

States: scheduled, inspected, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inspected_on | date | yes |
| checked | int | yes |
| failed | int | yes |
| remade | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## connector_replacement_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| connectors_replaced | int | yes |
| connectors_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## connector_torque_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| connectors_checked | int | yes |
| connectors_loose | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## consent_condition_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| conditions_met | int | yes |
| conditions_total | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## consent_record_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| consents_checked | int | yes |
| consents_missing | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## contact_resistance_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| resistance_uohm | int | yes |
| resistance_limit_uohm | int | yes |
| surveyed_on | date | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## contingency_reserve_fund

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| fund_cents | cents | yes |
| target_cents | cents | yes |
| funded_on | date | yes |
| account_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## contract_dispute

States: open, negotiating, settled, litigated.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| raised_on | date | yes |
| amount_cents | cents | yes |
| grounds | enum:payment/delay/quality/scope | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## contract_renewal

States: offered, accepted, declined, expired, cancelled.

| Field | Kind | Required |
|---|---|---|
| contract_id | ref:service_contract | yes |
| offered_on | date | yes |
| new_ends_on | date | yes |
| new_annual_fee_cents | cents | yes |
| uplift_bp | bp | yes |
| offer_reference | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## cooling_check

States: scheduled, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| airflow_bp | int | yes |
| minimum_airflow_bp | int | yes |
| checked_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cooling_fan_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| fans_running | int | yes |
| fans_total | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## corrective_action

States: agreed, in_progress, done, verified.

| Field | Kind | Required |
|---|---|---|
| finding_id | ref:audit_finding | yes |
| owner | text | yes |
| action | text | yes |
| due_on | date | yes |
| evidence_ref | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## corrosion_rate_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rate_um_year | int | yes |
| rate_limit_um_year | int | yes |
| reviewed_on | date | yes |
| coupon_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## cracked_module_swap

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_swapped | int | yes |
| modules_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## credit_facility

States: negotiating, active, expired, repaid.

| Field | Kind | Required |
|---|---|---|
| lender | text | yes |
| limit_cents | cents | yes |
| drawn_cents | cents | yes |
| expires_on | date | yes |
| margin_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## credit_note_issuance

States: pending, released, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| credit_notes_issued | int | yes |
| credit_notes_approved | int | yes |
| issued_on | date | yes |
| credit_total_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## crew

States: active, stood_down, disbanded.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| lead_id | ref:staff | yes |
| size | int | yes |
| specialism | enum:roof/ground/electrical/battery/general | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## crew_reserve_roster

States: draft, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| technicians_on_call | int | yes |
| technicians_required | int | yes |
| rostered_on | date | yes |
| region_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## crimp_quality_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| crimps_tested | int | yes |
| crimps_failed | int | yes |
| checked_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## culvert_clearance

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| culverts_cleared | int | yes |
| culverts_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## curtailment_capacity_notice

States: issued, acknowledged, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| curtailed_kw | int | yes |
| instructed_kw | int | yes |
| noticed_on | date | yes |
| operator_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## curtailment_compensation_claim

States: pending, approved, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| curtailed_mwh | int | yes |
| compensable_mwh | int | yes |
| claimed_on | date | yes |
| compensation_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## curtailment_instruction

States: received, acknowledged, complied, breached.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| instruction_ref | text | yes |
| starts_on | date | yes |
| ends_on | date | yes |
| export_cap_w | int | yes |
| reason | enum:network_constraint/negative_price/maintenance | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## curtailment_instruction_log

States: received, acknowledged, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| instructions_followed | int | yes |
| instructions_received | int | yes |
| instructed_on | date | yes |
| curtailed_kw | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## customer

States: prospect, active, on_hold, closed.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| kind | enum:residential/commercial/industrial/utility | yes |
| email | text | yes |
| phone | text | no |
| credit_limit_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## customs_entry

States: filed, cleared, queried.

| Field | Kind | Required |
|---|---|---|
| entry_ref | text | yes |
| commodity_code | text | yes |
| duty_cents | cents | yes |
| goods_value_cents | cents | yes |
| cleared_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cycle_count

States: planned, counted, reconciled.

| Field | Kind | Required |
|---|---|---|
| location_code | text | yes |
| counted_on | date | yes |
| expected_units | int | yes |
| counted_units | int | yes |
| counter | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## cycle_count_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| lines_counted | int | yes |
| lines_planned | int | yes |
| counted_on | date | yes |
| counter | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## data_completeness_report

States: draft, published, archived.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| completeness_score_bp | bp | yes |
| completeness_target_bp | bp | yes |
| reported_on | date | yes |
| tags_reported | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## data_logger

States: installed, active, faulted, retired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| serial | text | yes |
| channel_count | int | yes |
| channels_used | int | yes |
| installed_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## data_logger_service

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| loggers_serviced | int | yes |
| loggers_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## data_subject_request

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| requests_done | int | yes |
| requests_due | int | yes |
| due_on | date | yes |
| handler | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## dc_combiner_rewiring

States: open, rewired, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| combiners_rewired | int | yes |
| combiners_surveyed | int | yes |
| rewired_on | date | yes |
| strings_reterminated | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## dc_isolator_inspection

States: scheduled, inspected, passed, failed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| isolator_ref | text | yes |
| inspected_on | date | yes |
| contact_resistance_milliohm | int | yes |
| limit_milliohm | int | yes |
| next_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## decommissioning_bond_release

States: pending, released, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| bond_released_cents | cents | yes |
| bond_held_cents | cents | yes |
| released_on | date | yes |
| bank_guarantee_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## decommissioning_plan

States: draft, approved, in_progress, completed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| planned_start_on | date | yes |
| restoration_due_on | date | yes |
| panel_count | int | yes |
| estimated_mass_kg | int | yes |
| estimated_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## decommissioning_waste_plan

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tonnes_removed | int | yes |
| tonnes_planned | int | yes |
| due_on | date | yes |
| removal_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## deemed_generation_estimate

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| deemed_mwh | int | yes |
| deemed_cap_mwh | int | yes |
| estimated_on | date | yes |
| method_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## defect_annotation_batch

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| defects_annotated | int | yes |
| defects_detected | int | yes |
| annotated_on | date | yes |
| annotation_confidence_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## defect_closure_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| defects_closed | int | yes |
| defects_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## defect_finding

States: open, action_agreed, resolved.

| Field | Kind | Required |
|---|---|---|
| survey_id | ref:thermography_survey | yes |
| defect_kind | enum:hot_spot/cracked_cell/delamination/soiling | yes |
| severity | enum:critical/major/minor | yes |
| module_count | int | yes |
| location_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## degradation_rate_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rate_bp | bp | yes |
| rate_limit_bp | bp | yes |
| reviewed_on | date | yes |
| array_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## delivery_booking

States: booked, arrived, completed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| supplier | text | yes |
| booked_on | date | yes |
| vehicle_kg | int | yes |
| load_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## derating_event

States: recorded, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| event_on | date | yes |
| ambient_c | int | yes |
| derated_bp | int | yes |
| lost_kwh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## diesel_displacement_account

States: draft, certified, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| diesel_litres_displaced | int | yes |
| diesel_litres_baseline | int | yes |
| accounted_on | date | yes |
| diesel_saving_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## direct_debit_mandate

States: pending, active, cancelled.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| mandate_ref | text | yes |
| signed_on | date | yes |
| max_amount_cents | int | yes |
| typical_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## dispatch_event

States: planned, executed, curtailed, failed, cancelled.

| Field | Kind | Required |
|---|---|---|
| schedule_id | ref:dispatch_schedule | yes |
| event_on | date | yes |
| direction | enum:charge/discharge/reserve_hold | yes |
| energy_wh | int | yes |
| peak_power_w | int | yes |
| starting_soc_bp | bp | yes |
| ending_soc_bp | bp | yes |
| revenue_cents | cents | yes |
| trigger | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## dispatch_schedule

States: draft, active, suspended, retired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| battery_model_id | ref:battery_model | yes |
| valid_from | date | yes |
| valid_until | date | yes |
| strategy | enum:peak_shaving/arbitrage/reserve/self_consumption | yes |
| charge_window_start_minute | int | yes |
| discharge_window_start_minute | int | yes |
| reserve_floor_bp | bp | yes |
| max_cycles_per_day | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## document

States: filed, superseded, archived.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | no |
| kind | enum:contract/design/permit/certificate/manual/photo/other | yes |
| title | text | yes |
| storage_ref | text | yes |
| checksum | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## drainage_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| channels_checked | int | yes |
| channels_blocked | int | yes |
| checked_on | date | yes |
| route_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## drainage_ditch_clearance

States: planned, cleared, verified.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cleared_on | date | yes |
| length_m | int | yes |
| planned_m | int | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## drainage_inspection_record

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drains_checked | int | yes |
| drains_blocked | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## drainage_plan

States: draft, approved, built, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| impermeable_area_m2 | int | yes |
| design_rainfall_mm | int | yes |
| attenuation_m3 | int | yes |
| discharge_limit_lps | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## drawing_register_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drawings_checked | int | yes |
| drawings_stale | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## driver_licence_check

States: due, checked, expired.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| licence_ref | text | yes |
| checked_on | date | yes |
| expires_on | date | yes |
| points | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## drone_battery_rotation

States: planned, dispatched, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| batteries_rotated | int | yes |
| batteries_available | int | yes |
| rotated_on | date | yes |
| charger_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## drone_flight

States: planned, flown, aborted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| pilot | text | yes |
| airframe_serial | text | yes |
| flown_on | date | yes |
| duration_minutes | int | yes |
| wind_ms_x10 | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## drone_survey_flight

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| flight_minutes | int | yes |
| flight_limit_minutes | int | yes |
| flown_on | date | yes |
| pilot_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## duty_payment_record

States: open, settled, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| duty_paid_cents | cents | yes |
| duty_due_cents | cents | yes |
| due_on | date | yes |
| receipt_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## earth_grid_extension

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| metres_added | int | yes |
| metres_planned | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## earth_resistance_test

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| resistance_milliohm | int | yes |
| limit_milliohm | int | yes |
| tested_on | date | yes |
| electrode_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## earthing_design

States: draft, approved, built.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| electrode_count | int | yes |
| target_milliohm | int | yes |
| calculated_milliohm | int | yes |
| soil_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## earthing_test

States: scheduled, recorded, verified.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tested_on | date | yes |
| resistance_milliohm | int | yes |
| limit_milliohm | int | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## easement

States: proposed, granted, registered, lapsed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| beneficiary | text | yes |
| kind | enum:access/cable/drainage/oversail | yes |
| width_mm | int | yes |
| granted_on | date | yes |
| expires_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## electrical_design_review

States: draft, in_review, approved, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drawing_ref | text | yes |
| revision | int | yes |
| open_comments | int | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## electrode_inspection

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| electrodes_checked | int | yes |
| electrodes_failed | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## embodied_carbon_record

States: declared, checked, accepted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| batch_ref | text | yes |
| module_count | int | yes |
| kg_per_module | int | yes |
| declared_total_kg | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## emissions_offset_audit

States: booked, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| emissions_tonnes | int | yes |
| offsets_tonnes | int | yes |
| verified_on | date | yes |
| offset_coverage_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## end_of_life_provision

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| provision_cents | cents | yes |
| estimated_cents | cents | yes |
| provided_on | date | yes |
| discount_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## energy_community

States: forming, active, suspended, dissolved.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| region | text | yes |
| legal_form | enum:cooperative/company/association | yes |
| capacity_w | int | yes |
| share_price_cents | cents | yes |
| founded_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## erosion_control_works

States: open, certified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gullies_repaired | int | yes |
| gullies_identified | int | yes |
| repair_due_on | date | yes |
| erosion_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## erosion_survey_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gullies_found | int | yes |
| gullies_allowed | int | yes |
| surveyed_on | date | yes |
| surveyor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## escalation_record

States: open, in_progress, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| escalated_on | date | yes |
| level | int | yes |
| owner | text | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## event_record_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| events_reviewed | int | yes |
| events_total | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## exclusion_zone_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| zones_checked | int | yes |
| zones_breached | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## expense_claim

States: draft, submitted, approved, reimbursed, rejected.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| category | enum:travel/fuel/tools/accommodation | yes |
| amount_cents | cents | yes |
| incurred_on | date | yes |
| receipt_ref | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## export_capacity_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| export_kw | int | yes |
| connection_kw | int | yes |
| tested_on | date | yes |
| headroom_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## export_limit

States: proposed, active, expired, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| limit_w | int | yes |
| effective_from | date | yes |
| effective_until | date | yes |
| agreement_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## export_limit_breach_review

States: open, investigated, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| peak_export_kw | int | yes |
| export_limit_kw | int | yes |
| reviewed_on | date | yes |
| feeder_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## export_meter_reading

States: drafted, recorded, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| export_kwh | int | yes |
| export_capacity_kwh | int | yes |
| read_on | date | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## fan_replacement

States: planned, replaced, verified.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inverter_ref | text | yes |
| replaced_on | date | yes |
| run_hours | int | yes |
| rated_hours | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fast_frequency_reserve

States: armed, deployed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| deployed_kw | int | yes |
| instructed_kw | int | yes |
| deployed_on | date | yes |
| response_seconds | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fault_ticket

States: open, triaged, in_progress, resolved, closed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| category | enum:inverter/panel/battery/wiring/monitoring/structural/other | yes |
| severity | enum:critical/major/minor | yes |
| summary | text | yes |
| reported_on | date | yes |
| due_on | date | yes |
| assignee_id | ref:staff | no |
| lost_yield_wh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fence_inspection

States: scheduled, inspected, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inspected_on | date | yes |
| breaches | int | yes |
| posts_checked | int | yes |
| condition | enum:intact/breached/repaired | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fence_line_inspection

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| metres_checked | int | yes |
| metres_damaged | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fibre_loss_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| loss_mdb | int | yes |
| loss_limit_mdb | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## filter_change_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| filters_changed | int | yes |
| filters_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## filter_tuning_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| filters_tuned | int | yes |
| filters_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## finds_processing_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| finds_processed | int | yes |
| finds_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## fire_break_inspection

States: scheduled, inspected, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inspected_on | date | yes |
| width_m | int | yes |
| required_width_m | int | yes |
| obstruction_count | int | yes |
| next_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fire_risk_assessment

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed_on | date | yes |
| risk | enum:low/medium/high | yes |
| open_actions | int | yes |
| review_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## firebreak_clearance

States: open, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| firebreak_metres | int | yes |
| firebreak_required_m | int | yes |
| cleared_on | date | yes |
| clearance_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## firmware_config

States: draft, applied, verified, reverted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inverter_ref | text | yes |
| parameter | text | yes |
| value_w | int | yes |
| rated_w | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## firmware_release

States: draft, approved, released, withdrawn.

| Field | Kind | Required |
|---|---|---|
| device_kind | enum:inverter/battery/charger/meter | yes |
| version | text | yes |
| released_on | date | yes |
| checksum | text | yes |
| critical | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## flexibility_offer

States: draft, submitted, accepted, rejected, delivered.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| market | text | yes |
| delivery_on | date | yes |
| capacity_w | int | yes |
| price_cents_per_mwh | cents | yes |
| duration_minutes | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## flicker_assessment

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| flicker_milli | int | yes |
| flicker_limit_milli | int | yes |
| assessed_on | date | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## flight_permission_grant

States: pending, approved, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| permissions_granted | int | yes |
| permissions_requested | int | yes |
| granted_on | date | yes |
| authority_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## flood_defence_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| defences_checked | int | yes |
| defences_failed | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## flood_plan_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| actions_done | int | yes |
| actions_required | int | yes |
| reviewed_on | date | yes |
| plan_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## flood_risk_assessment

States: commissioned, in_progress, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed_on | date | yes |
| design_event_years | int | yes |
| peak_depth_mm | int | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## foundation_movement_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| movement_mm | int | yes |
| movement_limit_mm | int | yes |
| surveyed_on | date | yes |
| survey_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## framework_agreement

States: draft, active, expired.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| framework_ref | text | yes |
| ceiling_cents | cents | yes |
| committed_cents | cents | yes |
| expires_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## freight_invoice

States: received, checked, approved, disputed.

| Field | Kind | Required |
|---|---|---|
| carrier | text | yes |
| invoice_ref | text | yes |
| amount_cents | cents | yes |
| quoted_cents | cents | yes |
| tolerance_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## frequency_response_delivery

States: scheduled, delivered, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| response_kw | int | yes |
| contracted_kw | int | yes |
| delivered_on | date | yes |
| accuracy_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## frequency_response_event

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| response_seconds | int | yes |
| response_deadline_seconds | int | yes |
| responded_on | date | yes |
| frequency_millihertz | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## frequency_response_test

States: planned, performed, accepted, rejected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tested_on | date | yes |
| response_ms | int | yes |
| limit_ms | int | yes |
| delivered_kw | int | yes |
| contracted_kw | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## fuel_log

States: recorded, checked, posted.

| Field | Kind | Required |
|---|---|---|
| registration | text | yes |
| filled_on | date | yes |
| litres_x10 | int | yes |
| cost_cents | cents | yes |
| odometer_km | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fuel_quality_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| water_ppm | int | yes |
| water_limit_ppm | int | yes |
| checked_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## fuel_tank_inspection

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| litres_stored | int | yes |
| litres_capacity | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## fx_hedge

States: open, settled, cancelled.

| Field | Kind | Required |
|---|---|---|
| currency_pair | text | yes |
| notional_cents | int | yes |
| hedged_bp | int | yes |
| matures_on | date | yes |
| rate_x10000 | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## galvanising_audit

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| samples_passed | int | yes |
| samples_tested | int | yes |
| audited_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## gate_maintenance_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gates_serviced | int | yes |
| gates_due | int | yes |
| due_on | date | yes |
| contractor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## gate_motor_service

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gates_serviced | int | yes |
| gates_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## generator_service_visit

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| items_serviced | int | yes |
| items_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## generator_start_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| starts_passed | int | yes |
| starts_tested | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## genset_fuel_reserve

States: recorded, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| litres_held | int | yes |
| litres_minimum | int | yes |
| gauged_on | date | yes |
| tank_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## glare_assessment

States: commissioned, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed_on | date | yes |
| receptor_kind | enum:road/aviation/residential | yes |
| minutes_per_year | int | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## glass_integrity_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_tested | int | yes |
| panels_failed | int | yes |
| checked_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## glass_recovery_yield

States: recorded, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| yield_bp | bp | yes |
| yield_floor_bp | bp | yes |
| assayed_on | date | yes |
| tonnes_glass | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## glint_assessment_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| receptors_assessed | int | yes |
| receptors_affected | int | yes |
| assessed_on | date | yes |
| consultant | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## goods_issue

States: requested, issued, returned.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| part_ref | text | yes |
| quantity | int | yes |
| stock_before | int | yes |
| issued_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## goods_receipt

States: recorded, verified, disputed, cancelled.

| Field | Kind | Required |
|---|---|---|
| order_id | ref:purchase_order | yes |
| received_on | date | yes |
| received_by_id | ref:staff | yes |
| units_received | int | yes |
| units_rejected | int | yes |
| delivery_reference | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## grazing_agreement

States: draft, active, ended.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| grazer | text | yes |
| sheep_count | int | yes |
| max_sheep | int | yes |
| expires_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## grid_capacity_reservation

States: requested, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| reserved_kw | int | yes |
| offered_kw | int | yes |
| reserved_on | date | yes |
| reservation_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## grid_compliance_certificate

States: draft, certified, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| compliance_score_bp | bp | yes |
| compliance_minimum_bp | bp | yes |
| certified_on | date | yes |
| standard_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## grid_connection

States: applied, offered, accepted, energised, suspended, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| network_operator | text | yes |
| export_limit_w | int | yes |
| connection_type | enum:single_phase/three_phase/hv | yes |
| meter_point_id | text | no |
| energised_on | date | no |
| connection_fee_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## grid_disconnection_certificate

States: pending, approved, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| feeders_disconnected | int | yes |
| feeders_supplied | int | yes |
| certified_on | date | yes |
| network_operator_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## grid_resynchronisation_test

States: scheduled, synchronised, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| resync_seconds | int | yes |
| resync_limit_seconds | int | yes |
| due_on | date | yes |
| protection_relay_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## grid_support_dispatch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| support_kw | int | yes |
| requested_kw | int | yes |
| due_on | date | yes |
| dispatch_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## ground_cover_assessment

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cover_bp | bp | yes |
| cover_floor_bp | bp | yes |
| assessed_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## ground_cover_sowing

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cover_established_bp | bp | yes |
| cover_target_bp | bp | yes |
| sown_on | date | yes |
| seed_kg | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## guarantee_of_origin

States: applied, issued, cancelled, expired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| registry_ref | text | yes |
| mwh | int | yes |
| issued_on | date | yes |
| expires_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## guarantee_origin_transfer

States: draft, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| mwh_transferred | int | yes |
| mwh_generated | int | yes |
| transferred_on | date | yes |
| scheme_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## gully_repair_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gullies_repaired | int | yes |
| gullies_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## habitat_survey

States: commissioned, in_progress, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| surveyed_on | date | yes |
| habitat_kind | enum:grassland/woodland/wetland/hedgerow | yes |
| condition_bp | bp | yes |
| species_count | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hail_assessment

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_checked | int | yes |
| modules_cracked | int | yes |
| assessed_on | date | yes |
| stone_mm | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hail_protection_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cover_bp | bp | yes |
| cover_target_bp | bp | yes |
| reviewed_on | date | yes |
| insurer_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hail_resistance_record

States: recorded, verified, rejected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| module_ref | text | yes |
| stone_mm | int | yes |
| required_mm | int | yes |
| cracked_cells | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hail_sensor_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hail_sensors_checked | int | yes |
| hail_sensors_faulty | int | yes |
| checked_on | date | yes |
| availability_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## handover_pack_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sections_checked | int | yes |
| sections_missing | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## handover_walk_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| areas_walked | int | yes |
| areas_total | int | yes |
| walked_on | date | yes |
| lead | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## harmonic_assessment

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed_on | date | yes |
| thd_bp | bp | yes |
| limit_bp | bp | yes |
| dominant_order | int | yes |
| mitigation | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## harmonic_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| thd_bp | bp | yes |
| thd_limit_bp | bp | yes |
| surveyed_on | date | yes |
| analyser_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hasp_replacement_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hasps_replaced | int | yes |
| hasps_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## hazardous_consignment_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drums_shipped | int | yes |
| drums_due | int | yes |
| due_on | date | yes |
| carrier_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## hazardous_waste_manifest

States: draft, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drums_shipped | int | yes |
| drums_manifested | int | yes |
| shipped_on | date | yes |
| manifest_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## heat_derating_review

States: draft, accepted, applied.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| derating_bp | bp | yes |
| derating_limit_bp | bp | yes |
| reviewed_on | date | yes |
| ambient_c | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hedgerow_planting

States: planned, planted, established, failed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| length_m | int | yes |
| plants | int | yes |
| survival_bp | int | yes |
| planted_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## hedgerow_trimming

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hedge_metres_trimmed | int | yes |
| hedge_metres_due | int | yes |
| trim_due_on | date | yes |
| trimming_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## herbicide_application_record

States: drafted, recorded, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| litres_applied | int | yes |
| litres_permitted | int | yes |
| sprayed_on | date | yes |
| chemical_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## heritage_condition_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| features_surveyed | int | yes |
| features_at_risk | int | yes |
| surveyed_on | date | yes |
| surveyor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## historian_data_backfill

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| records_backfilled | int | yes |
| records_missing | int | yes |
| backfilled_on | date | yes |
| backfill_completeness_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## hotspot_scan

States: planned, scanned, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| scanned_on | date | yes |
| hotspots | int | yes |
| modules_scanned | int | yes |
| replaced | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## humidity_control_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| humidity_bp | bp | yes |
| humidity_limit_bp | bp | yes |
| checked_on | date | yes |
| sensor_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## ice_dam_inspection

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| dams_found | int | yes |
| dams_allowed | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## image_georeferencing_run

States: booked, passed, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| georef_error_cm | int | yes |
| georef_tolerance_cm | int | yes |
| processed_on | date | yes |
| datum_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## imagery_archive_transfer

States: open, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gigabytes_archived | int | yes |
| gigabytes_captured | int | yes |
| archived_on | date | yes |
| storage_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## imagery_delivery

States: prepared, sent, acknowledged.

| Field | Kind | Required |
|---|---|---|
| survey_id | ref:thermography_survey | yes |
| recipient | text | yes |
| delivered_on | date | yes |
| file_count | int | yes |
| checksum | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## imbalance_charge_review

States: draft, reviewed, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| imbalance_kwh | int | yes |
| imbalance_allowance_kwh | int | yes |
| reviewed_on | date | yes |
| imbalance_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## imbalance_settlement

States: open, calculated, settled, disputed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| period_start | date | yes |
| contracted_mwh | int | yes |
| delivered_mwh | int | yes |
| charge_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## import_declaration_record

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| lines_declared | int | yes |
| lines_total | int | yes |
| declared_on | date | yes |
| broker_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## import_run

States: running, completed, partial, failed, cancelled.

| Field | Kind | Required |
|---|---|---|
| entity_name | text | yes |
| source | text | yes |
| started_on | date | yes |
| rows_received | int | yes |
| rows_imported | int | yes |
| rows_quarantined | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## incident_action

States: open, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| action_ref | text | yes |
| due_on | date | yes |
| closed_on | date | yes |
| status | enum:open/done/overdue | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## incident_report

States: reported, investigating, actions_open, closed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | no |
| reported_by_id | ref:staff | yes |
| occurred_on | date | yes |
| kind | enum:injury/near_miss/property_damage/environmental/electrical | yes |
| severity | enum:minor/major/critical | yes |
| summary | text | yes |
| lost_days | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## induction_completion_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inductions_done | int | yes |
| inductions_due | int | yes |
| due_on | date | yes |
| trainer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## inertia_emulation_setting

States: draft, applied, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| emulated_bp | bp | yes |
| required_bp | bp | yes |
| set_on | date | yes |
| inverter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inspection

States: scheduled, complete, actions_raised, closed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inspector_id | ref:staff | yes |
| kind | enum:handover/annual/post_fault/warranty/safety | yes |
| inspected_on | date | yes |
| soiling_loss_bp | bp | yes |
| hotspots_found | int | yes |
| findings | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## installed_asset

States: installed, faulty, replaced, removed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kind | enum:panel_array/inverter/battery/meter/mounting | yes |
| serial_number | text | no |
| capacity_w | int | yes |
| installed_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## insulation_resistance_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| resistance_mohm | int | yes |
| minimum_mohm | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## insulation_test

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| resistance_mohm | int | yes |
| minimum_mohm | int | yes |
| tested_on | date | yes |
| circuit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## insurance_policy

States: draft, active, lapsed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| insurer | text | yes |
| policy_number | text | yes |
| cover_kind | enum:property/liability/business_interruption/construction | yes |
| sum_insured_cents | cents | yes |
| deductible_cents | cents | yes |
| premium_cents | cents | yes |
| starts_on | date | yes |
| ends_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## insurance_reserve_estimate

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| reserve_cents | cents | yes |
| exposure_cents | cents | yes |
| estimated_on | date | yes |
| confidence_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## insurance_valuation

States: draft, agreed, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| value_cents | cents | yes |
| insured_cents | cents | yes |
| valued_on | date | yes |
| valuer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## intruder_alarm_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| zones_tested | int | yes |
| zones_failed | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## invasive_species_treatment

States: open, eradicated, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| plants_treated | int | yes |
| plants_found | int | yes |
| treated_on | date | yes |
| species_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inverter_control_command

States: pending, dispatched, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| commands_acknowledged | int | yes |
| commands_issued | int | yes |
| commanded_on | date | yes |
| command_type | enum:curtail/restart/setpoint | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## inverter_decommissioning_record

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inverters_deenergised | int | yes |
| inverters_registered | int | yes |
| deenergised_on | date | yes |
| switchgear_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inverter_hum_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| units_checked | int | yes |
| units_noisy | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inverter_loading_balance

States: draft, accepted, applied.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| dc_kw | int | yes |
| dc_limit_kw | int | yes |
| balanced_on | date | yes |
| string_count | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inverter_model

States: listed, preferred, discontinued, cancelled.

| Field | Kind | Required |
|---|---|---|
| manufacturer | text | yes |
| model_code | text | yes |
| rated_w | int | yes |
| max_dc_v | int | yes |
| mppt_count | int | yes |
| peak_efficiency_bp | bp | yes |
| phase | enum:single/three | yes |
| unit_price_cents | cents | yes |
| warranty_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inverter_spare_stock

States: recorded, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| units_held | int | yes |
| units_minimum | int | yes |
| stocked_on | date | yes |
| stock_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## inverter_upgrade

States: planned, installed, commissioned.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| old_model | text | yes |
| new_model | text | yes |
| old_capacity_w | int | yes |
| new_capacity_w | int | yes |
| upgraded_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## inverter_upgrade_record

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| upgraded_capacity_kw | int | yes |
| legacy_capacity_kw | int | yes |
| upgraded_on | date | yes |
| inverter_model_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## invoice

States: draft, issued, part_paid, paid, overdue, void.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| milestone_id | ref:milestone | no |
| number | text | yes |
| subtotal_cents | cents | yes |
| tax_bp | bp | yes |
| total_cents | cents | yes |
| issued_on | date | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## islanding_test_record

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| island_load_kw | int | yes |
| island_capacity_kw | int | yes |
| tested_on | date | yes |
| islanding_switch_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## isolation_verification

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| points_verified | int | yes |
| points_required | int | yes |
| verified_on | date | yes |
| verifier | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## iv_curve_trace

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| strings_traced | int | yes |
| strings_failed | int | yes |
| traced_on | date | yes |
| tracer_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## joint_replacement_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| joints_replaced | int | yes |
| joints_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## junction_box_inspection

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| boxes_checked | int | yes |
| boxes_failed | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## lab_test

States: requested, received, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sample_ref | text | yes |
| test_kind | enum:soil_resistivity/module_flash/el_imaging/water_quality | yes |
| tested_on | date | yes |
| measured_value | int | yes |
| unit | text | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## land_lease

States: draft, active, break_served, expired, terminated.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| landlord | text | yes |
| parcel_ref | text | yes |
| annual_rent_cents | cents | yes |
| indexation_bp | bp | yes |
| starts_on | date | yes |
| ends_on | date | yes |
| break_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## land_restoration_check

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hectares_restored | int | yes |
| hectares_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## land_restoration_survey

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| topsoil_cover_bp | bp | yes |
| restoration_target_bp | bp | yes |
| surveyed_on | date | yes |
| hectares_restored | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## last_time_buy

States: proposed, approved, ordered, received.

| Field | Kind | Required |
|---|---|---|
| notice_id | ref:obsolescence_notice | yes |
| quantity | int | yes |
| unit_cost_cents | cents | yes |
| order_by_on | date | yes |
| cover_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## late_payment_charge

States: calculated, applied, waived.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| overdue_cents | cents | yes |
| days_late | int | yes |
| rate_bp | int | yes |
| charge_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## laydown_area

States: planned, available, full, released.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| name | text | yes |
| capacity_m2 | int | yes |
| used_m2 | int | yes |
| available_from | date | yes |
| available_until | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## lead

States: new, qualified, nurture, converted, disqualified.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | no |
| contact_name | text | yes |
| email | text | yes |
| source | enum:referral/web/campaign/partner/walk_in | yes |
| estimated_capacity_w | int | yes |
| score_bp | bp | yes |
| owner_id | ref:staff | yes |
| received_on | date | yes |
| next_action_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## lease_obligation_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| obligations_met | int | yes |
| obligations_total | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## legal_notice

States: draft, served, cured, escalated.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| kind | enum:breach/termination/payment/access | yes |
| served_on | date | yes |
| cure_days | int | yes |
| cure_by_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## lifting_plan

States: draft, approved, completed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| load_ref | text | yes |
| load_kg | int | yes |
| crane_capacity_kg | int | yes |
| lift_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## light_induced_loss_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| loss_bp | bp | yes |
| loss_limit_bp | bp | yes |
| checked_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## lightning_down_conductor_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| conductors_checked | int | yes |
| conductors_damaged | int | yes |
| checked_on | date | yes |
| route_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## lightning_protection

States: designed, installed, inspected, failed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| protection_class | enum:I/II/III/IV | yes |
| air_terminal_count | int | yes |
| installed_on | date | yes |
| inspection_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## lightning_risk_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| risk_bp | bp | yes |
| risk_limit_bp | bp | yes |
| reviewed_on | date | yes |
| standard_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## limitation_deadline

States: tracked, protected, expired.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| matter_ref | text | yes |
| accrued_on | date | yes |
| expires_on | date | yes |
| owner | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## listed_structure_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| structures_checked | int | yes |
| structures_damaged | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## load_bank_run_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| load_kw | int | yes |
| rated_kw | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## load_management_event

States: planned, active, completed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| event_on | date | yes |
| capped_kw | int | yes |
| limit_kw | int | yes |
| sessions | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## lockout_audit_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| locks_checked | int | yes |
| locks_missing | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## louvre_inspection_record

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| louvres_checked | int | yes |
| louvres_blocked | int | yes |
| inspected_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## maintenance_plan

States: active, paused, ended.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kind | enum:cleaning/inspection/torque_check/vegetation/thermal_scan | yes |
| interval_days | int | yes |
| next_due_on | date | yes |
| visit_price_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## maintenance_visit

States: scheduled, done, missed, cancelled.

| Field | Kind | Required |
|---|---|---|
| plan_id | ref:maintenance_plan | yes |
| crew_id | ref:crew | no |
| scheduled_on | date | yes |
| completed_on | date | no |
| outcome | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## material_recovery_record

States: recorded, invoiced, settled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| material | enum:aluminium/copper/glass/steel/silicon | yes |
| mass_kg | int | yes |
| proceeds_cents | cents | yes |
| sold_on | date | yes |
| buyer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## mating_audit_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| pairs_audited | int | yes |
| pairs_mismatched | int | yes |
| audited_on | date | yes |
| audit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## mechanism_service_visit

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| mechanisms_serviced | int | yes |
| mechanisms_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## meltwater_drainage_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| channels_clear | int | yes |
| channels_total | int | yes |
| checked_on | date | yes |
| route_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## member_bill

States: issued, paid, overdue, written_off.

| Field | Kind | Required |
|---|---|---|
| member_id | ref:community_member | yes |
| period_id | ref:allocation_period | yes |
| energy_wh | int | yes |
| amount_cents | cents | yes |
| issued_on | date | yes |
| due_on | date | yes |
| paid_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## membrane_inspection

States: scheduled, inspected, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| inspected_on | date | yes |
| blister_count | int | yes |
| seam_failures | int | yes |
| next_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## mesh_repair_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_repaired | int | yes |
| panels_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## meter_reading

States: recorded, verified, disputed, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| channel | enum:generation/export/import/consumption/battery_charge/battery_discharge | yes |
| reading_on | date | yes |
| energy_wh | int | yes |
| quality | enum:measured/estimated/corrected | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## metered_generation_settlement

States: draft, settled, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| megawatt_hours_settled | int | yes |
| megawatt_hours_metered | int | yes |
| settled_on | date | yes |
| settlement_value_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## metering_point

States: pending, registered, retired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| mpan_ref | text | yes |
| capacity_kw | int | yes |
| export_kw | int | yes |
| registered_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## microgrid_dispatch_schedule

States: scheduled, dispatched, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| genset_kw_scheduled | int | yes |
| genset_kw_available | int | yes |
| scheduled_on | date | yes |
| battery_soc_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## milestone

States: pending, reached, invoiced, paid, cancelled.

| Field | Kind | Required |
|---|---|---|
| project_id | ref:project | yes |
| label | text | yes |
| share_bp | bp | yes |
| amount_cents | cents | yes |
| due_on | date | yes |
| trigger | enum:signing/delivery/install_start/commissioning/handover | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## module_ageing_sample

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| samples_tested | int | yes |
| samples_failed | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## module_dismantling_batch

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_dismantled | int | yes |
| modules_scheduled | int | yes |
| dismantled_on | date | yes |
| dismantling_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## module_flash_test_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_tested | int | yes |
| modules_below | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## module_recycling_batch

States: received, processed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_recycled | int | yes |
| modules_received | int | yes |
| processed_on | date | yes |
| gate_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## module_replacement_programme

States: planned, in_progress, completed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_planned | int | yes |
| modules_replaced | int | yes |
| starts_on | date | yes |
| finishes_on | date | yes |
| budget_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## monitoring_alert

States: raised, acknowledged, cleared, escalated.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kind | enum:offline/underperformance/overtemperature/grid_fault | yes |
| raised_on | date | yes |
| lost_yield_wh | int | yes |
| fault_ticket_id | ref:fault_ticket | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## monitoring_gateway_retrofit

States: planned, validated, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gateways_online | int | yes |
| gateways_installed | int | yes |
| validated_on | date | yes |
| firmware_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## mounting_post_extraction

States: open, extracted, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| posts_extracted | int | yes |
| posts_installed | int | yes |
| extracted_on | date | yes |
| steel_tonnes_recovered | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## mounting_rail

States: specified, installed, inspected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rail_ref | text | yes |
| length_mm | int | yes |
| span_mm | int | yes |
| max_span_mm | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## nameplate_capacity_audit

States: booked, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| declared_kw | int | yes |
| nameplate_kw | int | yes |
| audited_on | date | yes |
| plate_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## neighbour_notice_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| notices_sent | int | yes |
| notices_required | int | yes |
| due_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## neighbour_notification

States: draft, sent, acknowledged.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sent_on | date | yes |
| households | int | yes |
| radius_m | int | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## nesting_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| nests_found | int | yes |
| nests_allowed | int | yes |
| surveyed_on | date | yes |
| ecologist | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## net_zero_ledger_entry

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| net_tonnes | int | yes |
| net_cap_tonnes | int | yes |
| booked_on | date | yes |
| ledger_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## network_latency_probe

States: booked, measured, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| latency_ms | int | yes |
| latency_limit_ms | int | yes |
| probed_on | date | yes |
| link_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## network_latency_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| latency_ms | int | yes |
| latency_limit_ms | int | yes |
| reviewed_on | date | yes |
| probe_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## night_noise_monitoring

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| nights_monitored | int | yes |
| nights_due | int | yes |
| due_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## noise_assessment

States: commissioned, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed_on | date | yes |
| receptor | text | yes |
| measured_db_x10 | int | yes |
| limit_db_x10 | int | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## noise_complaint_investigation

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| complaints_investigated | int | yes |
| complaints_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## obsolescence_check_record

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| lines_checked | int | yes |
| lines_obsolete | int | yes |
| checked_on | date | yes |
| provision_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## obsolescence_notice

States: received, assessed, actioned.

| Field | Kind | Required |
|---|---|---|
| part_ref | text | yes |
| manufacturer | text | yes |
| notice_on | date | yes |
| last_order_on | date | yes |
| severity | enum:critical/major/minor | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## offset_project_diligence

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| quality_bp | bp | yes |
| quality_floor_bp | bp | yes |
| assessed_on | date | yes |
| project_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## offset_retirement

States: purchased, retired, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| registry_ref | text | yes |
| tonnes | int | yes |
| retired_on | date | yes |
| beneficiary | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## offset_retirement_certificate

States: issued, retired, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| certificates_retired | int | yes |
| certificates_due | int | yes |
| retired_on | date | yes |
| registry_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## offset_shortfall_notice

States: issued, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| shortfall_tonnes | int | yes |
| grace_tonnes | int | yes |
| served_on | date | yes |
| offset_surcharge_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## oil_analysis_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| moisture_ppm | int | yes |
| moisture_limit_ppm | int | yes |
| sampled_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## opportunity

States: open, proposal, negotiation, won, lost.

| Field | Kind | Required |
|---|---|---|
| lead_id | ref:lead | yes |
| customer_id | ref:customer | yes |
| owner_id | ref:staff | yes |
| value_cents | cents | yes |
| probability_bp | bp | yes |
| capacity_w | int | yes |
| expected_close_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## optimisation_run

States: draft, issued, accepted, rejected, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| plan_id | ref:tariff_plan | yes |
| strategy | enum:load_shift/peak_shave/battery_arbitrage/export_cap | yes |
| period_start | date | yes |
| period_end | date | yes |
| baseline_cost_cents | int | yes |
| optimised_cost_cents | int | yes |
| shifted_wh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## optimizer_retrofit_batch

States: scheduled, installed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| optimizers_fitted | int | yes |
| modules_targeted | int | yes |
| fitted_on | date | yes |
| optimizer_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## origin_certificate_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| certificates_checked | int | yes |
| certificates_missing | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## orthomosaic_delivery

States: open, delivered, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tiles_delivered | int | yes |
| tiles_expected | int | yes |
| due_on | date | yes |
| processing_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## outage_notice

States: received, acknowledged, completed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| starts_on | date | yes |
| duration_hours | int | yes |
| notice_days | int | yes |
| minimum_notice_days | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## outage_notification_dispatch

States: drafted, sent, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| notices_sent | int | yes |
| notices_required | int | yes |
| notified_on | date | yes |
| channel_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## output_warranty_claim

States: open, settled, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| claim_kwh | int | yes |
| shortfall_kwh | int | yes |
| due_on | date | yes |
| claim_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## packaging_waste_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kg_diverted | int | yes |
| kg_total | int | yes |
| weighed_on | date | yes |
| contractor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## pallet_record

States: stored, picked, shipped, returned.

| Field | Kind | Required |
|---|---|---|
| pallet_ref | text | yes |
| location_code | text | yes |
| weight_kg | int | yes |
| rated_kg | int | yes |
| contents | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## panel_defect_classification

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| classification_accuracy_bp | bp | yes |
| accuracy_target_bp | bp | yes |
| classified_on | date | yes |
| modules_classified | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## panel_model

States: listed, preferred, discontinued, cancelled.

| Field | Kind | Required |
|---|---|---|
| manufacturer | text | yes |
| model_code | text | yes |
| watt_peak | int | yes |
| area_cm2 | int | yes |
| efficiency_bp | bp | yes |
| voc_mv | int | yes |
| isc_ma | int | yes |
| unit_price_cents | cents | yes |
| warranty_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## panel_recycling_batch

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_recycled | int | yes |
| panels_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## panel_reuse_grading

States: booked, graded, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_graded | int | yes |
| panels_passed | int | yes |
| graded_on | date | yes |
| pass_rate_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## partial_discharge_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| discharge_pc | int | yes |
| discharge_limit_pc | int | yes |
| surveyed_on | date | yes |
| detector_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## patch_campaign

States: planned, running, completed, failed, cancelled.

| Field | Kind | Required |
|---|---|---|
| release_id | ref:firmware_release | yes |
| site_id | ref:site | yes |
| scheduled_on | date | yes |
| window_minutes | int | yes |
| devices_total | int | yes |
| devices_patched | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## patrol_round_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| checkpoints_visited | int | yes |
| checkpoints_total | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## payment

States: recorded, cleared, bounced, refunded.

| Field | Kind | Required |
|---|---|---|
| invoice_id | ref:invoice | yes |
| amount_cents | cents | yes |
| received_on | date | yes |
| method | enum:bank_transfer/card/cash/direct_debit | yes |
| reference | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## payment_run

States: prepared, approved, executed, rejected.

| Field | Kind | Required |
|---|---|---|
| run_on | date | yes |
| payment_count | int | yes |
| total_cents | cents | yes |
| limit_cents | cents | yes |
| approved_by | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## payment_run_authorisation

States: pending, confirmed, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| payments_authorised | int | yes |
| payments_scheduled | int | yes |
| authorised_on | date | yes |
| payment_total_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## peak_capacity_dispatch

States: scheduled, delivered, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| dispatched_kw | int | yes |
| committed_kw | int | yes |
| dispatched_on | date | yes |
| market_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## penetration_detail

States: designed, installed, sealed, inspected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| detail_ref | text | yes |
| penetration_count | int | yes |
| sealed_count | int | yes |
| seal_kind | enum:flashing/boot/clamp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## performance_guarantee

States: promised, measuring, met, shortfall, settled, cancelled.

| Field | Kind | Required |
|---|---|---|
| contract_id | ref:service_contract | yes |
| guaranteed_yield_wh | int | yes |
| measurement_years | int | yes |
| shortfall_rate_bp | bp | yes |
| cap_cents | cents | yes |
| assessed_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## permit

States: draft, submitted, approved, rejected, expired, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kind | enum:building/electrical/structural/heritage/environmental | yes |
| authority | text | yes |
| reference | text | no |
| submitted_on | date | no |
| expires_on | date | no |
| fee_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## permit_audit

States: scheduled, audited, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| audited_on | date | yes |
| permits_checked | int | yes |
| findings | int | yes |
| findings_closed | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## permit_holder_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| holders_checked | int | yes |
| holders_expired | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## pest_treatment_record

States: open, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| areas_treated | int | yes |
| areas_required | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## planning_objection

States: received, responded, withdrawn, upheld.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| objector | text | yes |
| received_on | date | yes |
| grounds | enum:visual/noise/traffic/ecology/other | yes |
| response_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## policy_endorsement

States: drafted, agreed, applied, rejected.

| Field | Kind | Required |
|---|---|---|
| policy_id | ref:insurance_policy | yes |
| kind | enum:limit_change/deductible_change/extension/exclusion | yes |
| effective_on | date | yes |
| premium_delta_cents | cents | yes |
| new_sum_insured_cents | cents | no |
| summary | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## pond_creation

States: designed, dug, filled, monitored.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| area_m2 | int | yes |
| depth_mm | int | yes |
| liner_mm | int | yes |
| dug_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## portal_access

States: invited, active, suspended, revoked, expired.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| contact_email | text | yes |
| scope | enum:site_view/billing/full | yes |
| granted_on | date | yes |
| expires_on | date | yes |
| mfa_enrolled | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## portal_export

States: queued, generated, downloaded, expired, failed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| site_id | ref:site | no |
| kind | enum:generation/billing/maintenance/documents | yes |
| period_start | date | yes |
| period_end | date | yes |
| row_count | int | yes |
| checksum | text | yes |
| generated_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## post_event_inspection

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rows_inspected | int | yes |
| rows_damaged | int | yes |
| inspected_on | date | yes |
| magnitude_milli | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## post_replacement_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| posts_replaced | int | yes |
| posts_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## potential_induced_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| pid_bp | bp | yes |
| pid_limit_bp | bp | yes |
| reviewed_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## power_factor_correction

States: scheduled, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| power_factor_bp | bp | yes |
| minimum_factor_bp | bp | yes |
| corrected_on | date | yes |
| capacitor_steps | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## power_purchase_agreement

States: negotiating, signed, active, expired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| offtaker | text | yes |
| price_cents_per_mwh | int | yes |
| annual_mwh | int | yes |
| starts_on | date | yes |
| ends_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## power_quality_measurement

States: taken, analysed, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| measured_on | date | yes |
| voltage_deviation_bp | bp | yes |
| flicker_x100 | int | yes |
| unbalance_bp | int | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## power_quality_report

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| events_recorded | int | yes |
| events_allowed | int | yes |
| reported_on | date | yes |
| report_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## power_quality_survey

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| harmonic_distortion_bp | bp | yes |
| distortion_limit_bp | bp | yes |
| measured_on | date | yes |
| analyser_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## ppa_invoice_run

States: draft, issued, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| invoices_issued | int | yes |
| invoices_due | int | yes |
| due_on | date | yes |
| invoiced_total_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## ppe_item

States: issued, in_inspection, condemned, returned, cancelled.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| kind | enum:harness/helmet/gloves/eye_protection/boots/hi_vis | yes |
| serial_number | text | no |
| issued_on | date | yes |
| inspection_due_on | date | yes |
| fit_checked | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## price_review

States: proposed, agreed, applied.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| increase_bp | bp | yes |
| cap_bp | bp | yes |
| effective_on | date | yes |
| basis | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## project

States: planned, scheduled, installing, commissioning, handover, complete, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| quote_id | ref:quote | no |
| manager_id | ref:staff | yes |
| capacity_w | int | yes |
| planned_start | date | yes |
| planned_finish | date | yes |
| budget_cents | cents | yes |
| progress_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## protection_coordination_study

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| studied_on | date | yes |
| fault_current_a | int | yes |
| breaker_rating_a | int | yes |
| grading_margin_ms | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## protection_setting

States: proposed, applied, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| relay_ref | text | yes |
| pickup_a | int | yes |
| rating_a | int | yes |
| set_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## punch_item_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| items_reviewed | int | yes |
| items_total | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## purchase_line

States: ordered, part_received, received, cancelled.

| Field | Kind | Required |
|---|---|---|
| order_id | ref:purchase_order | yes |
| part_id | ref:spare_part | no |
| description | text | yes |
| quantity | int | yes |
| unit_price_cents | cents | yes |
| line_total_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## purchase_order

States: draft, sent, acknowledged, part_received, received, cancelled.

| Field | Kind | Required |
|---|---|---|
| supplier_id | ref:supplier | yes |
| number | text | yes |
| ordered_on | date | yes |
| expected_on | date | yes |
| subtotal_cents | cents | yes |
| freight_cents | cents | yes |
| total_cents | cents | yes |
| terms | enum:prepaid/net_14/net_30/net_60 | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## pyranometer_calibration

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drift_bp | bp | yes |
| drift_limit_bp | bp | yes |
| calibrated_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## quarantine_record

States: quarantined, reviewed, replayed, discarded, cancelled.

| Field | Kind | Required |
|---|---|---|
| run_id | ref:import_run | yes |
| entity_name | text | yes |
| record_ref | text | yes |
| error_code | text | yes |
| detail | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## quote

States: draft, sent, accepted, declined, expired, cancelled.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| site_id | ref:site | yes |
| yield_estimate_id | ref:yield_estimate | no |
| capacity_w | int | yes |
| subtotal_cents | cents | yes |
| discount_bp | bp | yes |
| tax_bp | bp | yes |
| total_cents | cents | yes |
| valid_until | date | yes |
| finance | enum:cash/loan/lease/ppa | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## quote_line

States: included, optional, excluded, cancelled.

| Field | Kind | Required |
|---|---|---|
| quote_id | ref:quote | yes |
| kind | enum:panel/inverter/battery/mounting/labour/other | yes |
| description | text | yes |
| quantity | int | yes |
| unit_price_cents | cents | yes |
| line_total_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## racking_seismic_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| capacity_bp | bp | yes |
| demand_bp | bp | yes |
| reviewed_on | date | yes |
| standard_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## radio_survey_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| signal_loss_db | int | yes |
| loss_limit_db | int | yes |
| surveyed_on | date | yes |
| radio_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## ramp_rate_assessment

States: booked, passed, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| ramp_kw_per_minute | int | yes |
| ramp_limit_kw_per_minute | int | yes |
| assessed_on | date | yes |
| ramp_compliance_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## reactive_power_dispatch

States: pending, dispatched, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| reactive_kvar | int | yes |
| reactive_limit_kvar | int | yes |
| dispatched_on | date | yes |
| power_mode | enum:leading/lagging | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## reactive_power_support

States: requested, supplied, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kvar_supplied | int | yes |
| kvar_required | int | yes |
| supplied_on | date | yes |
| feeder_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## rebate_claim

States: draft, submitted, paid.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| claimed_cents | cents | yes |
| eligible_cents | cents | yes |
| claimed_on | date | yes |
| scheme | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## receptor_complaint_review

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| complaints_reviewed | int | yes |
| complaints_due | int | yes |
| due_on | date | yes |
| handler | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## recycling_batch

States: prepared, in_transit, processed, rejected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| material | enum:module/inverter/cable/mounting/battery | yes |
| mass_in_kg | int | yes |
| mass_recovered_kg | int | yes |
| processor | text | yes |
| sent_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## recycling_contractor_audit

States: scheduled, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| diversion_bp | bp | yes |
| diversion_target_bp | bp | yes |
| inspected_on | date | yes |
| contractor_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## refresher_training_batch

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| staff_trained | int | yes |
| staff_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## refund_record

States: requested, approved, paid, rejected.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| amount_cents | cents | yes |
| paid_cents | cents | yes |
| refunded_on | date | yes |
| reason | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## reinstatement_bond

States: arranged, active, called, released, expired.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| provider | text | yes |
| amount_cents | cents | yes |
| issued_on | date | yes |
| expires_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## relay_firmware_update

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| relays_updated | int | yes |
| relays_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## relay_injection_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| elements_tested | int | yes |
| elements_failed | int | yes |
| tested_on | date | yes |
| tester_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## renewable_certificate_sale

States: draft, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| certificates_sold | int | yes |
| certificates_held | int | yes |
| sold_on | date | yes |
| sale_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## rent_review

States: scheduled, proposed, agreed, applied, rejected.

| Field | Kind | Required |
|---|---|---|
| lease_id | ref:land_lease | yes |
| review_on | date | yes |
| current_rent_cents | cents | yes |
| proposed_rent_cents | cents | yes |
| agreed_rent_cents | cents | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## rent_review_record

States: open, settled, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rent_agreed_cents | cents | yes |
| rent_due_cents | cents | yes |
| due_on | date | yes |
| agent_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## repowering_assessment

States: commissioned, in_progress, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| assessed_on | date | yes |
| current_capacity_w | int | yes |
| proposed_capacity_w | int | yes |
| current_yield_kwh | int | yes |
| projected_yield_kwh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## reserve_capacity_bid

States: draft, submitted, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| bid_kw | int | yes |
| qualified_kw | int | yes |
| bid_on | date | yes |
| bid_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## reserve_replacement_schedule

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| units_scheduled | int | yes |
| units_due | int | yes |
| due_on | date | yes |
| schedule_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## retention_disposal_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| boxes_disposed | int | yes |
| boxes_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## retention_review_record

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| records_reviewed | int | yes |
| records_due | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## retrieval_audit_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| retrievals_done | int | yes |
| retrievals_due | int | yes |
| due_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## retrofit_commissioning_test

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| commissioning_tests_passed | int | yes |
| commissioning_tests_required | int | yes |
| due_on | date | yes |
| test_engineer_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## retrofit_yield_uplift_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| yield_uplift_bp | bp | yes |
| uplift_forecast_bp | bp | yes |
| reviewed_on | date | yes |
| extra_revenue_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## rma

States: raised, approved, shipped, replaced, rejected, closed.

| Field | Kind | Required |
|---|---|---|
| warranty_id | ref:warranty | yes |
| fault_summary | text | yes |
| raised_on | date | yes |
| manufacturer_reference | text | no |
| claim_value_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## rma_shipment

States: booked, in_transit, delivered, lost, returned.

| Field | Kind | Required |
|---|---|---|
| rma_id | ref:rma | yes |
| direction | enum:outbound/inbound | yes |
| carrier | text | yes |
| tracking_reference | text | yes |
| shipped_on | date | yes |
| expected_on | date | yes |
| freight_cents | cents | yes |
| units | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## roaming_partner

States: prospect, active, suspended, ended.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| country_code | text | yes |
| fee_bp | bp | yes |
| joined_on | date | yes |
| ended_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## roaming_settlement

States: draft, agreed, paid.

| Field | Kind | Required |
|---|---|---|
| partner | text | yes |
| gross_cents | cents | yes |
| fee_bp | bp | yes |
| net_cents | cents | yes |
| period_end_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## robot_cleaner_service

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| robots_serviced | int | yes |
| robots_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## rodent_control_visit

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| stations_checked | int | yes |
| stations_total | int | yes |
| visited_on | date | yes |
| activity_signs | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## roof_condition_survey

States: commissioned, surveyed, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| surveyed_on | date | yes |
| covering | enum:membrane/metal/tile/slate | yes |
| remaining_life_years | int | yes |
| defect_count | int | yes |
| verdict | enum:sound/repairable/unsound | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## roof_load_assessment

States: draft, checked, approved, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| dead_load_kg_m2 | int | yes |
| snow_load_kg_m2 | int | yes |
| capacity_kg_m2 | int | yes |
| engineer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## roof_rail_reinforcement

States: open, reinforced, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rails_strengthened | int | yes |
| rails_assessed | int | yes |
| strengthened_on | date | yes |
| rail_steel_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## room_airflow_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| airflow_m3h | int | yes |
| minimum_m3h | int | yes |
| checked_on | date | yes |
| meter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## room_temperature_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| temp_c | int | yes |
| temp_limit_c | int | yes |
| reviewed_on | date | yes |
| sensor_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## route_survey

States: commissioned, surveyed, approved.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| route_ref | text | yes |
| max_vehicle_kg | int | yes |
| bridge_limit_kg | int | yes |
| tight_turns | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## rtu_polling_audit

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rtus_polled | int | yes |
| rtus_registered | int | yes |
| polled_on | date | yes |
| failed_polls | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## runoff_sample

States: taken, analysed, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sampled_on | date | yes |
| sediment_mg_l | int | yes |
| limit_mg_l | int | yes |
| verdict | enum:pass/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## rust_treatment_batch

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| posts_treated | int | yes |
| posts_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## safety_drill

States: planned, performed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drilled_on | date | yes |
| kind | enum:fire/rescue/spill/medical | yes |
| participants | int | yes |
| evacuation_seconds | int | yes |
| limit_seconds | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## safety_permit

States: draft, active, closed, revoked.

| Field | Kind | Required |
|---|---|---|
| project_id | ref:project | yes |
| kind | enum:working_at_height/electrical_isolation/hot_work/excavation | yes |
| issued_by_id | ref:staff | yes |
| valid_from | date | yes |
| valid_until | date | yes |
| risk_assessment_done | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## sales_activity

States: planned, done, cancelled.

| Field | Kind | Required |
|---|---|---|
| opportunity_id | ref:opportunity | no |
| lead_id | ref:lead | no |
| owner_id | ref:staff | yes |
| kind | enum:call/email/meeting/site_visit | yes |
| due_on | date | yes |
| completed_on | date | no |
| outcome | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## satisfaction_survey

States: sent, answered, reported.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| sent_on | date | yes |
| score | int | yes |
| responses | int | yes |
| invited | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## savings_commitment

States: committed, measured, met, missed, withdrawn.

| Field | Kind | Required |
|---|---|---|
| run_id | ref:optimisation_run | yes |
| customer_id | ref:customer | yes |
| committed_saving_cents | cents | yes |
| measured_saving_cents | cents | no |
| confidence_bp | bp | yes |
| committed_on | date | yes |
| measured_on | date | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## scada_access_review

States: open, approved, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| accounts_reviewed | int | yes |
| accounts_due_review | int | yes |
| due_on | date | yes |
| access_audit_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## scada_alarm_triage

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| alarms_triaged | int | yes |
| alarms_raised | int | yes |
| triaged_on | date | yes |
| shift_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## scada_point

States: configured, active, disabled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| point_ref | text | yes |
| kind | enum:analog/digital/counter | yes |
| scan_seconds | int | yes |
| deadband_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## scada_time_sync_check

States: planned, validated, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| clock_drift_ms | int | yes |
| drift_limit_ms | int | yes |
| synced_on | date | yes |
| ntp_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## scan_quality_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| pages_checked | int | yes |
| pages_illegible | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## screening_fence_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_checked | int | yes |
| panels_damaged | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## screening_planting_round

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| plants_set | int | yes |
| plants_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## security_lighting_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| lights_working | int | yes |
| lights_total | int | yes |
| audited_on | date | yes |
| audit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## sediment_fence_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| metres_checked | int | yes |
| metres_failed | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## service_contract

States: draft, active, suspended, expired, terminated, cancelled.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| site_id | ref:site | yes |
| tier | enum:essential/standard/premium/full_wrap | yes |
| annual_fee_cents | cents | yes |
| starts_on | date | yes |
| ends_on | date | yes |
| response_hours | int | yes |
| availability_target_bp | bp | yes |
| included_visits | int | yes |
| auto_renew | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## service_credit_note

States: draft, issued, applied, void.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| amount_cents | cents | yes |
| invoice_total_cents | cents | yes |
| issued_on | date | yes |
| reason | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## session_dispute

States: open, resolved, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| charged_cents | cents | yes |
| correct_cents | cents | yes |
| raised_on | date | yes |
| reason | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## setting_audit_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| settings_checked | int | yes |
| settings_wrong | int | yes |
| audited_on | date | yes |
| audit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## settlement_agreement

States: draft, signed, performed, breached.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| settlement_cents | cents | yes |
| claimed_cents | cents | yes |
| signed_on | date | yes |
| instalments | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## settlement_reconciliation

States: open, reconciled, closed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| entries_reconciled | int | yes |
| entries_posted | int | yes |
| reconciled_on | date | yes |
| variance_count | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## sf6_pressure_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| pressure_mbar | int | yes |
| minimum_mbar | int | yes |
| checked_on | date | yes |
| gauge_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## sheath_integrity_check

States: planned, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sections_checked | int | yes |
| sections_failed | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## sheep_grazing_rotation

States: planned, confirmed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| ewes_grazing | int | yes |
| ewes_agreed | int | yes |
| rotation_on | date | yes |
| paddock_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## shipment_plan

States: planned, booked, shipped, delivered.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| carrier | text | yes |
| pallet_count | int | yes |
| vehicle_capacity_pallets | int | yes |
| ship_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## signage_audit_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| signs_present | int | yes |
| signs_required | int | yes |
| audited_on | date | yes |
| audit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## silicon_recovery_trial

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| purity_bp | bp | yes |
| purity_floor_bp | bp | yes |
| trialled_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## silt_control

States: installed, inspected, failed, removed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| kind | enum:silt_fence/check_dam/settlement_pond/bund | yes |
| location_ref | text | yes |
| installed_on | date | yes |
| inspection_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## silt_trap_service

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| traps_serviced | int | yes |
| traps_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## site

States: registered, surveyed, designed, installing, commissioned, operating, decommissioned, cancelled.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| address | text | yes |
| latitude_microdeg | int | yes |
| longitude_microdeg | int | yes |
| mounting | enum:roof/ground/carport/facade/floating | yes |
| usable_area_m2 | int | yes |
| grid_region | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## site_handover_inspection

States: open, closed, archived.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| defects_closed | int | yes |
| defects_raised | int | yes |
| due_on | date | yes |
| holdback_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## sla_credit

States: raised, approved, applied, rejected, cancelled.

| Field | Kind | Required |
|---|---|---|
| contract_id | ref:service_contract | yes |
| period_start | date | yes |
| period_end | date | yes |
| measured_availability_bp | bp | yes |
| target_availability_bp | bp | yes |
| credit_cents | cents | yes |
| reason | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## snag_list_record

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| snags_open | int | yes |
| snags_total | int | yes |
| listed_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## snow_clearing_round

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rows_cleared | int | yes |
| rows_planned | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## snow_load_assessment

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| design_snow_kg_m2 | int | yes |
| module_rating_kg_m2 | int | yes |
| drift_factor_bp | int | yes |
| assessed_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## snow_load_review_record

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| load_kg_m2 | int | yes |
| load_limit_kg_m2 | int | yes |
| assessed_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## soiling_measurement

States: taken, assessed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| measured_on | date | yes |
| loss_bp | bp | yes |
| clean_threshold_bp | bp | yes |
| action | enum:clean/monitor/wash | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## soiling_recovery_check

States: booked, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| recovery_bp | bp | yes |
| recovery_target_bp | bp | yes |
| checked_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## soiling_sensor_cleaning

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sensors_cleaned | int | yes |
| sensors_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## spare_forecast

States: draft, issued, superseded.

| Field | Kind | Required |
|---|---|---|
| part_ref | text | yes |
| installed_base | int | yes |
| annual_failure_bp | bp | yes |
| stock_on_hand | int | yes |
| horizon_years | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## spare_module_reserve

States: counted, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| modules_held | int | yes |
| modules_required | int | yes |
| counted_on | date | yes |
| store_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## spare_part

States: stocked, discontinued.

| Field | Kind | Required |
|---|---|---|
| sku | text | yes |
| description | text | yes |
| category | enum:panel/inverter/battery/connector/cable/mounting/other | yes |
| reorder_level | int | yes |
| unit_cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## spares_audit

States: scheduled, counted, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| audited_on | date | yes |
| lines_counted | int | yes |
| lines_expected | int | yes |
| variances | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## spill_response_drill

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| actions_done | int | yes |
| actions_required | int | yes |
| due_on | date | yes |
| lead | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## staff

States: active, suspended, left.

| Field | Kind | Required |
|---|---|---|
| full_name | text | yes |
| role | enum:admin/operations/engineer/commercial/finance/viewer | yes |
| email | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `staff.manage`, update seat `staff.manage`, transition seat `staff.manage`.

## stakeholder_consultation

States: planned, open, closed, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| opened_on | date | yes |
| closes_on | date | yes |
| responses | int | yes |
| support_bp | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## stakeholder_visit_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| visits_done | int | yes |
| visits_planned | int | yes |
| due_on | date | yes |
| host | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## state_of_health_test

States: planned, tested, accepted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tested_on | date | yes |
| health_bp | bp | yes |
| minimum_bp | bp | yes |
| capacity_kwh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## stock_adjustment_record

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| adjustments_done | int | yes |
| adjustments_due | int | yes |
| due_on | date | yes |
| value_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## stock_movement

States: recorded, verified, reversed.

| Field | Kind | Required |
|---|---|---|
| part_id | ref:spare_part | yes |
| kind | enum:receipt/issue/return/adjustment/write_off | yes |
| quantity_delta | int | yes |
| moved_on | date | yes |
| site_id | ref:site | no |
| reference | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## stored_energy_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sources_checked | int | yes |
| sources_live | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## storm_damage_inspection

States: reported, inspected, cleared, repairing.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| storm_on | date | yes |
| damaged_modules | int | yes |
| isolated_strings | int | yes |
| inspected_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## storm_securing

States: open, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| items_secured | int | yes |
| items_required | int | yes |
| due_on | date | yes |
| storm_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## strike_counter_reading

States: recorded, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| strikes | int | yes |
| strike_limit | int | yes |
| read_on | date | yes |
| counter_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## string_balance_test

States: planned, tested, accepted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tested_on | date | yes |
| spread_bp | bp | yes |
| limit_bp | bp | yes |
| strings | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## string_current_comparison

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| deviation_bp | bp | yes |
| deviation_limit_bp | bp | yes |
| compared_on | date | yes |
| method | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## string_layout

States: draft, checked, installed, superseded, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panel_model_id | ref:panel_model | yes |
| inverter_model_id | ref:inverter_model | yes |
| panels_in_series | int | yes |
| parallel_strings | int | yes |
| string_voc_mv | int | yes |
| array_w | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## structural_assessment

States: commissioned, in_progress, issued.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| structure_kind | enum:roof/ground_mount/carport | yes |
| assessed_on | date | yes |
| design_load_pa | int | yes |
| reserve_bp | bp | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## subcontractor

States: onboarding, approved, suspended, offboarded.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| trade | enum:electrical/civil/roofing/logistics | yes |
| contact_email | text | yes |
| insurance_expires_on | date | yes |
| day_rate_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## supersession

States: proposed, approved, effective.

| Field | Kind | Required |
|---|---|---|
| old_part_ref | text | yes |
| new_part_ref | text | yes |
| compatibility | enum:drop_in/adapter/rewire/none | yes |
| effective_on | date | yes |
| notes | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## supplier

States: prospect, approved, preferred, suspended, closed, cancelled.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| email | text | yes |
| lead_time_days | int | yes |
| on_time_bp | bp | yes |
| category | enum:modules/inverters/batteries/mounting/electrical/general | yes |
| credit_limit_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## surge_device

States: installed, degraded, replaced, removed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| location_ref | text | yes |
| device_type | enum:type1/type2/type3 | yes |
| rating_ka | int | yes |
| installed_on | date | yes |
| replacement_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## surge_device_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| devices_checked | int | yes |
| devices_failed | int | yes |
| checked_on | date | yes |
| device_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## surge_replacement

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| devices_replaced | int | yes |
| devices_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## survey

States: draft, complete, approved, superseded, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| surveyor_id | ref:staff | yes |
| surveyed_on | date | yes |
| roof_pitch_deg | int | yes |
| azimuth_deg | int | yes |
| shading_loss_bp | bp | yes |
| structure | enum:sound/reinforce/unsuitable | yes |
| notes | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## switchgear_cleaning_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| cubicles_cleaned | int | yes |
| cubicles_planned | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## switching_order

States: draft, approved, executed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| circuit_ref | text | yes |
| scheduled_on | date | yes |
| steps | int | yes |
| checked_steps | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## tag_mapping_review

States: draft, reviewed, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| mapping_errors | int | yes |
| mapping_error_limit | int | yes |
| reviewed_on | date | yes |
| plant_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## tag_station_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| stations_stocked | int | yes |
| stations_total | int | yes |
| checked_on | date | yes |
| inspector | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tap_changer_service

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| operations_done | int | yes |
| operations_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tariff_classification_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| lines_reviewed | int | yes |
| lines_total | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## tariff_period

States: draft, active, superseded.

| Field | Kind | Required |
|---|---|---|
| plan_id | ref:tariff_plan | yes |
| window | enum:peak/shoulder/offpeak/super_offpeak | yes |
| starts_minute | int | yes |
| ends_minute | int | yes |
| import_price_cents_per_kwh | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## tariff_plan

States: draft, active, superseded, expired.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| supplier_name | text | yes |
| plan_code | text | yes |
| standing_charge_cents_per_day | cents | yes |
| export_price_cents_per_kwh | cents | yes |
| valid_from | date | yes |
| valid_until | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## tariff_rate_application

States: draft, applied, filed.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| tariff_uplift_bp | bp | yes |
| uplift_cap_bp | bp | yes |
| applied_on | date | yes |
| tariff_revenue_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## task

States: open, doing, done, cancelled.

| Field | Kind | Required |
|---|---|---|
| title | text | yes |
| site_id | ref:site | no |
| assignee_id | ref:staff | no |
| due_on | date | yes |
| priority | enum:low/normal/high/urgent | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## telemetry_gap

States: detected, backfilled, accepted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| gap_start | date | yes |
| gap_minutes | int | yes |
| backfilled_minutes | int | yes |
| cause | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## telemetry_import

States: received, validated, applied, rejected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| source | enum:inverter_portal/meter_csv/manual/api | yes |
| period_start | date | yes |
| period_end | date | yes |
| rows_received | int | yes |
| rows_accepted | int | yes |
| checksum | text | no |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## temperature_sensor_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sensors_checked | int | yes |
| sensors_faulty | int | yes |
| audited_on | date | yes |
| audit_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## tender_bid

States: draft, submitted, decided.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| tender_ref | text | yes |
| bid_cents | cents | yes |
| floor_cents | cents | yes |
| submitted_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## thermal_remediation

States: open, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| actions_done | int | yes |
| actions_required | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## thermal_runaway_plan

States: draft, approved, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| battery_kwh | int | yes |
| separation_m | int | yes |
| required_separation_m | int | yes |
| suppression | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## thermal_scan

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hotspots | int | yes |
| hotspot_limit | int | yes |
| scanned_on | date | yes |
| camera_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## thermography_survey

States: commissioned, captured, analysed, delivered.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| flight_id | ref:drone_flight | yes |
| surveyed_on | date | yes |
| coverage_bp | bp | yes |
| modules_scanned | int | yes |
| hot_spots | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## timesheet

States: draft, submitted, approved, rejected, paid.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| project_id | ref:project | no |
| week_starting | date | yes |
| minutes_worked | int | yes |
| overtime_minutes | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tool_asset

States: available, checked_out, in_calibration, retired.

| Field | Kind | Required |
|---|---|---|
| name | text | yes |
| serial | text | yes |
| category | enum:torque/crimp/multimeter/thermal_camera | yes |
| calibration_due_on | date | yes |
| location | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tool_calibration

States: booked, calibrated, returned.

| Field | Kind | Required |
|---|---|---|
| tool_ref | text | yes |
| calibrated_on | date | yes |
| expires_on | date | yes |
| error_bp | bp | yes |
| limit_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## toolbox_talk

States: planned, held, cancelled.

| Field | Kind | Required |
|---|---|---|
| project_id | ref:project | no |
| led_by_id | ref:staff | yes |
| held_on | date | yes |
| topic | text | yes |
| attendees | int | yes |
| signoff_complete | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## topsoil_restoration_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| hectares_restored | int | yes |
| hectares_planned | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tracer_calibration_record

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| error_bp | bp | yes |
| error_limit_bp | bp | yes |
| calibrated_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## track_repair_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| metres_repaired | int | yes |
| metres_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tracker_angle_audit

States: booked, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| angle_error_mdeg | int | yes |
| angle_limit_mdeg | int | yes |
| audited_on | date | yes |
| tool_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## tracker_battery_swap

States: open, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| batteries_swapped | int | yes |
| batteries_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tracker_controller_retrofit

States: planned, commissioned, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| controllers_replaced | int | yes |
| controllers_surveyed | int | yes |
| replaced_on | date | yes |
| tracking_accuracy_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tracker_drive

States: installed, commissioned, active, faulted.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drive_ref | text | yes |
| rows_driven | int | yes |
| rated_rows | int | yes |
| backlash_deg_x10 | int | yes |
| limit_deg_x10 | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## tracker_drive_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| drives_checked | int | yes |
| drives_faulty | int | yes |
| checked_on | date | yes |
| availability_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## tracker_stow_test

States: scheduled, passed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| stow_seconds | int | yes |
| stow_limit_seconds | int | yes |
| tested_on | date | yes |
| wind_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## traffic_management_plan

States: draft, approved, superseded.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| max_movements_per_day | int | yes |
| max_vehicle_kg | int | yes |
| route_ref | text | yes |
| approved_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## training_record

States: recorded, verified, expired, cancelled.

| Field | Kind | Required |
|---|---|---|
| staff_id | ref:staff | yes |
| course | enum:working_at_height/electrical_safety/manual_handling/first_aid/asbestos_awareness/battery_handling | yes |
| completed_on | date | yes |
| expires_on | date | yes |
| provider | text | yes |
| passed | bool | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## tree_canopy_assessment

States: booked, passed, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| canopy_height_cm | int | yes |
| canopy_limit_cm | int | yes |
| assessed_on | date | yes |
| tree_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## trench_inspection

States: planned, verified, backfilled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| depth_mm | int | yes |
| minimum_depth_mm | int | yes |
| inspected_on | date | yes |
| route_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## uplift_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| resistance_bp | bp | yes |
| uplift_demand_bp | bp | yes |
| reviewed_on | date | yes |
| zone_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## variance_review_record

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| variance_units | int | yes |
| variance_limit | int | yes |
| reviewed_on | date | yes |
| reviewer | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## vegetation_shading_survey

States: booked, reviewed, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| shading_loss_bp | bp | yes |
| shading_allowance_bp | bp | yes |
| surveyed_on | date | yes |
| rows_affected | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## vegetation_survey

States: draft, issued, action_open, closed, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| surveyor_id | ref:staff | yes |
| surveyed_on | date | yes |
| max_height_mm | int | yes |
| shading_loss_bp | int | yes |
| action | enum:none/monitor/trim/remove | yes |
| next_survey_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## vehicle

States: active, in_service, off_road, retired.

| Field | Kind | Required |
|---|---|---|
| registration | text | yes |
| kind | enum:van/truck/car | yes |
| odometer_km | int | yes |
| mot_due_on | date | yes |
| insured_until | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## vehicle_inspection

States: scheduled, inspected, passed, failed.

| Field | Kind | Required |
|---|---|---|
| registration | text | yes |
| inspected_on | date | yes |
| odometer_km | int | yes |
| defect_count | int | yes |
| next_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## vehicle_replacement

States: proposed, approved, ordered.

| Field | Kind | Required |
|---|---|---|
| vehicle_ref | text | yes |
| mileage_km | int | yes |
| threshold_km | int | yes |
| budget_cents | cents | yes |
| due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## vehicle_service_record

States: booked, serviced, closed.

| Field | Kind | Required |
|---|---|---|
| registration | text | yes |
| serviced_on | date | yes |
| odometer_km | int | yes |
| cost_cents | cents | yes |
| next_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## vendor_risk_assessment

States: draft, approved, expired.

| Field | Kind | Required |
|---|---|---|
| supplier_id | ref:supplier | yes |
| assessed_on | date | yes |
| score_bp | bp | yes |
| tier | enum:low/medium/high/critical | yes |
| next_due_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## voltage_control_service

States: scheduled, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| deviation_bp | bp | yes |
| deviation_limit_bp | bp | yes |
| controlled_on | date | yes |
| tap_changes | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## voltage_dip_test

States: planned, performed, accepted, rejected.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tested_on | date | yes |
| retained_voltage_bp | bp | yes |
| dip_duration_ms | int | yes |
| required_duration_ms | int | yes |
| outcome | enum:stayed_connected/tripped | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## warehouse_location

States: active, full, closed.

| Field | Kind | Required |
|---|---|---|
| code | text | yes |
| zone | text | yes |
| capacity_pallets | int | yes |
| used_pallets | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## warranty

States: active, claim_open, expired, void.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| component | enum:panel/inverter/battery/mounting/workmanship | yes |
| manufacturer | text | yes |
| serial_number | text | no |
| starts_on | date | yes |
| expires_on | date | yes |
| cover_limit_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## wash_cycle

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| rows_washed | int | yes |
| rows_planned | int | yes |
| washed_on | date | yes |
| water_litres | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## wash_water_record

States: recorded, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| washed_on | date | yes |
| litres | int | yes |
| permitted_litres | int | yes |
| modules | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## waste_transfer_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| notes_checked | int | yes |
| notes_missing | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## waste_transfer_note

States: issued, collected, received.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| note_ref | text | yes |
| carrier | text | yes |
| destination | text | yes |
| mass_kg | int | yes |
| collected_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## watching_brief_record

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| days_covered | int | yes |
| days_required | int | yes |
| due_on | date | yes |
| archaeologist | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## water_level_sensor_check

States: planned, verified, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sensors_checked | int | yes |
| sensors_faulty | int | yes |
| checked_on | date | yes |
| availability_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## water_quality_sample

States: taken, analysed, reported.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| sampled_on | date | yes |
| turbidity_ntu_x10 | int | yes |
| ph_x100 | int | yes |
| verdict | enum:pass/marginal/fail | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## water_sampling_round

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| samples_taken | int | yes |
| samples_due | int | yes |
| due_on | date | yes |
| lab_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## water_tank_level

States: measured, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| measured_on | date | yes |
| level_bp | bp | yes |
| minimum_bp | bp | yes |
| tank_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## watercourse_consent

States: applied, granted, expired, refused.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| watercourse | text | yes |
| consent_ref | text | yes |
| granted_on | date | yes |
| expires_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## wayfinding_sign_audit

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| signs_checked | int | yes |
| signs_missing | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## wayleave_audit_record

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| agreements_checked | int | yes |
| agreements_expired | int | yes |
| audited_on | date | yes |
| auditor | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `commercial.write`, update seat `commercial.write`, transition seat `commercial.manage`.

## wildflower_strip

States: sown, germinated, flowering, failed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| area_m2 | int | yes |
| species_count | int | yes |
| minimum_species | int | yes |
| sown_on | date | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## wind_damage_survey

States: booked, reviewed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| panels_checked | int | yes |
| panels_damaged | int | yes |
| surveyed_on | date | yes |
| gust_kmh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## wind_uplift_test

States: planned, performed, passed, failed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| tested_on | date | yes |
| applied_pa | int | yes |
| design_pa | int | yes |
| clamp_failures | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## winding_temperature_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| temp_c | int | yes |
| temp_limit_c | int | yes |
| reviewed_on | date | yes |
| sensor_ref | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## winter_gritting_round

States: scheduled, completed, closed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| routes_gritted | int | yes |
| routes_due | int | yes |
| due_on | date | yes |
| cost_cents | cents | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `ops.write`, update seat `ops.write`, transition seat `ops.manage`.

## winter_yield_review

States: draft, accepted, filed.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| yield_bp | bp | yes |
| yield_floor_bp | bp | yes |
| reviewed_on | date | yes |
| snow_days | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## write_off

States: proposed, approved, posted.

| Field | Kind | Required |
|---|---|---|
| customer_id | ref:customer | yes |
| amount_cents | cents | yes |
| age_days | int | yes |
| minimum_age_days | int | yes |
| approved_by | text | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `finance.write`, update seat `finance.write`, transition seat `finance.manage`.

## yield_estimate

States: draft, issued, accepted, superseded, cancelled.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| survey_id | ref:survey | yes |
| capacity_w | int | yes |
| specific_yield_wh_per_w | int | yes |
| system_loss_bp | bp | yes |
| annual_yield_wh | int | yes |
| confidence_bp | bp | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.

## yield_uplift_record

States: measuring, reported, verified.

| Field | Kind | Required |
|---|---|---|
| site_id | ref:site | yes |
| measured_from | date | yes |
| measured_until | date | yes |
| baseline_kwh | int | yes |
| actual_kwh | int | yes |

Actions: `create`, `list`, `show`, `update`, `transition`. Create seat `engineering.write`, update seat `engineering.write`, transition seat `engineering.manage`.
