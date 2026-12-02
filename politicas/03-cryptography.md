# POL-CR · Cryptography and Key Management Policy

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.1 · Approved on 2026-09-15

## CR-01 · Encryption in transit
All traffic to the application and its API is encrypted with TLS 1.2 or higher; TLS 1.0 and 1.1 are disabled and HTTP requests are redirected to HTTPS with HSTS. Connections between application services and the database also use TLS.
> Control status: Implemented · Evidence: EV-15

## CR-02 · Encryption at rest
Customer data at rest is encrypted with AES-256: the PostgreSQL database, its snapshots, the object storage buckets and the log archives use encryption managed by the cloud key management service.
> Control status: Implemented · Evidence: EV-16

## CR-03 · Key management
Encryption keys are created and stored in the cloud key management service (AWS KMS) and never leave it in plaintext. Access to use or manage keys is limited to the production roles and every use is logged.
> Control status: Implemented · Evidence: EV-16

## CR-04 · Key rotation
Customer-data encryption keys are rotated automatically every year by the key management service. TLS certificates are issued and renewed automatically every 90 days.
> Control status: Implemented · Evidence: EV-16, EV-15

## CR-05 · Customer-managed keys
The application does not offer customer-managed encryption keys (bring your own key). All tenants use keys managed by the company in the cloud key management service.
> Control status: Not implemented · Evidence: none

## CR-06 · Password storage
Customer and employee passwords stored by the application are hashed with bcrypt (cost factor 12) with a unique salt. Plaintext passwords are never logged or stored.
> Control status: Implemented · Evidence: EV-12

## CR-07 · Secrets management
Application secrets (database credentials, third-party API keys, signing keys) are kept in the cloud secrets manager, injected at runtime, and rotated at least once a year or immediately after a suspected exposure. Secret scanning runs on every commit (see SD-05).
> Control status: Implemented · Evidence: EV-11

## CR-08 · Laptop disk encryption
Full-disk encryption (FileVault or BitLocker) is required on every company laptop and is enforced and reported by the device management tool.
> Control status: Implemented · Evidence: EV-17

## CR-09 · Approved algorithms
Only current, well-reviewed algorithms and libraries are allowed (AES-256-GCM, RSA 2048+ or ECDSA P-256, SHA-256 or stronger). Custom cryptography is prohibited.
> Control status: Implemented · Evidence: EV-01
