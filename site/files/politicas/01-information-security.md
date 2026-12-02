# POL-ISP · Information Security Policy

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.3 · Approved by the CEO (demo) on 2026-09-15

## ISP-01 · Purpose and scope
This policy sets the information security program of Rutas Logísticas SaaS (demo), a 9-person company that sells a route-planning web application to freight carriers. It applies to all employees, contractors, company laptops, the production cloud account and every system that stores or processes customer data.
> Control status: Implemented · Evidence: EV-01

## ISP-02 · Security roles and responsibilities
The CTO is the designated security officer and owns the security program, this policy set and the risk register. Every employee is responsible for following the policies; the CEO approves the policies and accepts residual risk. There is no dedicated full-time security team; security duties are part of the CTO role.
> Control status: Implemented · Evidence: EV-01

## ISP-03 · Policy review and approval
All security policies are reviewed at least once a year, and after any major change to the product, infrastructure or regulations, by the CTO and approved by the CEO. Each policy records its version and approval date. Employees acknowledge the policies when hired and after each annual review.
> Control status: Implemented · Evidence: EV-01, EV-02

## ISP-04 · Risk assessment
A formal information security risk assessment is performed once a year and when significant changes occur. Risks are recorded in a risk register with likelihood, impact, owner and treatment decision. The last assessment was completed in August 2026 and identified 14 risks.
> Control status: Implemented · Evidence: EV-03

## ISP-05 · Risk treatment and acceptance
Each risk in the register is mitigated, transferred, avoided or formally accepted. Acceptance of a high risk requires the written approval of the CEO. Treatment plans have an owner and a target date and are reviewed every quarter.
> Control status: Implemented · Evidence: EV-03

## ISP-06 · Policy exceptions
Exceptions to a security policy must be requested in writing, justified, time-limited to a maximum of 90 days and approved by the CTO. Approved exceptions are tracked in the risk register.
> Control status: Implemented · Evidence: EV-03

## ISP-07 · Security awareness
Security awareness training is part of onboarding and is repeated every year for all staff (see HR-04).
> Control status: Implemented · Evidence: EV-14

## ISP-08 · Physical and environmental security
The company is remote-first and has no office, server room or data center of its own. All production systems run in Amazon Web Services; physical security, environmental controls (power, cooling, fire suppression) and media destruction for that infrastructure are inherited from AWS and verified by reviewing AWS's independent audit reports every year (see VEN-05). Employees work from home on company laptops protected as described in OPS-09.
> Control status: Implemented · Evidence: EV-19

## ISP-09 · Independent audits and attestations
The company does not currently hold a SOC 2 report, an ISO/IEC 27001 certificate or any other independent attestation of its own controls. A SOC 2 readiness project is planned to start in the second quarter of 2027. Until then the program is reviewed internally by the CTO once a year.
> Control status: Planned · Evidence: none

## ISP-10 · Legal and regulatory requirements
The CTO keeps a register of legal, regulatory and contractual security requirements (data protection laws of the customers' countries and customer contracts) and reviews it once a year with outside counsel when needed.
> Control status: Partial · Evidence: none

## ISP-11 · Cyber insurance
The company does not currently carry a cyber liability insurance policy. Obtaining one is listed as a treatment in the risk register for 2027.
> Control status: Planned · Evidence: none

## ISP-12 · Asset inventory
An inventory of information assets is maintained: company laptops (with owner and serial number), cloud accounts and services, SaaS tools, code repositories and the data stores that hold customer data. The inventory is reviewed every quarter.
> Control status: Implemented · Evidence: EV-04

## ISP-13 · Data classification
Information is classified as Public, Internal, Confidential or Customer Data. Customer Data (shipments, routes, driver names, phone numbers and GPS locations) is always treated as the most sensitive class and may only be stored in the production environment.
> Control status: Implemented · Evidence: EV-01

## ISP-14 · Acceptable use
Employees must use company systems only for business purposes, must not install unapproved software that handles company data, and must not store company or customer data on personal devices or personal cloud accounts.
> Control status: Implemented · Evidence: EV-02
