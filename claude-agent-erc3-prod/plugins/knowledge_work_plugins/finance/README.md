# Finance Plugin

Financial analysis and budget management tools for ERC3 corporate agents.

## Overview

The Finance plugin extends the ERC3 agent with comprehensive financial analysis capabilities, enabling:
- Project cost tracking and forecasting
- Budget utilization monitoring
- Employee cost analysis
- Financial reporting
- Profitability analysis
- Billable hours tracking

## Tools

### 1. calculate_project_cost
Calculate total cost of a project based on time logs and employee hourly rates.

**Input:**
- `project_id` (required): Project ID (e.g., 'p001')
- `start_date` (optional): Filter from date (YYYY-MM-DD)
- `end_date` (optional): Filter to date (YYYY-MM-DD)

**Output:**
- Total project cost
- Total hours
- Average hourly rate
- Cost breakdown by employee

**Example:**
```json
{
  "project_id": "p001",
  "start_date": "2025-01-01",
  "end_date": "2025-01-31"
}
```

### 2. calculate_budget_utilization
Monitor budget health and identify projects at risk.

**Input:**
- `project_id` (required): Project ID
- `allocated_budget` (required): Total allocated budget

**Output:**
- Utilization percentage
- Remaining budget
- Status: healthy, warning, critical, exceeded

**Example:**
```json
{
  "project_id": "p001",
  "allocated_budget": 50000
}
```

### 3. forecast_project_budget
Forecast total project cost at completion.

**Input:**
- `project_id` (required): Project ID
- `allocated_budget` (required): Total allocated budget
- `estimated_completion_percentage` (optional): Current completion % (0-100)

**Output:**
- Estimated total cost
- Estimated remaining cost
- Budget variance
- Will exceed budget (boolean)

### 4. calculate_employee_cost
Calculate total cost for an employee over a time period.

**Input:**
- `employee_id` (required): Employee ID
- `start_date` (required): Period start (YYYY-MM-DD)
- `end_date` (required): Period end (YYYY-MM-DD)

**Output:**
- Total employee cost
- Total hours
- Cost breakdown by project

### 5. generate_financial_report
Generate comprehensive financial reports.

**Input:**
- `report_type` (required): 'project', 'employee', or 'period'
- `entity_id` (optional): ID of entity (not needed for 'period')
- `start_date` (required): Report start date
- `end_date` (required): Report end date

**Output:**
- Comprehensive financial summary
- Breakdowns and analytics
- Executive insights

### 6. calculate_profit_margin
Calculate profit margin for billable projects.

**Input:**
- `project_id` (required): Project ID
- `revenue` (required): Total project revenue

**Output:**
- Profit amount
- Profit margin percentage
- Profitability analysis

### 7. analyze_cost_trends
Analyze spending trends over time.

**Input:**
- `entity_type` (required): 'project', 'department', or 'employee'
- `entity_id` (required): Entity ID
- `start_date` (required): Analysis start date
- `end_date` (required): Analysis end date
- `granularity` (optional): 'daily', 'weekly', or 'monthly'

**Output:**
- Trend direction (increasing/decreasing/stable)
- Period-by-period breakdown
- Average cost per period

### 8. calculate_billable_hours
Track billable vs non-billable hours for utilization analysis.

**Input:**
- `scope_type` (required): 'employee', 'project', 'department', or 'all'
- `scope_id` (optional): Scope entity ID
- `start_date` (required): Period start
- `end_date` (required): Period end
- `billable_project_ids` (optional): List of billable project IDs

**Output:**
- Total hours (billable + non-billable)
- Billable hours
- Non-billable hours
- Utilization rate percentage
- Utilization status

## Dependencies

The Finance plugin requires access to these core ERC3 tools:
- `time_search` - Query time logs
- `time_summary_by_project` - Project time summaries
- `time_summary_by_employee` - Employee time summaries
- `employees_get` - Get employee details (including hourly rates)
- `projects_get` - Get project details

## Integration

The plugin integrates with the agent's existing ToolExecutor:

```python
from plugins.knowledge_work_plugins.finance import get_tools, FinanceToolExecutor

# Add finance tools to agent
finance_tools = get_tools()
all_tools = TOOLS + finance_tools

# Create finance executor
finance_executor = FinanceToolExecutor(base_executor)

# Execute finance tools
result = finance_executor.execute(tool_name, tool_input)
```

## Use Cases

### Budget Management
- Monitor project budget health
- Forecast budget overruns early
- Identify cost optimization opportunities

### Financial Reporting
- Generate monthly/quarterly financial reports
- Executive summaries for stakeholders
- Cost center analysis

### Resource Planning
- Calculate employee utilization rates
- Track billable vs non-billable time
- Optimize resource allocation

### Profitability Analysis
- Calculate project profit margins
- Identify most/least profitable projects
- Improve pricing strategies

## Version

1.0.0

## Author

ERC3 Agent Team
