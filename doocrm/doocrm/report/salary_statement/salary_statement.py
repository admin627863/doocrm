import frappe
from frappe import _
from frappe.utils import flt
def execute(filters=None):
    if not filters:
        filters = {}

    salary_slips = get_salary_slips(filters)
    if not salary_slips:
        frappe.msgprint("No salary slips found for the selected filters.")
        return get_columns(), []

    # Debug: List salary slips used
    # frappe.msgprint(title="Salary Slips Found", msg="<br>".join([
    #     f"{ss.name} - {ss.employee} ({ss.company})" for ss in salary_slips
    # ]), indicator="blue")

    employees = [ss.employee for ss in salary_slips]
    emp_details = get_employee_details(employees)
    emp_salary = get_employee_salary_assignment(employees)
    slip_comps = get_salary_slip_components(salary_slips)

    summary_map = {}
    processed_employees = {}

    for ss in salary_slips:
        emp = ss.employee
        comp = ss.company
        emp_info = emp_details.get(emp, {})
        comps = slip_comps.get(ss.name, {})

        # Debug: Show components used per slip
        # frappe.msgprint(title=f"Slip: {ss.name}", msg=f"Components: {comps}", indicator="green")

        summary = summary_map.setdefault(comp, {
            "company": comp, "employee_count": 0,
            "monthly_salary": 0.0, "salary_per_day": 0.0,
            "ot_hours": 0.0, "ot_amount": 0.0,
            "additional": 0.0, "absent_days": 0.0,
            "absent_amount": 0.0, "other_deductions": 0.0,
            "eps": 0.0, "gross_pay": 0.0, "deductions": 0.0,
            "net_pay": 0.0, "bank": 0.0, "cash": 0.0,
            "exchange": 0.0, "bank_transfer": 0.0
        })

        if comp not in processed_employees:
            processed_employees[comp] = set()

        if emp not in processed_employees[comp]:
            processed_employees[comp].add(emp)
            basic = flt(comps.get("Basic", 0))
            hra = flt(comps.get("House Rent Allowance", 0))
            transport_allowance = flt(comps.get("Transport Allowance", 0))
            other_allowance = flt(comps.get("Other Allowance", 0))

            monthly = basic + hra + transport_allowance + other_allowance
            summary["employee_count"] += 1
            summary["monthly_salary"] += monthly
            summary["salary_per_day"] += monthly * 12 / 365

            # EPS logic: Only for employees who have "EPS Deduction" in their salary components
        if "EPS Deduction" in comps:
            salary_base = flt(emp_salary.get(emp, 0))
            eps_amount = salary_base * 0.235
            summary["eps"] += eps_amount
            # frappe.msgprint(f"Employee: {emp}, EPS Applied: {eps_amount}")


        structure_hours = extract_hours_from_structure(emp_info.get("custom_salary_structure"))
        extra_ot = structure_hours * flt(ss.custom_holiday_days or 0)
        ot_hours = flt(ss.total_working_hours or 0) + extra_ot
        ot_amt = flt(comps.get("Overtime Amt", 0))
        additional = flt(comps.get("Bonus & Allowance", 0))
        absent_amount = flt(comps.get("Absence Deduction (Full)", 0))
        total_ded = flt(ss.total_deduction)

        summary["ot_hours"] += ot_hours
        summary["ot_amount"] += ot_amt
        summary["additional"] += additional
        summary["absent_days"] += flt(ss.absent_days or 0) + flt(ss.leave_without_pay or 0)
        summary["absent_amount"] += absent_amount
        summary["other_deductions"] += total_ded - absent_amount
        summary["gross_pay"] += flt(ss.gross_pay)
        summary["deductions"] += total_ded

        net = (ot_amt + additional) - total_ded
        summary["net_pay"] += net

        net_actual = flt(ss.net_pay)
        if emp_info.get("custom_is_exchange"):
            summary["exchange"] += net_actual
        elif emp_info.get("salary_mode") == "Bank":
            if comp in ["ILAJ Services Fzco", "Sun and Sand Developers Fzco"]:
                summary["bank_transfer"] += net_actual
            else:
                summary["bank"] += net_actual
        elif emp_info.get("salary_mode") == "Cash":
            summary["cash"] += net_actual

    # 🔍 Debug Output: Show final values per company
    # for comp, values in summary_map.items():
    #     frappe.msgprint(title=f"Company Summary: {comp}", msg=str(values), indicator="orange")

    return get_columns(), list(summary_map.values())

def get_columns():
    return [
        {"label": _("Company"), "fieldname": "company", "fieldtype": "Data", "width": 200},
        {"label": _("Monthly Salary"), "fieldname": "monthly_salary", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Total Employees"), "fieldname": "employee_count", "fieldtype": "Int", "width": 100},
        {"label": _("Salary per Day"), "fieldname": "salary_per_day", "fieldtype": "Currency", "options": "currency", "width": 120, "hidden":1},
        {"label": _("OT Hours"), "fieldname": "ot_hours", "fieldtype": "Float", "width": 100, "hidden":1},
        {"label": _("OT Amount"), "fieldname": "ot_amount", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Any Other Additional"), "fieldname": "additional", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("No. Days Absent"), "fieldname": "absent_days", "fieldtype": "Float", "width": 100,  "hidden":1},
        {"label": _("Absent Amount"), "fieldname": "absent_amount", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Other Deductions"), "fieldname": "other_deductions", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Gross Pay"), "fieldname": "gross_pay", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Total Deductions"), "fieldname": "deductions", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Bank"), "fieldname": "bank", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Bank Transfer"), "fieldname": "bank_transfer", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Cash"), "fieldname": "cash", "fieldtype": "Currency", "options": "currency", "width": 120, "hidden": 1},
        {"label": _("Exchange"), "fieldname": "exchange", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Pension /Including Company"), "fieldname": "eps", "fieldtype": "Currency", "options": "currency", "width": 120},
        {"label": _("Net Pay"), "fieldname": "net_pay", "fieldtype": "Currency", "options": "currency", "width": 140},
    ]



def get_salary_slips(filters):
    ss = frappe.qb.DocType("Salary Slip")
    q = frappe.qb.from_(ss).select(ss.star)
    mapping = {"Draft": 0, "Submitted": 1, "Cancelled": 2}
    if filters.get("docstatus") in mapping:
        q = q.where(ss.docstatus == mapping[filters.get("docstatus")])
    if filters.get("from_date"):
        q = q.where(ss.start_date >= filters.get("from_date"))
    if filters.get("to_date"):
        q = q.where(ss.end_date <= filters.get("to_date"))
    if filters.get("company"):
        q = q.where(ss.company == filters.get("company"))
    if filters.get("employee"):
        q = q.where(ss.employee == filters.get("employee"))
    return q.run(as_dict=1)


def get_employee_details(employee_list):
    if not employee_list:
        return {}
    emp = frappe.qb.DocType("Employee")
    res = frappe.qb.from_(emp).select(emp.name, emp.salary_mode, emp.custom_is_exchange, emp.custom_salary_structure).where(emp.name.isin(employee_list)).run(as_dict=True)
    return {r["name"]: r for r in res}


def get_employee_salary_assignment(employee_list):
    if not employee_list:
        return {}
    ssa = frappe.qb.DocType("Salary Structure Assignment")
    rows = frappe.qb.from_(ssa).select(ssa.employee, ssa.custom_total_salary, ssa.from_date)\
        .where(ssa.employee.isin(employee_list)).where(ssa.docstatus == 1).orderby(ssa.from_date, order=frappe.qb.desc).run(as_dict=True)
    latest = {}
    for r in rows:
        if r["employee"] not in latest:
            latest[r["employee"]] = flt(r.get("custom_total_salary"))
    return latest


def get_salary_slip_components(salary_slips):
    sd = frappe.qb.DocType("Salary Detail")
    parents = [ss.name for ss in salary_slips]
    rows = frappe.qb.from_(sd).select(sd.parent, sd.salary_component, sd.amount).where(sd.parent.isin(parents)).run(as_dict=True)
    comp_map = {}
    for r in rows:
        comp_map.setdefault(r["parent"], {}).setdefault(r["salary_component"], flt(r["amount"]))
    return comp_map


def extract_hours_from_structure(value):
    """Return predefined hour values based on known custom_salary_structure labels"""
    if value == "Office Staff(9Hours)":
        return 9.0
    elif value == "FM Group1(12Hours)":
        return 12.0
    elif value == "FM Group2(10.5Hours)":
        return 10.5
    elif value == "Site Workers (10Hours)":
        return 10.0
    elif value == "Security Staff(12Hours)":
        return 12.0
    elif value == "Cafe Staff(10Hours)":
        return 10.0
    else:
        return 0.0  # Default if value doesn't match any known structure
