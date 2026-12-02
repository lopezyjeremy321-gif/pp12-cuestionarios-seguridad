# POL-OPS · Operations, Logging, Monitoring and Network Security Policy

Rutas Logísticas SaaS (demo) · fictitious company · Owner: CTO (demo) · Version 1.2 · Approved on 2026-09-15

## OPS-01 · Centralized logging
Cloud API activity (AWS CloudTrail), application logs, authentication events and database audit events are sent to a central log store. Logs cannot be modified or deleted by engineers.
> Control status: Implemented · Evidence: EV-30

## OPS-02 · Log retention
Security and audit logs are retained for 1 year; application debug logs are retained for 30 days.
> Control status: Implemented · Evidence: EV-30

## OPS-03 · Monitoring and alerting
Alerts are configured for suspicious activity: root account use, changes to IAM policies, disabled logging, repeated failed logins, unusual data downloads and error spikes. Alerts go to the on-call engineer's phone 24 hours a day.
> Control status: Implemented · Evidence: EV-31

## OPS-04 · Time synchronization
All systems use the cloud provider's synchronized time service so that log timestamps are consistent.
> Control status: Implemented · Evidence: EV-30

## OPS-05 · Network segmentation
Production runs in a private virtual network. The database and internal services have no public IP addresses; only the load balancer accepts traffic from the internet, on port 443.
> Control status: Implemented · Evidence: EV-32

## OPS-06 · Firewalls and web application firewall
Security groups allow only the required ports between services, deny everything else by default and are reviewed every quarter. A web application firewall with managed rule sets and rate limiting protects the public endpoints.
> Control status: Implemented · Evidence: EV-32

## OPS-07 · DDoS protection
Public endpoints are protected by the cloud provider's standard DDoS protection and by rate limiting at the web application firewall.
> Control status: Implemented · Evidence: EV-32

## OPS-08 · Intrusion detection
A managed threat detection service (Amazon GuardDuty) analyzes cloud account activity and network flow logs and sends findings to the on-call engineer. There is no host-based intrusion detection because the application runs only on managed containers.
> Control status: Implemented · Evidence: EV-31

## OPS-09 · Endpoint management
Company laptops are enrolled in a device management tool that enforces disk encryption, screen lock after 5 minutes, automatic operating system updates and the built-in anti-malware protection. At the moment 8 of the 9 laptops are enrolled; the last one is scheduled for enrollment.
> Control status: Partial · Evidence: EV-17

## OPS-10 · Vulnerability scanning of infrastructure
The cloud account is scanned continuously for misconfigurations and known vulnerabilities by the cloud provider's security posture service, and findings are tracked with the deadlines in SD-08.
> Control status: Implemented · Evidence: EV-31

## OPS-11 · Capacity monitoring
CPU, memory, database storage and queue length are monitored, with alerts before limits are reached, and capacity is reviewed every month.
> Control status: Implemented · Evidence: EV-23

## OPS-12 · Wireless networks
The company has no office and therefore no corporate wireless network. Employees must not use open public Wi-Fi without the operating system firewall enabled.
> Control status: Implemented · Evidence: EV-02

## OPS-13 · Media disposal
Laptops are wiped with the device management tool before reuse or disposal. The company holds no other storage media; disposal of cloud storage media is inherited from the cloud provider (see ISP-08).
> Control status: Implemented · Evidence: EV-17
