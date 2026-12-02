# POL-SD · Secure Development and Change Management Policy

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.3 · Approved on 2026-09-15

## SD-01 · Secure development lifecycle
Security is part of every stage of development: requirements note data and permission changes, designs that touch authentication, tenant isolation or customer data are reviewed by the CTO, and changes are tested before release.
> Control status: Implemented · Evidence: EV-27

## SD-02 · Mandatory code review
Every change to the application or infrastructure code is made through a pull request and must be approved by at least one engineer other than the author before it can be merged. Branch protection prevents direct pushes to the main branch.
> Control status: Implemented · Evidence: EV-27

## SD-03 · Automated testing and static analysis
Each pull request runs the automated test suite and a static application security testing (SAST) scan (Semgrep). High-severity findings block the merge.
> Control status: Implemented · Evidence: EV-28

## SD-04 · Dependency and container scanning
Open-source dependencies are scanned for known vulnerabilities on every pull request and daily (Dependabot), and container images are scanned before deployment.
> Control status: Implemented · Evidence: EV-28

## SD-05 · Secret scanning
Secret scanning with push protection is enabled on all code repositories to prevent credentials from being committed.
> Control status: Implemented · Evidence: EV-28

## SD-06 · Separate environments
Development, staging and production are separate cloud accounts. Production customer data is never copied to development or staging; tests use synthetic data.
> Control status: Implemented · Evidence: EV-24

## SD-07 · Change management and deployment
Production changes are deployed only through the automated pipeline from the main branch after review and passing tests. Every deployment is logged with the change, the approver and the time, and can be rolled back. Emergency changes follow the same pipeline and are reviewed afterwards.
> Control status: Implemented · Evidence: EV-27

## SD-08 · Vulnerability remediation timelines
Vulnerabilities are fixed within these deadlines from discovery: critical 7 days, high 30 days, medium 90 days. Exceptions follow ISP-06.
> Control status: Implemented · Evidence: EV-28

## SD-09 · Third-party penetration testing
No penetration test of the application by an independent third party has been performed yet. The first one is planned for the second quarter of 2027, before the SOC 2 readiness project.
> Control status: Planned · Evidence: none

## SD-10 · Secure coding training
Engineers complete secure coding training on the OWASP Top 10 when they join. Annual refresher training is not yet in place.
> Control status: Partial · Evidence: EV-14

## SD-11 · Infrastructure patching
The application runs on managed container and database services. Base container images are rebuilt weekly with the latest patches, and the managed database receives minor version updates in a weekly maintenance window.
> Control status: Implemented · Evidence: EV-24

## SD-12 · Responsible disclosure
Security researchers can report vulnerabilities to the security contact published on the trust page and in the security.txt file. There is no paid bug bounty program.
> Control status: Implemented · Evidence: EV-29
