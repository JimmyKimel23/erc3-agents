# Quick Start Guide - Legal Plugins

Get started with legal plugins in 5 minutes.

## Step 1: Verify Installation

```bash
cd /home/user/erc3-agents
ls knowledge-work-plugins/legal/
# Should show: __init__.py, tools.py, README.md
```

## Step 2: Test Plugin Loading

```bash
python3 -c "
import sys, importlib.util
from pathlib import Path

# Load legal tools
spec = importlib.util.spec_from_file_location(
    'legal_tools',
    'knowledge-work-plugins/legal/tools.py'
)
legal_tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legal_tools)

print(f'Loaded {len(legal_tools.LEGAL_TOOLS)} legal tools')
for tool in legal_tools.LEGAL_TOOLS[:3]:
    print(f'  - {tool[\"name\"]}')
"
```

## Step 3: Integrate with Agent

### Option A: Simple Integration (Recommended)

Add to `claude-agent-erc3-prod/agent.py`:

```python
# At the top with other imports
import sys
from pathlib import Path

# Add after line 17 (after erc3 import)
plugin_path = Path(__file__).parent.parent / "knowledge-work-plugins"
sys.path.insert(0, str(plugin_path.parent))

# Load legal plugins
import importlib.util
spec = importlib.util.spec_from_file_location(
    "legal_tools",
    plugin_path / "legal" / "tools.py"
)
legal_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legal_module)
LEGAL_TOOLS = legal_module.LEGAL_TOOLS

# Find TOOLS = [ ... ] section (around line 223)
# After all base tools, add:
] + LEGAL_TOOLS  # Add legal plugin tools
```

### Option B: Evolution Config Integration

1. Edit `claude-agent-erc3-prod/evolution/v103/config.json`
2. Add `"enabled_plugins": ["legal"]` to config
3. Modify agent loader to read this setting

## Step 4: Test Integration

```bash
cd claude-agent-erc3-prod
python3 -c "
import agent
print(f'Agent has {len(agent.TOOLS)} total tools')
legal_tools = [t for t in agent.TOOLS if 'contract' in t['name'] or 'compliance' in t['name']]
print(f'Legal tools available: {len(legal_tools)}')
for tool in legal_tools[:3]:
    print(f'  - {tool[\"name\"]}')
"
```

## Step 5: Use Legal Tools

The agent can now respond to queries like:

- **Contracts**: "Find all contracts expiring in the next 60 days"
- **Compliance**: "Check our GDPR compliance status"
- **NDA**: "Do we have an active NDA with ACME Corporation?"
- **Data Retention**: "What's our data retention policy for customer records?"
- **Risk Assessment**: "Assess legal risks for processing EU customer data"
- **IP**: "Search our patents related to coating technology"

## Available Tools (17 total)

### Contract Management (3)
- `contracts_search` - Search contracts
- `contracts_get` - Get contract details
- `contracts_expiring_soon` - Find expiring contracts

### Compliance (3)
- `compliance_check` - Check compliance status
- `compliance_violations_list` - List violations
- `compliance_audit_schedule` - View audit schedule

### Data & Privacy (2)
- `data_retention_check` - Check retention compliance
- `data_deletion_request_review` - Review deletion requests

### Legal Documents (2)
- `legal_documents_search` - Search policies/procedures
- `legal_policy_get` - Get policy details

### Risk Assessment (1)
- `legal_risk_assess` - Assess legal risks

### IP & Confidentiality (2)
- `nda_check` - Check NDA status
- `intellectual_property_search` - Search IP assets

### Employment Law (1)
- `employment_law_check` - Check employment compliance

### Regulatory (1)
- `regulatory_updates_list` - Track regulatory changes

## Troubleshooting

### Import Error
```bash
# Make sure you're in the right directory
cd /home/user/erc3-agents

# Check plugin files exist
ls -la knowledge-work-plugins/legal/
```

### Tool Not Available
```python
# Verify LEGAL_TOOLS is loaded
import importlib.util
spec = importlib.util.spec_from_file_location(
    'legal_tools',
    'knowledge-work-plugins/legal/tools.py'
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print([t['name'] for t in module.LEGAL_TOOLS])
```

### Permission Issues
- Legal tools respect the same permission system as base agent tools
- External users are denied access to legal tools
- Corporate Leadership has full access
- Regular employees have limited access based on role

## Next Steps

1. Review [legal/README.md](legal/README.md) for detailed documentation
2. Check [README.md](README.md) for plugin system architecture
3. Run `example_integration.py` for integration examples
4. Create custom plugins for other domains (HR, Finance, etc.)

## Support

For issues or questions:
- Check plugin README files
- Review example_integration.py
- Test with validation script above
