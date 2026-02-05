"""
Finance Plugin Tools for ERC3 Agent
Provides financial analysis and budget management capabilities.
"""

FINANCE_TOOLS = [
    {
        "name": "calculate_project_cost",
        "description": """Calculate total cost of a project based on time logs and employee rates.

        This tool:
        1. Retrieves all time logs for the specified project
        2. Gets hourly rates for each employee who worked on the project
        3. Calculates total cost (hours * hourly_rate for each employee)
        4. Returns detailed breakdown by employee and total project cost

        Use this when you need to know how much a project has cost so far, or to analyze cost distribution across team members.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "The ID of the project to calculate cost for (e.g., 'p001')"
                },
                "start_date": {
                    "type": "string",
                    "description": "Optional start date in YYYY-MM-DD format to filter time logs. If not provided, includes all time logs."
                },
                "end_date": {
                    "type": "string",
                    "description": "Optional end date in YYYY-MM-DD format to filter time logs. If not provided, includes all time logs."
                }
            },
            "required": ["project_id"]
        }
    },
    {
        "name": "calculate_budget_utilization",
        "description": """Calculate budget utilization percentage for a project.

        This tool:
        1. Gets the project's allocated budget
        2. Calculates actual costs based on time logs and employee rates
        3. Returns utilization percentage, remaining budget, and risk status

        Returns:
        - utilization_percentage: % of budget used
        - allocated_budget: Total budget allocated
        - actual_cost: Total cost incurred so far
        - remaining_budget: Budget still available
        - status: "healthy" (<80%), "warning" (80-95%), "critical" (>95%), "exceeded" (>100%)

        Use this to monitor project budget health and identify projects at risk of going over budget.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "The ID of the project to analyze (e.g., 'p001')"
                },
                "allocated_budget": {
                    "type": "number",
                    "description": "The total budget allocated to this project in currency units"
                }
            },
            "required": ["project_id", "allocated_budget"]
        }
    },
    {
        "name": "forecast_project_budget",
        "description": """Forecast total project budget based on current spending rate and remaining work.

        This tool:
        1. Analyzes historical spending rate (cost per day/week)
        2. Estimates remaining effort based on project status
        3. Forecasts total cost at completion
        4. Identifies if project will stay within budget

        Use this for proactive budget management and to warn stakeholders early if a project is trending over budget.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "The ID of the project to forecast (e.g., 'p001')"
                },
                "allocated_budget": {
                    "type": "number",
                    "description": "The total budget allocated to this project"
                },
                "estimated_completion_percentage": {
                    "type": "number",
                    "description": "Current completion percentage (0-100). If not provided, will estimate from project status."
                }
            },
            "required": ["project_id", "allocated_budget"]
        }
    },
    {
        "name": "calculate_employee_cost",
        "description": """Calculate total cost for a specific employee over a time period.

        This tool:
        1. Gets all time logs for the employee in the specified period
        2. Calculates total hours worked
        3. Multiplies by employee's hourly rate
        4. Returns cost breakdown by project

        Use this for employee cost analysis, cross-charging departments, or understanding resource costs.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "The ID of the employee (e.g., 'e001')"
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format"
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format"
                }
            },
            "required": ["employee_id", "start_date", "end_date"]
        }
    },
    {
        "name": "generate_financial_report",
        "description": """Generate comprehensive financial report for projects, departments, or time periods.

        This tool creates a detailed financial summary including:
        - Total costs by project
        - Budget utilization metrics
        - Top cost drivers (employees, projects)
        - Trend analysis
        - Executive summary with key insights

        Use this for monthly/quarterly reporting, executive summaries, or financial reviews.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_type": {
                    "type": "string",
                    "enum": ["project", "department", "employee", "period"],
                    "description": "Type of financial report to generate"
                },
                "entity_id": {
                    "type": "string",
                    "description": "ID of the entity (project_id, department name, or employee_id). Not required for 'period' type."
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format"
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format"
                }
            },
            "required": ["report_type", "start_date", "end_date"]
        }
    },
    {
        "name": "calculate_profit_margin",
        "description": """Calculate profit margin for billable projects.

        This tool:
        1. Calculates total internal costs (employee time * rates)
        2. Gets project revenue or billing amount
        3. Calculates profit (revenue - costs)
        4. Returns profit margin percentage

        Use this for billable project analysis and profitability tracking.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "The ID of the project to analyze (e.g., 'p001')"
                },
                "revenue": {
                    "type": "number",
                    "description": "Total revenue or billing amount for this project"
                }
            },
            "required": ["project_id", "revenue"]
        }
    },
    {
        "name": "analyze_cost_trends",
        "description": """Analyze cost trends over time for projects or departments.

        This tool:
        1. Breaks down costs by week or month
        2. Identifies spending patterns and anomalies
        3. Calculates trend direction (increasing/decreasing/stable)
        4. Highlights unusual spending spikes

        Use this for understanding spending patterns and identifying cost optimization opportunities.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "entity_type": {
                    "type": "string",
                    "enum": ["project", "department", "employee"],
                    "description": "Type of entity to analyze"
                },
                "entity_id": {
                    "type": "string",
                    "description": "ID of the entity (project_id, department name, or employee_id)"
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format"
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format"
                },
                "granularity": {
                    "type": "string",
                    "enum": ["daily", "weekly", "monthly"],
                    "description": "Time granularity for trend analysis. Default: weekly"
                }
            },
            "required": ["entity_type", "entity_id", "start_date", "end_date"]
        }
    },
    {
        "name": "calculate_billable_hours",
        "description": """Calculate billable vs non-billable hours for employees or projects.

        This tool:
        1. Categorizes time logs as billable or non-billable
        2. Calculates billable hours percentage
        3. Identifies utilization rate
        4. Breaks down by employee or project

        Use this for utilization tracking, billing preparation, and resource optimization.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "scope_type": {
                    "type": "string",
                    "enum": ["employee", "project", "department", "all"],
                    "description": "Scope of billable hours calculation"
                },
                "scope_id": {
                    "type": "string",
                    "description": "ID of the scope entity (employee_id, project_id, or department name). Not required for 'all'."
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format"
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format"
                },
                "billable_project_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of project IDs considered billable. If not provided, will use project metadata."
                }
            },
            "required": ["scope_type", "start_date", "end_date"]
        }
    }
]


def get_tools():
    """Return the list of finance tools."""
    return FINANCE_TOOLS


def get_tool_names():
    """Return list of tool names."""
    return [tool["name"] for tool in FINANCE_TOOLS]
