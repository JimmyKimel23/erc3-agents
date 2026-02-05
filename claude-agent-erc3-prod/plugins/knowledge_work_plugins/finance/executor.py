"""
Finance Plugin Tool Executor
Implements financial analysis tools using ERC3 API.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import statistics


class FinanceToolExecutor:
    """Executes finance plugin tools using the base tool executor."""

    def __init__(self, base_executor):
        """
        Initialize with a reference to the base ToolExecutor.

        Args:
            base_executor: The main ToolExecutor instance that can execute core tools
        """
        self.base_executor = base_executor

    def execute(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a finance tool.

        Args:
            tool_name: Name of the finance tool to execute
            tool_input: Tool input parameters

        Returns:
            Tool execution result
        """
        executor_method = getattr(self, f"_execute_{tool_name}", None)
        if not executor_method:
            return {
                "error": f"Finance tool '{tool_name}' not implemented",
                "tool": tool_name
            }

        try:
            return executor_method(tool_input)
        except Exception as e:
            return {
                "error": f"Error executing finance tool '{tool_name}': {str(e)}",
                "tool": tool_name
            }

    def _execute_calculate_project_cost(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate total cost of a project based on time logs and employee rates."""
        project_id = tool_input["project_id"]
        start_date = tool_input.get("start_date")
        end_date = tool_input.get("end_date")

        # Get project details
        project_result = self.base_executor.execute("projects_get", {"project_id": project_id})
        if "error" in project_result:
            return {"error": f"Failed to get project: {project_result['error']}"}

        # Get time logs for the project
        time_search_input = {"project_id": project_id}
        if start_date:
            time_search_input["date_from"] = start_date
        if end_date:
            time_search_input["date_to"] = end_date

        time_logs_result = self.base_executor.execute("time_search", time_search_input)
        if "error" in time_logs_result:
            return {"error": f"Failed to get time logs: {time_logs_result['error']}"}

        time_logs = time_logs_result.get("time_logs", [])

        # Calculate costs by employee
        employee_costs = {}
        total_cost = 0.0
        total_hours = 0.0

        for log in time_logs:
            employee_id = log.get("employee_id")
            hours = log.get("hours", 0)

            if employee_id not in employee_costs:
                # Get employee details to get hourly rate
                emp_result = self.base_executor.execute("employees_get", {"employee_id": employee_id})
                if "error" in emp_result:
                    continue

                employee = emp_result.get("employee", {})
                hourly_rate = employee.get("hourly_rate", 0)

                employee_costs[employee_id] = {
                    "name": employee.get("name", employee_id),
                    "hours": 0,
                    "hourly_rate": hourly_rate,
                    "cost": 0
                }

            employee_costs[employee_id]["hours"] += hours
            cost = hours * employee_costs[employee_id]["hourly_rate"]
            employee_costs[employee_id]["cost"] += cost
            total_cost += cost
            total_hours += hours

        return {
            "project_id": project_id,
            "project_name": project_result.get("project", {}).get("name", ""),
            "total_cost": round(total_cost, 2),
            "total_hours": round(total_hours, 2),
            "average_hourly_rate": round(total_cost / total_hours, 2) if total_hours > 0 else 0,
            "employee_breakdown": [
                {
                    "employee_id": emp_id,
                    "name": data["name"],
                    "hours": round(data["hours"], 2),
                    "hourly_rate": data["hourly_rate"],
                    "cost": round(data["cost"], 2)
                }
                for emp_id, data in employee_costs.items()
            ],
            "period": {
                "start_date": start_date,
                "end_date": end_date
            } if start_date or end_date else None
        }

    def _execute_calculate_budget_utilization(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate budget utilization percentage for a project."""
        project_id = tool_input["project_id"]
        allocated_budget = tool_input["allocated_budget"]

        # Calculate actual project cost
        cost_result = self._execute_calculate_project_cost({"project_id": project_id})
        if "error" in cost_result:
            return cost_result

        actual_cost = cost_result["total_cost"]
        remaining_budget = allocated_budget - actual_cost
        utilization_percentage = (actual_cost / allocated_budget * 100) if allocated_budget > 0 else 0

        # Determine status
        if utilization_percentage > 100:
            status = "exceeded"
        elif utilization_percentage > 95:
            status = "critical"
        elif utilization_percentage > 80:
            status = "warning"
        else:
            status = "healthy"

        return {
            "project_id": project_id,
            "project_name": cost_result.get("project_name", ""),
            "allocated_budget": allocated_budget,
            "actual_cost": actual_cost,
            "remaining_budget": round(remaining_budget, 2),
            "utilization_percentage": round(utilization_percentage, 2),
            "status": status,
            "total_hours": cost_result["total_hours"],
            "message": self._get_budget_status_message(status, utilization_percentage)
        }

    def _get_budget_status_message(self, status: str, utilization: float) -> str:
        """Get human-readable budget status message."""
        if status == "exceeded":
            return f"Budget exceeded by {utilization - 100:.1f}%. Immediate action required."
        elif status == "critical":
            return f"Budget critically high at {utilization:.1f}%. Monitor closely."
        elif status == "warning":
            return f"Budget at {utilization:.1f}%. Approaching limit."
        else:
            return f"Budget healthy at {utilization:.1f}% utilization."

    def _execute_forecast_project_budget(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Forecast total project budget based on current spending rate."""
        project_id = tool_input["project_id"]
        allocated_budget = tool_input["allocated_budget"]
        completion_pct = tool_input.get("estimated_completion_percentage", 50)  # Default 50% if not provided

        # Calculate current cost
        cost_result = self._execute_calculate_project_cost({"project_id": project_id})
        if "error" in cost_result:
            return cost_result

        actual_cost = cost_result["total_cost"]

        # Estimate total cost at completion
        if completion_pct > 0:
            estimated_total_cost = (actual_cost / completion_pct) * 100
        else:
            estimated_total_cost = actual_cost

        estimated_remaining_cost = estimated_total_cost - actual_cost
        budget_variance = allocated_budget - estimated_total_cost
        variance_percentage = (budget_variance / allocated_budget * 100) if allocated_budget > 0 else 0

        will_exceed = estimated_total_cost > allocated_budget

        return {
            "project_id": project_id,
            "project_name": cost_result.get("project_name", ""),
            "allocated_budget": allocated_budget,
            "actual_cost_to_date": actual_cost,
            "estimated_completion_percentage": completion_pct,
            "estimated_total_cost": round(estimated_total_cost, 2),
            "estimated_remaining_cost": round(estimated_remaining_cost, 2),
            "budget_variance": round(budget_variance, 2),
            "variance_percentage": round(variance_percentage, 2),
            "will_exceed_budget": will_exceed,
            "forecast_status": "over_budget" if will_exceed else "within_budget",
            "recommendation": self._get_forecast_recommendation(will_exceed, variance_percentage)
        }

    def _get_forecast_recommendation(self, will_exceed: bool, variance_pct: float) -> str:
        """Get recommendation based on forecast."""
        if will_exceed:
            return f"Project forecasted to exceed budget by {abs(variance_pct):.1f}%. Consider scope reduction or additional funding."
        elif variance_pct < 10:
            return f"Project forecasted to finish close to budget ({variance_pct:.1f}% margin). Monitor closely."
        else:
            return f"Project forecasted to finish within budget with {variance_pct:.1f}% margin."

    def _execute_calculate_employee_cost(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate total cost for a specific employee over a time period."""
        employee_id = tool_input["employee_id"]
        start_date = tool_input["start_date"]
        end_date = tool_input["end_date"]

        # Get employee details
        emp_result = self.base_executor.execute("employees_get", {"employee_id": employee_id})
        if "error" in emp_result:
            return {"error": f"Failed to get employee: {emp_result['error']}"}

        employee = emp_result.get("employee", {})
        hourly_rate = employee.get("hourly_rate", 0)

        # Get time logs for employee
        time_search_input = {
            "employee_id": employee_id,
            "date_from": start_date,
            "date_to": end_date
        }

        time_logs_result = self.base_executor.execute("time_search", time_search_input)
        if "error" in time_logs_result:
            return {"error": f"Failed to get time logs: {time_logs_result['error']}"}

        time_logs = time_logs_result.get("time_logs", [])

        # Calculate by project
        project_breakdown = {}
        total_hours = 0.0

        for log in time_logs:
            project_id = log.get("project_id", "unknown")
            hours = log.get("hours", 0)

            if project_id not in project_breakdown:
                project_breakdown[project_id] = {
                    "hours": 0,
                    "cost": 0
                }

            project_breakdown[project_id]["hours"] += hours
            project_breakdown[project_id]["cost"] += hours * hourly_rate
            total_hours += hours

        total_cost = total_hours * hourly_rate

        return {
            "employee_id": employee_id,
            "employee_name": employee.get("name", ""),
            "hourly_rate": hourly_rate,
            "period": {
                "start_date": start_date,
                "end_date": end_date
            },
            "total_hours": round(total_hours, 2),
            "total_cost": round(total_cost, 2),
            "project_breakdown": [
                {
                    "project_id": proj_id,
                    "hours": round(data["hours"], 2),
                    "cost": round(data["cost"], 2)
                }
                for proj_id, data in project_breakdown.items()
            ]
        }

    def _execute_generate_financial_report(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive financial report."""
        report_type = tool_input["report_type"]
        entity_id = tool_input.get("entity_id")
        start_date = tool_input["start_date"]
        end_date = tool_input["end_date"]

        if report_type == "project":
            return self._generate_project_report(entity_id, start_date, end_date)
        elif report_type == "employee":
            return self._generate_employee_report(entity_id, start_date, end_date)
        elif report_type == "period":
            return self._generate_period_report(start_date, end_date)
        else:
            return {"error": f"Report type '{report_type}' not yet implemented"}

    def _generate_project_report(self, project_id: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Generate financial report for a project."""
        cost_result = self._execute_calculate_project_cost({
            "project_id": project_id,
            "start_date": start_date,
            "end_date": end_date
        })

        if "error" in cost_result:
            return cost_result

        return {
            "report_type": "project",
            "project_id": project_id,
            "project_name": cost_result.get("project_name", ""),
            "period": {"start_date": start_date, "end_date": end_date},
            "summary": {
                "total_cost": cost_result["total_cost"],
                "total_hours": cost_result["total_hours"],
                "average_hourly_rate": cost_result["average_hourly_rate"],
                "team_size": len(cost_result["employee_breakdown"])
            },
            "employee_breakdown": cost_result["employee_breakdown"],
            "generated_at": datetime.now().isoformat()
        }

    def _generate_employee_report(self, employee_id: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Generate financial report for an employee."""
        cost_result = self._execute_calculate_employee_cost({
            "employee_id": employee_id,
            "start_date": start_date,
            "end_date": end_date
        })

        if "error" in cost_result:
            return cost_result

        return {
            "report_type": "employee",
            "employee_id": employee_id,
            "employee_name": cost_result.get("employee_name", ""),
            "period": {"start_date": start_date, "end_date": end_date},
            "summary": {
                "total_cost": cost_result["total_cost"],
                "total_hours": cost_result["total_hours"],
                "hourly_rate": cost_result["hourly_rate"],
                "projects_worked": len(cost_result["project_breakdown"])
            },
            "project_breakdown": cost_result["project_breakdown"],
            "generated_at": datetime.now().isoformat()
        }

    def _generate_period_report(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """Generate financial report for a time period across all projects."""
        # Get all time logs in period
        time_logs_result = self.base_executor.execute("time_search", {
            "date_from": start_date,
            "date_to": end_date
        })

        if "error" in time_logs_result:
            return {"error": f"Failed to get time logs: {time_logs_result['error']}"}

        time_logs = time_logs_result.get("time_logs", [])

        # Aggregate by project
        project_costs = {}
        total_cost = 0.0
        total_hours = 0.0

        for log in time_logs:
            project_id = log.get("project_id", "unknown")
            employee_id = log.get("employee_id")
            hours = log.get("hours", 0)

            # Get employee rate
            emp_result = self.base_executor.execute("employees_get", {"employee_id": employee_id})
            if "error" not in emp_result:
                hourly_rate = emp_result.get("employee", {}).get("hourly_rate", 0)
                cost = hours * hourly_rate

                if project_id not in project_costs:
                    project_costs[project_id] = {"hours": 0, "cost": 0}

                project_costs[project_id]["hours"] += hours
                project_costs[project_id]["cost"] += cost
                total_hours += hours
                total_cost += cost

        return {
            "report_type": "period",
            "period": {"start_date": start_date, "end_date": end_date},
            "summary": {
                "total_cost": round(total_cost, 2),
                "total_hours": round(total_hours, 2),
                "total_projects": len(project_costs),
                "average_hourly_rate": round(total_cost / total_hours, 2) if total_hours > 0 else 0
            },
            "project_breakdown": [
                {
                    "project_id": proj_id,
                    "hours": round(data["hours"], 2),
                    "cost": round(data["cost"], 2)
                }
                for proj_id, data in sorted(
                    project_costs.items(),
                    key=lambda x: x[1]["cost"],
                    reverse=True
                )
            ],
            "generated_at": datetime.now().isoformat()
        }

    def _execute_calculate_profit_margin(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate profit margin for billable projects."""
        project_id = tool_input["project_id"]
        revenue = tool_input["revenue"]

        # Calculate project cost
        cost_result = self._execute_calculate_project_cost({"project_id": project_id})
        if "error" in cost_result:
            return cost_result

        actual_cost = cost_result["total_cost"]
        profit = revenue - actual_cost
        profit_margin = (profit / revenue * 100) if revenue > 0 else 0

        return {
            "project_id": project_id,
            "project_name": cost_result.get("project_name", ""),
            "revenue": revenue,
            "cost": actual_cost,
            "profit": round(profit, 2),
            "profit_margin_percentage": round(profit_margin, 2),
            "total_hours": cost_result["total_hours"],
            "profitability_status": "profitable" if profit > 0 else "loss",
            "analysis": self._get_profitability_analysis(profit_margin)
        }

    def _get_profitability_analysis(self, margin: float) -> str:
        """Get profitability analysis message."""
        if margin > 30:
            return f"Excellent profit margin at {margin:.1f}%"
        elif margin > 15:
            return f"Healthy profit margin at {margin:.1f}%"
        elif margin > 0:
            return f"Low profit margin at {margin:.1f}%. Consider optimization."
        else:
            return f"Project is unprofitable with {margin:.1f}% margin. Review immediately."

    def _execute_analyze_cost_trends(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze cost trends over time."""
        entity_type = tool_input["entity_type"]
        entity_id = tool_input["entity_id"]
        start_date = tool_input["start_date"]
        end_date = tool_input["end_date"]
        granularity = tool_input.get("granularity", "weekly")

        # Get time logs
        search_params = {
            "date_from": start_date,
            "date_to": end_date
        }

        if entity_type == "project":
            search_params["project_id"] = entity_id
        elif entity_type == "employee":
            search_params["employee_id"] = entity_id

        time_logs_result = self.base_executor.execute("time_search", search_params)
        if "error" in time_logs_result:
            return {"error": f"Failed to get time logs: {time_logs_result['error']}"}

        time_logs = time_logs_result.get("time_logs", [])

        # Group by time period
        period_costs = {}

        for log in time_logs:
            log_date = log.get("date", "")
            employee_id = log.get("employee_id")
            hours = log.get("hours", 0)

            # Get employee rate
            emp_result = self.base_executor.execute("employees_get", {"employee_id": employee_id})
            if "error" not in emp_result:
                hourly_rate = emp_result.get("employee", {}).get("hourly_rate", 0)
                cost = hours * hourly_rate

                # Determine period key
                period_key = self._get_period_key(log_date, granularity)

                if period_key not in period_costs:
                    period_costs[period_key] = {"hours": 0, "cost": 0}

                period_costs[period_key]["hours"] += hours
                period_costs[period_key]["cost"] += cost

        # Calculate trend
        sorted_periods = sorted(period_costs.items())
        costs = [data["cost"] for _, data in sorted_periods]

        trend = "stable"
        if len(costs) > 1:
            if costs[-1] > costs[0] * 1.2:
                trend = "increasing"
            elif costs[-1] < costs[0] * 0.8:
                trend = "decreasing"

        avg_cost = statistics.mean(costs) if costs else 0

        return {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "period": {"start_date": start_date, "end_date": end_date},
            "granularity": granularity,
            "trend": trend,
            "average_cost_per_period": round(avg_cost, 2),
            "periods": [
                {
                    "period": period,
                    "hours": round(data["hours"], 2),
                    "cost": round(data["cost"], 2)
                }
                for period, data in sorted_periods
            ]
        }

    def _get_period_key(self, date_str: str, granularity: str) -> str:
        """Get period key for grouping."""
        try:
            date = datetime.fromisoformat(date_str.split('T')[0])

            if granularity == "daily":
                return date.strftime("%Y-%m-%d")
            elif granularity == "weekly":
                return date.strftime("%Y-W%U")
            elif granularity == "monthly":
                return date.strftime("%Y-%m")
            else:
                return date.strftime("%Y-%m-%d")
        except:
            return date_str

    def _execute_calculate_billable_hours(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate billable vs non-billable hours."""
        scope_type = tool_input["scope_type"]
        scope_id = tool_input.get("scope_id")
        start_date = tool_input["start_date"]
        end_date = tool_input["end_date"]
        billable_project_ids = tool_input.get("billable_project_ids", [])

        # Get time logs
        search_params = {
            "date_from": start_date,
            "date_to": end_date
        }

        if scope_type == "employee" and scope_id:
            search_params["employee_id"] = scope_id
        elif scope_type == "project" and scope_id:
            search_params["project_id"] = scope_id

        time_logs_result = self.base_executor.execute("time_search", search_params)
        if "error" in time_logs_result:
            return {"error": f"Failed to get time logs: {time_logs_result['error']}"}

        time_logs = time_logs_result.get("time_logs", [])

        billable_hours = 0.0
        non_billable_hours = 0.0

        for log in time_logs:
            project_id = log.get("project_id", "")
            hours = log.get("hours", 0)

            # Determine if billable
            is_billable = False
            if billable_project_ids:
                is_billable = project_id in billable_project_ids
            else:
                # Check project metadata (if available)
                # For now, assume projects with 'billable' in name are billable
                is_billable = "billable" in project_id.lower()

            if is_billable:
                billable_hours += hours
            else:
                non_billable_hours += hours

        total_hours = billable_hours + non_billable_hours
        utilization_rate = (billable_hours / total_hours * 100) if total_hours > 0 else 0

        return {
            "scope_type": scope_type,
            "scope_id": scope_id,
            "period": {"start_date": start_date, "end_date": end_date},
            "total_hours": round(total_hours, 2),
            "billable_hours": round(billable_hours, 2),
            "non_billable_hours": round(non_billable_hours, 2),
            "utilization_rate_percentage": round(utilization_rate, 2),
            "utilization_status": self._get_utilization_status(utilization_rate)
        }

    def _get_utilization_status(self, rate: float) -> str:
        """Get utilization status message."""
        if rate > 80:
            return "excellent"
        elif rate > 60:
            return "good"
        elif rate > 40:
            return "moderate"
        else:
            return "low"
