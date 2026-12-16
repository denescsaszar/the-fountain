# Security policy

Report suspected vulnerabilities privately using GitHub private vulnerability reporting if enabled; do not post secrets in public issues. If unavailable, request a private reporting channel without publishing exploit details.

## Operating rules

No agent activation until human approval, tested output validation, isolated credentials, least privilege and enforced cost limits. Public seeds are untrusted data; never execute them or interpolate them into shell commands. Models receive no tools, credentials or repository write access. A separate publisher validates bounded data and proposes reviewed changes. Never run privileged workflows on untrusted pull request code. Keep secrets out of public logs and Git history. Stop on validation or budget failure. Disable scheduled workflows and revoke credentials in an emergency.

## Owner checklist (not yet verified)

Enable branch protection and required review where practical, secret scanning and push protection where available, private vulnerability reporting, minimal Actions token permissions, and account MFA. Review deployment settings and historical commits. Before activation, verify provider-side spending controls and local fail-closed quotas. Do not treat this policy as proof that controls are enabled.
