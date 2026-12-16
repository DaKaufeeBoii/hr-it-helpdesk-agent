# IT Access, Passwords & VPN Policy

## 1. Single Sign-On (SSO) & Multi-Factor Authentication (MFA)
- All corporate applications (Google Workspace, Slack, GitHub, Jira, HRIS) require **Okta SSO** and **hardware key or authenticator app MFA**. SMS-based MFA is prohibited.
- Passwords must be at least **14 characters** and stored in the company-approved password manager (1Password).

## 2. Password Reset & Account Lockout
- Self-service password resets can be performed at `https://sso.company.internal/reset` using your enrolled MFA device.
- If you are locked out of both Okta and your MFA device, contact the IT Helpdesk or file an **Urgent Access Ticket**; IT will verify identity via live video with your manager before issuing a temporary bypass code.

## 3. Corporate VPN (WireGuard)
- Accessing internal staging databases, production dashboards, or internal admin tools requires connecting to the **WireGuard Corporate VPN**.
- VPN profiles expire every **90 days** and must be renewed via the IT Self-Service Portal.
- Split-tunneling is enabled for general web traffic; only `10.0.0.0/8` internal subnets route through the VPN.
