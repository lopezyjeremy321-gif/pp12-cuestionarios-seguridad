# POL-IR · Incident Response Plan

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.2 · Approved on 2026-09-15

## IR-01 · Incident response plan
This documented plan defines how security incidents are detected, reported, contained, eradicated, recovered from and reviewed. It applies to incidents affecting company systems, employees' devices or customer data.
> Control status: Implemented · Evidence: EV-18

## IR-02 · Roles during an incident
The CTO is the incident commander. The CEO handles communication with customers and authorities; one engineer on call handles technical containment. A contact list with backups for each role is kept outside the production systems.
> Control status: Implemented · Evidence: EV-18

## IR-03 · Reporting by employees
Employees must report suspected incidents, lost devices or phishing immediately in the dedicated security chat channel or by phone to the CTO, at any hour.
> Control status: Implemented · Evidence: EV-14

## IR-04 · Severity levels and response times
Incidents are classified as Sev-1 (customer data exposed or service down), Sev-2 (contained compromise or partial outage) or Sev-3 (suspicious event). Sev-1 incidents are acknowledged within 30 minutes, 24 hours a day.
> Control status: Implemented · Evidence: EV-18

## IR-05 · Customer notification of breaches
Customers affected by a confirmed breach of their data are notified without undue delay and in any case within 72 hours of confirmation, with what is known, what is being done and a contact person. Regulators are notified when the law requires it.
> Control status: Implemented · Evidence: EV-18

## IR-06 · Evidence preservation
During an incident, logs, snapshots and affected devices are preserved before changes are made, and the chain of custody is recorded in the incident ticket.
> Control status: Implemented · Evidence: EV-18

## IR-07 · Post-incident review
Every Sev-1 and Sev-2 incident gets a written post-incident review within 10 business days, with root cause, timeline and corrective actions tracked to closure.
> Control status: Implemented · Evidence: EV-18

## IR-08 · Plan testing
The incident response plan is tested once a year with a tabletop exercise. The last exercise, a simulated leaked cloud access key, was held in September 2026.
> Control status: Implemented · Evidence: EV-20

## IR-09 · Incident history
In the last 24 months there have been no confirmed security incidents involving customer data.
> Control status: Implemented · Evidence: EV-18

## IR-10 · External incident response support
The company has no retainer with an external incident response or forensics firm.
> Control status: Not implemented · Evidence: none
