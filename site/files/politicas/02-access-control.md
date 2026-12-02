# POL-AC · Access Control Policy

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.4 · Approved on 2026-09-15

## AC-01 · Single sign-on for internal systems
Employees sign in to internal systems (email, code repositories, cloud console, support desk, monitoring) through the company identity provider (Google Workspace) using single sign-on. Local accounts are only allowed where SSO is not supported and must be listed in the asset inventory.
> Control status: Implemented · Evidence: EV-05

## AC-02 · Multi-factor authentication for employees
Multi-factor authentication is enforced for every employee account in the identity provider, the cloud console and the code repositories. Hardware security keys or authenticator apps are required; SMS codes are not allowed.
> Control status: Implemented · Evidence: EV-05, EV-06

## AC-03 · Least privilege and role-based access
Access is granted according to job role and the principle of least privilege. Roles are defined for engineering, support and administration. Production write access is limited to 3 engineers.
> Control status: Implemented · Evidence: EV-07

## AC-04 · Access requests and approval
New access to production systems or customer data must be requested through a ticket and approved by the CTO before it is granted. The ticket records who approved and when.
> Control status: Implemented · Evidence: EV-07

## AC-05 · Quarterly access reviews
The CTO reviews all user accounts and permissions in the identity provider, the cloud account, the database and the code repositories every quarter. Unneeded access is removed and the review is recorded.
> Control status: Implemented · Evidence: EV-08

## AC-06 · Onboarding and offboarding
Accounts are created only after a signed contract. When someone leaves, all access is revoked within 24 hours of the last working day, following an offboarding checklist, and the company laptop is returned and wiped.
> Control status: Implemented · Evidence: EV-09

## AC-07 · Privileged access
Administrative access to the cloud account uses separate roles that are assumed on demand with MFA and are logged. The cloud root account is not used for daily work; its credentials are stored offline and protected by a hardware MFA key.
> Control status: Implemented · Evidence: EV-06, EV-10

## AC-08 · Password requirements
Where passwords are used, they must have at least 14 characters and be stored in the company password manager. Password reuse across systems is prohibited. Passwords are not rotated on a fixed schedule but must be changed immediately if compromise is suspected.
> Control status: Implemented · Evidence: EV-05

## AC-09 · Shared and generic accounts
Shared or generic user accounts are prohibited. Every action must be attributable to an individual.
> Control status: Implemented · Evidence: EV-08

## AC-10 · Service accounts and API keys
Service accounts and machine credentials are owned by a named engineer, scoped to the minimum permissions needed, stored in the cloud secrets manager and never in source code.
> Control status: Implemented · Evidence: EV-11

## AC-11 · Customer authentication in the application
Customer users sign in to the application with email and password (minimum 12 characters, checked against known breached passwords) or with their own SAML single sign-on on the Enterprise plan. Multi-factor authentication is available for customer users but is optional and must be enabled by the customer's administrator.
> Control status: Partial · Evidence: EV-12

## AC-12 · Session management
Application sessions expire after 12 hours or after 60 minutes of inactivity. Session tokens are random, transmitted only over TLS and invalidated on logout and on password change.
> Control status: Implemented · Evidence: EV-12

## AC-13 · Tenant isolation
Each customer is a separate tenant. Every database query is filtered by tenant identifier in a shared data-access layer, and automated tests check that one tenant cannot read another tenant's data.
> Control status: Implemented · Evidence: EV-13

## AC-14 · Remote access
There is no corporate network or VPN: all internal systems are cloud services reached over TLS with SSO and MFA. Production servers have no SSH access; administration is done through the cloud console and audited sessions.
> Control status: Implemented · Evidence: EV-10
