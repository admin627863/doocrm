import io
import json
import frappe
from frappe.model.document import Document
from frappe.utils import get_datetime
from openpyxl import Workbook


class EmployeeTimesheetImportTool(Document):
    pass


@frappe.whitelist()
def get_employees(from_datetime=None):
    filters = {"status": "Active"}

    if from_datetime:
        try:
            dt = get_datetime(from_datetime)
            filters["date_of_joining"] = ["<=", dt.date()]
        except Exception:
            pass

    return frappe.get_list(
        "Employee",
        fields=["name", "employee_name"],
        filters=filters,
        order_by="employee_name",
    )


@frappe.whitelist()
def download_template(from_datetime, to_datetime=None, project=None, employees=None):
    if isinstance(employees, str):
        employees = json.loads(employees or "[]")

    if not employees:
        frappe.throw("Please select at least one Employee")

    # ✅ REMOVED to_datetime validation
    if not from_datetime or not project:
        frappe.throw("From Datetime and Project are required")

    emp_rows = frappe.get_list(
        "Employee",
        filters={"name": ["in", employees]},
        fields=["name", "employee_name", "company"],
        order_by="employee_name",
    )

    wb = Workbook()
    ws = wb.active
    ws.title = "Timesheet Import"

    ws.append([
        "Series",
        "Company",
        "Employee",
        "Employee Name",
        "Project",
        "Project (Time Sheets)",
        "Activity Type (Time Sheets)",
        "From Time (Time Sheets)",
        "To Time (Time Sheets)",
        "OT Hours",
        "Hrs (Time Sheets)",
    ])

    for e in emp_rows:
        ws.append([
            "TS-.YYYY.-",          # default series
            e.company or "",
            e.name,
            e.employee_name,
            project,
            project,               # ✅ Project (Time Sheets) same as Project
            "Overtime",            # default activity
            from_datetime,
            to_datetime or "",     # ✅ optional now
            0,
            8,
        ])

    out = io.BytesIO()
    wb.save(out)
    content = out.getvalue()

    filename = f"timesheet_template_{frappe.utils.now_datetime().strftime('%Y%m%d_%H%M%S')}.xlsx"

    file_doc = frappe.get_doc({
        "doctype": "File",
        "file_name": filename,
        "is_private": 0,
        "content": content,
    })
    file_doc.save(ignore_permissions=True)

    return {"file_url": file_doc.file_url}