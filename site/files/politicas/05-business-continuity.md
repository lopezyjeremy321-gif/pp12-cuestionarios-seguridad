# POL-BC · Business Continuity and Disaster Recovery Policy

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.0 · Approved on 2026-09-15

## BC-01 · Business continuity plan
A business continuity plan describes how the company keeps serving customers if key people, tools or the cloud region become unavailable, including who decides, how staff communicate and which customer commitments come first.
> Control status: Implemented · Evidence: EV-21

## BC-02 · Backups
The production database is backed up automatically every day, with point-in-time recovery for the last 7 days. Backups are kept for 35 days, encrypted (see CR-02) and copied to a second cloud region.
> Control status: Implemented · Evidence: EV-22

## BC-03 · Recovery objectives
The recovery point objective (RPO) is 24 hours and the recovery time objective (RTO) is 8 hours for the production application.
> Control status: Implemented · Evidence: EV-21

## BC-04 · High availability
The application runs in at least two availability zones of one cloud region, and the database uses a standby replica with automatic failover.
> Control status: Implemented · Evidence: EV-23

## BC-05 · Backup restore testing
Restoring a backup to a separate environment is tested every quarter and the result is recorded. So far only one restore test has been performed (July 2026), so the quarterly cadence is not yet established.
> Control status: Partial · Evidence: EV-22

## BC-06 · Disaster recovery testing
A full disaster recovery exercise that rebuilds the service in the second region has not been performed yet. It is planned for the first quarter of 2027.
> Control status: Planned · Evidence: none

## BC-07 · Service availability commitment
The service level target is 99.5 % monthly availability, published in the customer terms. Availability is measured by external uptime monitoring.
> Control status: Implemented · Evidence: EV-23

## BC-08 · Infrastructure as code
All production infrastructure is defined as code (Terraform) in a version-controlled repository, so it can be rebuilt in another region from the repository and the backups.
> Control status: Implemented · Evidence: EV-24
