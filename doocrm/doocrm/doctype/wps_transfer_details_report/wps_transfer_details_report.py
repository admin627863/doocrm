import frappe
from frappe import _
from frappe.utils import get_first_day, get_last_day
import calendar

def execute(filters=None):
    filters = frappe._dict(filters or {})
    if not filters.month or not filters.year:
        frappe.throw(_("Month and Year are required filters"))

    columns = get_columns()
    data = get_data(filters)

    # Sort by numeric part of employee ID before ":"
    data.sort(key=lambda row: int(row.get("id", 0)))
    return columns, data


def get_columns():
    return [
        {"label": _("ID"), "fieldname": "id", "fieldtype": "Int", "width": 60},
        {"label": _("Emp.ID"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 120, "hidden": 1},
        {"label": _("Emp MOL ID"), "fieldname": "custom_emp_mol_id", "fieldtype": "Data", "width": 120},
        {"label": _("Emp Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 150},
        {"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 150},
        {"label": _("Emirates"), "fieldname": "custom_company_emirates", "fieldtype": "Data", "width": 150},
        {"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 150},
        {"label": "Section", "fieldname": "custom_section", "fieldtype": "Data", "width": 120},
        {"label": "Division", "fieldname": "custom_division", "fieldtype": "Data", "width": 120},
        {"label": _("Position"), "fieldname": "designation", "fieldtype": "Data", "width": 150},
        {"label": _("Bank"), "fieldname": "bank_name", "fieldtype": "Data", "width": 150},
        {"label": _("IBAN"), "fieldname": "iban", "fieldtype": "Data", "width": 200},
        {"label": _("SwiftCode"), "fieldname": "custom_routing_code", "fieldtype": "Data", "width": 150},
        {"label": _("Payment Type"), "fieldname": "payment_type", "fieldtype": "Data", "width": 100},
        {"label": _("Working Days"), "fieldname": "days", "fieldtype": "Int", "width": 80},
        {"label": _("Paid Leaves"), "fieldname": "paid_leaves", "fieldtype": "Int", "width": 100},
        {"label": _("Total Days"), "fieldname": "total_days", "fieldtype": "Int", "width": 100},
        {"label": _("Basic Salary"), "fieldname": "monthly_base", "fieldtype": "Currency", "width": 120},
        {"label": _("House Allowance"), "fieldname": "monthly_variable", "fieldtype": "Currency", "width": 120},
        {"label": _("Transportation Allowance"), "fieldname": "monthly_v1", "fieldtype": "Currency", "width": 120},
        {"label": _("Other Allowances"), "fieldname": "monthly_v2", "fieldtype": "Currency", "width": 120},
        {"label": _("Fix.Overtime Allowance"), "fieldname": "monthly_custom_fix_overtime_allowance", "fieldtype": "Currency", "width": 150},
        {"label": _("Package"), "fieldname": "total_salary", "fieldtype": "Currency", "width": 150},
                {"label": _("Monthly Basic Salary"), "fieldname": "base", "fieldtype": "Currency", "width": 120},
        {"label": _("Monthly House Allowance"), "fieldname": "variable", "fieldtype": "Currency", "width": 120},
        {"label": _("Monthly Transportation Allowance"), "fieldname": "v1", "fieldtype": "Currency", "width": 120},
        {"label": _("Monthly Other Allowances"), "fieldname": "v2", "fieldtype": "Currency", "width": 120},
        {"label": _("Monthly Fix.Overtime Allowance"), "fieldname": "custom_fix_overtime_allowance", "fieldtype": "Currency", "width": 150},
        {"label": _("Variable Allowances"), "fieldname": "variable_allow", "fieldtype": "Currency", "width": 120},
        {"label": _("Bonus/Commission"), "fieldname": "bonus", "fieldtype": "Currency", "width": 120},
        {"label": _("Overtime Amount"), "fieldname": "overtime", "fieldtype": "Currency", "width": 120},
        {"label": _("Leave Encashment"), "fieldname": "encashment", "fieldtype": "Currency", "width": 120},
        {"label": _("Total Monthly Salary"), "fieldname": "monthly_salary", "fieldtype": "Currency", "width": 120},
        {"label": _("Paid Vacation Internal"), "fieldname": "paid_vacation", "fieldtype": "Currency", "width": 120},
        {"label": _("Paid Vacation External"), "fieldname": "paid_vacation_ex", "fieldtype": "Currency", "width": 120},
        {"label": _("Advance Payment"), "fieldname": "advance_payment", "fieldtype": "Currency", "width": 120},
        {"label": _("Loan"), "fieldname": "loan", "fieldtype": "Currency", "width": 120},
        {"label": _("Fixed Deduction"), "fieldname": "fixed_deducation", "fieldtype": "Currency", "width": 120},
        {"label": _("Variable Deduction"), "fieldname": "variable_deducation", "fieldtype": "Currency", "width": 120},
        {"label": _("Unpaid Vacation"), "fieldname": "unpaid_vacation", "fieldtype": "Currency", "width": 120, "hidden": 1},
        {"label": _("Pension"), "fieldname": "pension", "fieldtype": "Currency", "width": 120},
        {"label": _("Net Pay"), "fieldname": "net_salary", "fieldtype": "Currency", "width": 120},
    ]
def get_data(filters):
    month_num = list(calendar.month_name).index(filters.month)
    year = int(filters.year)
    from_date = get_first_day(f"{year}-{month_num:02d}-01")
    to_date = get_last_day(from_date)

    # 🔧 Add dates to filters dict
    filters["from_date"] = from_date
    filters["to_date"] = to_date
    conditions = ["ss.start_date >= %(from_date)s", "ss.end_date <= %(to_date)s"]
    
    if filters.get("branch"):
        conditions.append("emp.branch = %(branch)s")
    if filters.get("custom_division"):
        conditions.append("emp.custom_division = %(custom_division)s")
    if filters.get("department"):
        conditions.append("emp.department = %(department)s")
    if filters.get("designation"):
        conditions.append("emp.designation = %(designation)s")
    if filters.get("employee"):
        conditions.append("ss.employee = %(employee)s")
    employee_status = filters.get("employee_status")

    if employee_status == "Active":
        conditions.append("emp.status = 'Active'")
        conditions.append("emp.relieving_date IS NULL")
    elif employee_status == "Relieved":
        conditions.append("emp.status = 'Active'")
        conditions.append("emp.relieving_date IS NOT NULL")
    elif employee_status == "All":
        # Only employees with status "Active", regardless of relieving date
        conditions.append("emp.status = 'Active'")

    where_clause = " AND ".join(conditions)
    # frappe.msgprint(f"Employee Status: {employee_status}")
    # frappe.msgprint(f"WHERE clause: {where_clause}")
    slips = frappe.db.sql(f"""
        SELECT 
            ss.name, ss.employee, ss.employee_name, ss.branch, ss.gross_pay, ss.net_pay, 
            ss.start_date, ss.end_date, ss.payment_days, ss.paid_leaves,  ss.total_working_days, ss.absent_days,
             sa.custom_total, sa.base AS monthly_base, sa.variable AS monthly_variable,
        sa.v1 AS monthly_v1, sa.v2 AS monthly_v2, sa.custom_fix_overtime_allowance AS monthly_custom_fix_overtime_allowance,
            emp.custom_emp_mol_id, emp.custom_company_emirates, emp.bank_name, 
            emp.iban, emp.custom_routing_code, emp.custom_section, emp.custom_division,
            emp.department, emp.designation, emp.status
        FROM `tabSalary Slip` ss
        JOIN `tabEmployee` emp ON emp.name = ss.employee
        LEFT JOIN `tabSalary Structure Assignment` sa 
            ON sa.employee = ss.employee 
            AND sa.from_date <= ss.end_date
        WHERE {where_clause}
        ORDER BY ss.employee, ss.end_date DESC
    """, values=filters, as_dict=True)
# slips = frappe.db.sql(f"""
#     SELECT 
#         ss.name, ss.employee, ss.employee_name, ss.branch, ss.gross_pay, ss.net_pay, 
#         ss.start_date, ss.end_date, ss.payment_days, ss.paid_leaves, ss.total_working_days, ss.absent_days,
#         sa.custom_total, sa.base AS monthly_base, sa.variable AS monthly_variable,
#         sa.v1 AS monthly_v1, sa.v2 AS monthly_v2, sa.custom_fix_overtime_allowance AS monthly_custom_fix_overtime_allowance,
#         emp.custom_emp_mol_id, emp.custom_company_emirates, emp.bank_name, 
#         emp.iban, emp.custom_routing_code, emp.custom_section, emp.custom_division,
#         emp.department, emp.designation, emp.status
#     FROM `tabSalary Slip` ss
#     JOIN `tabEmployee` emp 
#         ON emp.name = ss.employee
#     LEFT JOIN `tabSalary Structure Assignment` sa
#         ON sa.name = (
#             SELECT name
#             FROM `tabSalary Structure Assignment`
#             WHERE employee = ss.employee
#               AND from_date <= ss.end_date
#             ORDER BY from_date DESC
#             LIMIT 1
#         )
#     WHERE {where_clause}
#     ORDER BY ss.employee, ss.end_date DESC
# """, values=filters, as_dict=True)
    slip_map = {}
    for slip in slips:
        slip["components"] = frappe.db.get_all(
            "Salary Detail", filters={"parent": slip.name}, fields=["salary_component", "amount"]
        )
        slip_map.setdefault(slip.employee, []).append(slip)

    data = []
    for emp, emp_slips in slip_map.items():
        latest = emp_slips[0]

        # Fetch the Employee document to access its fields like custom_division
        employee_doc = frappe.get_doc("Employee", emp)

        row = {
            "id": int(''.join(filter(str.isdigit, emp))) if emp else 0,
            "employee": emp,
            "custom_division": employee_doc.custom_division,  # Access the custom_division from Employee
            "custom_section": employee_doc.custom_section,  # Access the custom_section from Employee
            "custom_emp_mol_id": latest.custom_emp_mol_id,
            "employee_name": latest.employee_name,
            "branch": latest.branch,
            "custom_company_emirates": latest.custom_company_emirates,
            "department": latest.department,
            "designation": latest.designation,
            "bank_name": latest.bank_name,
            "iban": latest.iban,
            "custom_routing_code": latest.custom_routing_code,
            "payment_type": "WPS",
            "days": (latest.payment_days or 0) - (latest.paid_leaves or 0),
            "total_days": latest.total_working_days,
            "paid_leaves": latest.paid_leaves,
            "status": latest.status,
            "monthly_base": latest.monthly_base or 0,
            "monthly_variable": latest.monthly_variable or 0,
            "monthly_v1": latest.monthly_v1 or 0,
            "monthly_v2": latest.monthly_v2 or 0,
            "monthly_custom_fix_overtime_allowance": latest.monthly_custom_fix_overtime_allowance or 0,
        }
        # row.update(prepare_salary_fields(emp_slips))
        row.update(prepare_salary_fields([latest]))  # Only pass latest slip

        data.append(row)

    return data


def prepare_salary_fields(slips):
    summary = {
        "base": 0, "variable": 0, "v1": 0, "v2": 0, "custom_fix_overtime_allowance": 0,
        "variable_allow": 0, "bonus": 0, "overtime": 0, "encashment": 0,
        "monthly_salary": 0,  # Initialize first
        "loan": 0, "advance_payment": 0, "fixed_deducation": 0, 
        "variable_deducation": 0, "unpaid_vacation": 0, "paid_vacation": 0, "paid_vacation_ex": 0,
        "pension": 0, "net_salary": sum(slip.net_pay or 0 for slip in slips),
        "total_salary": sum((getattr(slip, "custom_total", 0) or 0) for slip in slips)
    }

    mapping = {
        "base": ["basic salary"],
        "variable": ["house allowance"],
        "v1": ["transportation allowance"],
        "v2": ["other allowance"],
        "custom_fix_overtime_allowance": ["fix overtime allowance", "fixed overtime allowance"],
        "variable_allow": ["variable allowance"],
        "bonus": ["bonus", "commission"],
        "overtime": ["overtime amount", "overtime amt"],
        "encashment": ["leave encashment"],
        "loan": ["loan repayment"],
        "advance_payment": ["advance payment"],
        "fixed_deducation": ["fixed deduction"],
        "variable_deducation": ["variable deduction"],
        "unpaid_vacation": ["unpaid vacation"],
        "paid_vacation_ex": ["paid vacation external"],
        "paid_vacation": ["paid vacation internal"],
        "pension": ["pension"]
    }

    for slip in slips:
        for comp in slip.components:
            cname = comp.salary_component.lower()
            for field, keys in mapping.items():
                if any(k in cname for k in keys):
                    summary[field] += comp.amount
                    break

    # ✅ Now update monthly_salary AFTER paid_vacation is populated
    summary["monthly_salary"] = (
        sum(slip.gross_pay or 0 for slip in slips) - summary["paid_vacation"]
    )

    return summary
