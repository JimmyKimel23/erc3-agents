"""
Legal and Compliance Tools
Tools for handling legal documents, contracts, and compliance checks
"""

LEGAL_TOOLS = [
    # === CONTRACT MANAGEMENT ===
    {
        "name": "contracts_search",
        "description": "Search for contracts by party name, contract type, status, or date range. Returns contract metadata including ID, parties, effective dates, and status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "party_name": {
                    "type": "string",
                    "description": "Name of contract party (customer, supplier, employee)"
                },
                "contract_type": {
                    "type": "string",
                    "enum": ["nda", "employment", "supplier", "customer", "lease", "service", "partnership"],
                    "description": "Type of contract"
                },
                "status": {
                    "type": "string",
                    "enum": ["draft", "active", "expired", "terminated", "pending_renewal"],
                    "description": "Contract status"
                },
                "date_from": {
                    "type": "string",
                    "description": "Start date filter (YYYY-MM-DD)"
                },
                "date_to": {
                    "type": "string",
                    "description": "End date filter (YYYY-MM-DD)"
                },
                "offset": {"type": "integer", "default": 0},
                "limit": {"type": "integer", "default": 5}
            }
        }
    },
    {
        "name": "contracts_get",
        "description": "Get full contract details including terms, clauses, parties, dates, renewal conditions, and termination clauses.",
        "input_schema": {
            "type": "object",
            "properties": {
                "contract_id": {
                    "type": "string",
                    "description": "Contract identifier"
                }
            },
            "required": ["contract_id"]
        }
    },
    {
        "name": "contracts_expiring_soon",
        "description": "Find contracts expiring within specified days. Useful for renewal planning and compliance tracking.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days": {
                    "type": "integer",
                    "default": 90,
                    "description": "Number of days to look ahead (default: 90)"
                },
                "contract_type": {
                    "type": "string",
                    "description": "Optional: filter by contract type"
                }
            }
        }
    },

    # === COMPLIANCE TRACKING ===
    {
        "name": "compliance_check",
        "description": "Check compliance status for specific regulations, policies, or requirements. Returns compliance status, last audit date, and any violations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["gdpr", "iso_certification", "safety_regulation", "environmental", "financial_reporting", "data_retention"],
                    "description": "Compliance category to check"
                },
                "entity_type": {
                    "type": "string",
                    "enum": ["project", "employee", "customer", "department", "facility"],
                    "description": "Type of entity to check"
                },
                "entity_id": {
                    "type": "string",
                    "description": "ID of specific entity (optional, checks all if not specified)"
                }
            },
            "required": ["category"]
        }
    },
    {
        "name": "compliance_violations_list",
        "description": "List recent compliance violations with severity, resolution status, and assigned owners.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": "Filter by compliance category"
                },
                "severity": {
                    "type": "string",
                    "enum": ["critical", "high", "medium", "low"],
                    "description": "Filter by severity level"
                },
                "status": {
                    "type": "string",
                    "enum": ["open", "in_progress", "resolved", "dismissed"],
                    "description": "Filter by resolution status"
                },
                "offset": {"type": "integer", "default": 0},
                "limit": {"type": "integer", "default": 5}
            }
        }
    },
    {
        "name": "compliance_audit_schedule",
        "description": "Get scheduled compliance audits and their status. Returns audit dates, scope, auditor, and preparation requirements.",
        "input_schema": {
            "type": "object",
            "properties": {
                "date_from": {
                    "type": "string",
                    "description": "Start date (YYYY-MM-DD)"
                },
                "date_to": {
                    "type": "string",
                    "description": "End date (YYYY-MM-DD)"
                },
                "category": {
                    "type": "string",
                    "description": "Compliance category"
                }
            }
        }
    },

    # === DATA RETENTION & PRIVACY ===
    {
        "name": "data_retention_check",
        "description": "Check data retention compliance for employee, customer, or project records. Ensures data is retained per legal requirements and privacy laws.",
        "input_schema": {
            "type": "object",
            "properties": {
                "entity_type": {
                    "type": "string",
                    "enum": ["employee", "customer", "project", "financial_record", "contract"],
                    "description": "Type of data to check"
                },
                "entity_id": {
                    "type": "string",
                    "description": "Specific entity ID to check"
                }
            },
            "required": ["entity_type"]
        }
    },
    {
        "name": "data_deletion_request_review",
        "description": "Review data deletion requests for legal compliance. Determines if deletion is permitted or must be denied per retention laws.",
        "input_schema": {
            "type": "object",
            "properties": {
                "request_id": {
                    "type": "string",
                    "description": "Data deletion request ID"
                },
                "entity_type": {
                    "type": "string",
                    "description": "Type of data requested for deletion"
                },
                "entity_id": {
                    "type": "string",
                    "description": "ID of data subject"
                }
            },
            "required": ["entity_type", "entity_id"]
        }
    },

    # === LEGAL DOCUMENT SEARCH ===
    {
        "name": "legal_documents_search",
        "description": "Search legal documents, policies, and regulatory requirements. Searches internal legal repository.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search keywords or phrase"
                },
                "document_type": {
                    "type": "string",
                    "enum": ["policy", "procedure", "regulation", "guideline", "template", "memo"],
                    "description": "Type of legal document"
                },
                "department": {
                    "type": "string",
                    "description": "Department the document applies to"
                },
                "effective_after": {
                    "type": "string",
                    "description": "Documents effective after date (YYYY-MM-DD)"
                },
                "offset": {"type": "integer", "default": 0},
                "limit": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        }
    },
    {
        "name": "legal_policy_get",
        "description": "Get full content of a legal policy or document including version history, approval chain, and effective dates.",
        "input_schema": {
            "type": "object",
            "properties": {
                "policy_id": {
                    "type": "string",
                    "description": "Policy or document identifier"
                }
            },
            "required": ["policy_id"]
        }
    },

    # === RISK ASSESSMENT ===
    {
        "name": "legal_risk_assess",
        "description": "Assess legal risks for a proposed action, contract term, or business decision. Returns risk level, potential issues, and mitigation recommendations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "action_type": {
                    "type": "string",
                    "enum": ["contract_signing", "data_processing", "employee_action", "customer_interaction", "regulatory_change", "business_expansion"],
                    "description": "Type of action to assess"
                },
                "description": {
                    "type": "string",
                    "description": "Detailed description of the proposed action"
                },
                "jurisdiction": {
                    "type": "string",
                    "description": "Relevant legal jurisdiction (country/region)"
                },
                "urgency": {
                    "type": "string",
                    "enum": ["immediate", "within_week", "within_month", "planning"],
                    "description": "Timeline urgency"
                }
            },
            "required": ["action_type", "description"]
        }
    },

    # === IP & CONFIDENTIALITY ===
    {
        "name": "nda_check",
        "description": "Check if an NDA (Non-Disclosure Agreement) exists and is active for a specific party or context.",
        "input_schema": {
            "type": "object",
            "properties": {
                "party_name": {
                    "type": "string",
                    "description": "Name of party (company or individual)"
                },
                "party_type": {
                    "type": "string",
                    "enum": ["customer", "supplier", "partner", "employee", "consultant"],
                    "description": "Type of party"
                },
                "context": {
                    "type": "string",
                    "description": "Context for NDA check (e.g., project name, collaboration)"
                }
            },
            "required": ["party_name"]
        }
    },
    {
        "name": "intellectual_property_search",
        "description": "Search company IP assets including patents, trademarks, copyrights, and trade secrets.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search term (product name, technology, etc.)"
                },
                "ip_type": {
                    "type": "string",
                    "enum": ["patent", "trademark", "copyright", "trade_secret", "formula"],
                    "description": "Type of intellectual property"
                },
                "status": {
                    "type": "string",
                    "enum": ["registered", "pending", "expired", "active"],
                    "description": "IP status"
                },
                "offset": {"type": "integer", "default": 0},
                "limit": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        }
    },

    # === LABOR & EMPLOYMENT LAW ===
    {
        "name": "employment_law_check",
        "description": "Check employment law compliance for actions like hiring, termination, leave requests, or disciplinary actions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["hire", "terminate", "discipline", "leave_request", "salary_change", "role_change", "working_hours"],
                    "description": "Employment action to review"
                },
                "employee_id": {
                    "type": "string",
                    "description": "Employee ID (optional for general checks)"
                },
                "jurisdiction": {
                    "type": "string",
                    "description": "Employment location/jurisdiction"
                },
                "details": {
                    "type": "string",
                    "description": "Additional context for the action"
                }
            },
            "required": ["action", "jurisdiction"]
        }
    },

    # === REGULATORY ALERTS ===
    {
        "name": "regulatory_updates_list",
        "description": "List recent regulatory changes and legal updates relevant to the business.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["environmental", "safety", "data_privacy", "financial", "labor", "product_compliance", "international_trade"],
                    "description": "Regulatory category"
                },
                "jurisdiction": {
                    "type": "string",
                    "description": "Geographic jurisdiction (country, region, EU, etc.)"
                },
                "date_from": {
                    "type": "string",
                    "description": "Updates since date (YYYY-MM-DD)"
                },
                "impact_level": {
                    "type": "string",
                    "enum": ["critical", "high", "medium", "low", "informational"],
                    "description": "Business impact level"
                },
                "offset": {"type": "integer", "default": 0},
                "limit": {"type": "integer", "default": 5}
            }
        }
    }
]
