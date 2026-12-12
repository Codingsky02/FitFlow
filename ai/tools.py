
from google.genai import types

from services.ai_analytics_service import (
    get_dashboard_summary,
    get_active_member_count,
    get_active_trainer_count,
    get_active_membership_count,
    get_active_plan_count,
    get_membership_status_summary,
    get_personal_training_summary,
    get_today_attendance_summary,
    get_current_month_financial_summary,
)

from services.financial_analytics_service import (
    get_monthly_financial_summary as financial_summary,
    get_last_six_months_financial_data,
    get_monthly_expense_breakdown,
)


# ============================================================
# TOOL DECLARATIONS
# ============================================================

FUNCTION_DECLARATIONS = [

    types.FunctionDeclaration(
        name="get_dashboard_summary",
        description="Get the complete FitFlow gym dashboard analytics.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_active_member_count",
        description="Get the total number of active gym members.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_active_trainer_count",
        description="Get the total number of active gym trainers.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_active_membership_count",
        description="Get the number of active memberships.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_active_plan_count",
        description="Get the number of active membership plans.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_membership_status_summary",
        description="Get membership counts grouped by status: pending, active, expired, frozen and cancelled.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_personal_training_summary",
        description="Get personal training subscription and session statistics grouped by status.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_today_attendance_summary",
        description="Get today's total gym check-ins.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_current_month_financial_summary",
        description="Get current month's revenue, expenses and net profit.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_monthly_financial_summary",
        description="Get revenue, expenses and net profit for a specified year and month.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "year": {
                    "type": "integer",
                    "description": "Four-digit year, for example 2026."
                },
                "month": {
                    "type": "integer",
                    "description": "Month number from 1 to 12."
                },
            },
            "required": ["year", "month"],
        },
    ),

    types.FunctionDeclaration(
        name="get_last_six_months_financial_data",
        description="Get revenue and expenses for the last six months.",
        parameters_json_schema={
            "type": "object",
            "properties": {},
        },
    ),

    types.FunctionDeclaration(
        name="get_monthly_expense_breakdown",
        description="Get expense totals grouped by category for a specified month.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "year": {
                    "type": "integer",
                    "description": "Four-digit year."
                },
                "month": {
                    "type": "integer",
                    "description": "Month number from 1 to 12."
                },
            },
            "required": ["year", "month"],
        },
    ),
]


# Gemini tool configuration
FITFLOW_TOOLS = [
    types.Tool(
        function_declarations=FUNCTION_DECLARATIONS
    )
]


# ============================================================
# ALLOWLIST
# ============================================================

TOOL_FUNCTIONS = {
    "get_dashboard_summary": get_dashboard_summary,
    "get_active_member_count": get_active_member_count,
    "get_active_trainer_count": get_active_trainer_count,
    "get_active_membership_count": get_active_membership_count,
    "get_active_plan_count": get_active_plan_count,
    "get_membership_status_summary": get_membership_status_summary,
    "get_personal_training_summary": get_personal_training_summary,
    "get_today_attendance_summary": get_today_attendance_summary,
    "get_current_month_financial_summary": get_current_month_financial_summary,
    "get_last_six_months_financial_data": get_last_six_months_financial_data,
}


# ============================================================
# TOOL EXECUTION
# ============================================================

def execute_tool(name: str, args: dict | None = None):

    if name not in {
        *TOOL_FUNCTIONS,
        "get_monthly_financial_summary",
        "get_monthly_expense_breakdown",
    }:
        raise ValueError(f"Unknown or unauthorized tool: {name}")

    if args is None:
        args = {}

    if not isinstance(args, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    # Tools that require no arguments
    if name in TOOL_FUNCTIONS:

        if args:
            raise ValueError(f"{name} does not accept arguments.")

        return TOOL_FUNCTIONS[name]()

    # Tools requiring year and month
    if set(args.keys()) != {"year", "month"}:
        raise ValueError("Both year and month are required.")

    year = args["year"]
    month = args["month"]

    # bool is a subclass of int in Python, so reject it explicitly.
    if type(year) is not int or type(month) is not int:
        raise ValueError("Year and month must be integers.")

    if not 2000 <= year <= 2100:
        raise ValueError("Year must be between 2000 and 2100.")

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    if name == "get_monthly_financial_summary":

        data = financial_summary(year, month)

        return {
            "year": int(data["year"]),
            "month": int(data["month"]),
            "revenue": float(data["revenue"]),
            "expenses": float(data["expenses"]),
            "net_profit": float(data["net_profit"]),
        }

    if name == "get_monthly_expense_breakdown":

        return get_monthly_expense_breakdown(year, month)

    raise ValueError("Tool execution failed.")
