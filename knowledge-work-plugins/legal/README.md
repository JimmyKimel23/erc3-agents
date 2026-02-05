# Legal Plugins

Comprehensive legal and compliance tools for corporate AI assistants.

## Overview

This plugin adds 17 legal-related tools to enhance the Claude agent's capabilities in:
- Contract management
- Compliance tracking
- Data retention & privacy
- Legal document search
- Risk assessment
- IP & confidentiality
- Employment law
- Regulatory updates

## Tools Included

### Contract Management (3 tools)
- `contracts_search` - Search contracts by party, type, status, or date
- `contracts_get` - Get full contract details and terms
- `contracts_expiring_soon` - Find contracts needing renewal

### Compliance Tracking (3 tools)
- `compliance_check` - Check compliance status for regulations
- `compliance_violations_list` - List and track violations
- `compliance_audit_schedule` - View scheduled audits

### Data Retention & Privacy (2 tools)
- `data_retention_check` - Verify retention compliance
- `data_deletion_request_review` - Review GDPR/privacy deletion requests

### Legal Document Search (2 tools)
- `legal_documents_search` - Search policies, procedures, regulations
- `legal_policy_get` - Get full policy content and version history

### Risk Assessment (1 tool)
- `legal_risk_assess` - Assess legal risks for business decisions

### IP & Confidentiality (2 tools)
- `nda_check` - Verify NDA existence and status
- `intellectual_property_search` - Search company IP assets

### Employment Law (1 tool)
- `employment_law_check` - Check employment action compliance

### Regulatory Alerts (1 tool)
- `regulatory_updates_list` - Track regulatory changes

## Usage

### Integration with Agent

```python
from knowledge_work_plugins.legal import LEGAL_TOOLS

# Merge with existing tools
ALL_TOOLS = BASE_TOOLS + LEGAL_TOOLS
```

### Example Queries

- "Check if we have an active NDA with ACME Corp"
- "Find all contracts expiring in the next 30 days"
- "What are our GDPR compliance requirements for customer data?"
- "Search for our data retention policy"
- "Assess legal risks for processing EU customer data"
- "List any open compliance violations"

## Permission Model

Legal tools respect the same permission system as base tools:
- **Public users**: Denied access to all legal tools
- **Regular employees**: Read-only access to policies/documents relevant to their role
- **Department heads**: Access to department-specific compliance data
- **Corporate Leadership**: Full access to all legal tools
- **Legal/Compliance team**: Full access with modification rights

## Data Retention Rules

The legal plugin enforces:
1. Employee records retained per labor law (typically 7-10 years post-employment)
2. Financial records retained per tax law (typically 7 years)
3. Customer data retained per contract + GDPR (right to be forgotten with exceptions)
4. Contracts retained indefinitely for legal protection
5. Audit trails never deleted

## Security Considerations

- All legal queries are logged for audit purposes
- Sensitive contract terms require elevated permissions
- IP and confidential information has extra access controls
- Data deletion requests trigger legal review workflow

## Future Enhancements

- Integration with external legal databases
- Automated contract renewal notifications
- AI-powered contract clause analysis
- Compliance dashboard and reporting
- Legal chatbot for policy Q&A
