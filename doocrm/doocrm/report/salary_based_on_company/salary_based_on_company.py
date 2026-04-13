import frappe
from frappe import _
from frappe.utils import flt

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     salary_slips = get_salary_slips(filters)
#     # if not salary_slips:
#     #     frappe.msgprint("No salary slips found for the selected filters.")
#     #     return get_columns(), []

#     employees = [ss.employee for ss in salary_slips]
#     emp_salary = get_employee_salary_assignment(employees)

#     summary_map = {}
#     processed_employees = {}

#     for ss in salary_slips:
#         emp = ss.employee
#         comp = ss.company

#         summary = summary_map.setdefault(comp, {
#             "company": comp,
#             "employee_count": 0,
#             "monthly_salary": 0.0,
#             "net_pay": 0.0,
#         })

#         if comp not in processed_employees:
#             processed_employees[comp] = set()

#         if emp not in processed_employees[comp]:
#             processed_employees[comp].add(emp)
#             monthly = flt(emp_salary.get(emp, 0))
#             summary["employee_count"] += 1
#             summary["monthly_salary"] += monthly

#         summary["net_pay"] += flt(ss.net_pay)

#     # Calculate difference
#     for summary in summary_map.values():
#         summary["difference"] = summary["monthly_salary"] - summary["net_pay"]

#     return get_columns(), list(summary_map.values())

def execute(filters=None):
    if not filters:
        filters = {}

    # Get all employees with latest salary structure assignment
    emp_salary_map, emp_company_map = get_latest_employee_salaries(filters)

    # Get net pay from salary slips (if any)
    salary_slips = get_salary_slips(filters)
    net_pay_map = {}
    for ss in salary_slips:
        key = (ss.company, ss.employee)
        net_pay_map[key] = net_pay_map.get(key, 0) + flt(ss.net_pay)

    summary_map = {}

    for emp, monthly_salary in emp_salary_map.items():
        comp = emp_company_map.get(emp)
        if not comp:
            continue

        summary = summary_map.setdefault(comp, {
            "company": comp,
            "employee_count": 0,
            "monthly_salary": 0.0,
            "net_pay": 0.0,
        })

        summary["employee_count"] += 1
        summary["monthly_salary"] += monthly_salary
        summary["net_pay"] += net_pay_map.get((comp, emp), 0.0)

    # Calculate difference
    for summary in summary_map.values():
        summary["difference"] = summary["monthly_salary"] - summary["net_pay"]

    return get_columns(), list(summary_map.values())

def get_columns():
    return [
        {"label": _("Company"), "fieldname": "company", "fieldtype": "Data", "width": 400},
        {"label": _("Total Employees"), "fieldname": "employee_count", "fieldtype": "Int", "width": 200},
        {"label": _("Monthly Salary"), "fieldname": "monthly_salary", "fieldtype": "Currency", "options": "currency", "width": 200},
        {"label": _("Paid Salary"), "fieldname": "net_pay", "fieldtype": "Currency", "options": "currency", "width": 200},
        {"label": _("Difference"), "fieldname": "difference", "fieldtype": "Currency", "options": "currency", "width": 200},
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


def get_employee_salary_assignment(employee_list):
    if not employee_list:
        return {}

    ssa = frappe.qb.DocType("Salary Structure Assignment")
    rows = frappe.qb.from_(ssa).select(ssa.employee, ssa.custom_total_salary, ssa.from_date)\
        .where(ssa.employee.isin(employee_list))\
        .where(ssa.docstatus == 1)\
        .orderby(ssa.from_date, order=frappe.qb.desc).run(as_dict=True)

    latest = {}
    for r in rows:
        if r["employee"] not in latest:
            latest[r["employee"]] = flt(r.get("custom_total_salary"))

    return latest

def get_latest_employee_salaries(filters):
    ssa = frappe.qb.DocType("Salary Structure Assignment")
    emp = frappe.qb.DocType("Employee")

    query = (
        frappe.qb.from_(ssa)
        .join(emp).on(emp.name == ssa.employee)
        .select(ssa.employee, ssa.custom_total_salary, ssa.from_date, emp.company)
        .where(ssa.docstatus == 1)
        .where(emp.status == "Active")  # ✅ Only active employees
    )

    if filters.get("company"):
        query = query.where(emp.company == filters["company"])
    if filters.get("employee"):
        query = query.where(ssa.employee == filters["employee"])

    query = query.orderby(ssa.from_date, order=frappe.qb.desc)

    rows = query.run(as_dict=True)

    emp_salary_map = {}
    emp_company_map = {}

    for r in rows:
        emp = r["employee"]
        if emp not in emp_salary_map:
            emp_salary_map[emp] = flt(r.get("custom_total_salary"))
            emp_company_map[emp] = r["company"]

    return emp_salary_map, emp_company_map
