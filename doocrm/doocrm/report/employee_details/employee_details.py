import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        {"label": "ID", "fieldname": "id", "fieldtype": "Int", "width": 60},
        {"label": "Emp ID", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 120, "hidden" : 1},
        {"label": "Full Name", "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 100, },
        {"label": "Gender", "fieldname": "gender", "fieldtype": "Data", "width": 80},
        {"label": "Nationality", "fieldname": "custom_country", "fieldtype": "Data", "width": 120},
        {"label": "Race", "fieldname": "custom_race", "fieldtype": "Data", "width": 120},
        {"label": "Date of Birth", "fieldname": "date_of_birth", "fieldtype": "Date", "width": 100},
        {"label": "Age", "fieldname": "custom_age", "fieldtype": "Int", "width": 80},
        {"label": "Date of Joining", "fieldname": "date_of_joining", "fieldtype": "Date", "width": 100},
        {"label": "Years of Experience", "fieldname": "custom_years_of_experience", "fieldtype": "Int", "width": 100},
        {"label": "Experience Band", "fieldname": "custom_experience_band", "fieldtype": "Data", "width": 120},
        {"label": "Branch", "fieldname": "branch", "fieldtype": "Data", "width": 120},
        {"label": "Company Emirates", "fieldname": "custom_company_emirates", "fieldtype": "Data", "width": 120},
        {"label": "Section", "fieldname": "custom_section", "fieldtype": "Data", "width": 120},
        {"label": "Division", "fieldname": "custom_division", "fieldtype": "Data", "width": 120},
        {"label": "Department", "fieldname": "department", "fieldtype": "Data", "width": 120},
        {"label": "Position", "fieldname": "designation", "fieldtype": "Data", "width": 120},
        {"label": "Reports To", "fieldname": "reports_to", "fieldtype": "Link", "options": "Employee", "width": 120},
        {"label": "Email", "fieldname": "prefered_email", "fieldtype": "Data", "width": 160},
        {"label": "Phone", "fieldname": "cell_number", "fieldtype": "Data", "width": 120},
        {"label": "Marital Status", "fieldname": "marital_status", "fieldtype": "Data", "width": 120},
        {"label": "Religion", "fieldname": "custom_religion", "fieldtype": "Data", "width": 120},
        {"label": "Blood Group", "fieldname": "blood_group", "fieldtype": "Data", "width": 120},
        {"label": "Height", "fieldname": "custom_height", "fieldtype": "Data", "width": 100},
        {"label": "Weight", "fieldname": "custom_weight", "fieldtype": "Data", "width": 100},
        {"label": "Insurance Plan", "fieldname": "custom_insurance_plan", "fieldtype": "Data", "width": 150},
        {"label": "Dependencies", "fieldname": "custom_dependents", "fieldtype": "Int", "width": 100},
        {"label": "Insurance Cost", "fieldname": "custom_insurance_cost", "fieldtype": "Currency", "width": 120},
        {"label": "Insurance Expiry Date", "fieldname": "custom_insurance_expiry", "fieldtype": "Date", "width": 120},
        {"label": "Emirates ID", "fieldname": "emirates_id_number", "fieldtype": "Data", "width": 160},
        {"label": "Emirates ID Expiry", "fieldname": "emirates_id_expiry_date", "fieldtype": "Date", "width": 120},
        {"label": "Passport No", "fieldname": "passport_number", "fieldtype": "Data", "width": 160},
        {"label": "Passport Expiry", "fieldname": "passport_expiry_date", "fieldtype": "Date", "width": 120},
        {"label": "Visa No", "fieldname": "visa_number", "fieldtype": "Data", "width": 160},
        {"label": "Visa Expiry", "fieldname": "visa_expiry_date", "fieldtype": "Date", "width": 120},
        {"label": "Work Permit No", "fieldname": "work_permit_number", "fieldtype": "Data", "width": 160},
        {"label": "Work Permit Expiry", "fieldname": "work_permit_expiry_date", "fieldtype": "Date", "width": 120},
        {"label": "Contract Start Date", "fieldname": "custom_contract_start", "fieldtype": "Date", "width": 120},
        {"label": "Contract End Date", "fieldname": "custom_contract_end", "fieldtype": "Date", "width": 120},
        {"label": "Staff Accommodation", "fieldname": "custom_staff_accommodation", "fieldtype": "Data", "width": 100},
        {"label": "Monthly Cost", "fieldname": "custom_monthly_cost", "fieldtype": "Currency", "width": 100},
        {"label": "Yearly Cost", "fieldname": "custom_yearly_cost", "fieldtype": "Currency", "width": 100},
        {"label": "Basic Salary", "fieldname": "base", "fieldtype": "Currency", "width": 120},
        {"label": "House Allowance", "fieldname": "variable", "fieldtype": "Currency", "width": 120},
        {"label": "Transportation", "fieldname": "v1", "fieldtype": "Currency", "width": 120},
        {"label": "Other Allowance", "fieldname": "v2", "fieldtype": "Currency", "width": 120},
        {"label": "Fix OT Allowance", "fieldname": "custom_fix_overtime_allowance", "fieldtype": "Currency", "width": 120},
        {"label": "Total Salary", "fieldname": "custom_total", "fieldtype": "Currency", "width": 120},
        {"label": "Mol Category", "fieldname": "custom_mol_category", "fieldtype": "Data", "width": 120},
        {"label": "Mol Id", "fieldname": "custom_mol_id", "fieldtype": "Data", "width": 120},
        {"label": "Bank Name", "fieldname": "bank_name", "fieldtype": "Data", "width": 140},
        {"label": "IBAN No", "fieldname": "iban_number", "fieldtype": "Data", "width": 160},
        {"label": "Swift Code", "fieldname": "swift_code", "fieldtype": "Data", "width": 120},
    ]


def get_data(filters):
    conditions = ""
    if filters.get("department"):
        conditions += " AND department = %(department)s"
    if filters.get("company"):
        conditions += " AND company = %(company)s"
    if filters.get("branch"):
        conditions += " AND branch = %(branch)s"
    if filters.get("employee"):
        conditions += " AND name = %(employee)s"
    if filters.get("custom_division"):
        conditions += " AND custom_division = %(custom_division)s"
    if filters.get("status"):
        conditions += " AND status = %(status)s"
    if filters.get("passport_number"):
        conditions += """
            AND name IN (
                SELECT parent FROM `tabDocument Details Table Employee`
                WHERE document_name = 'Passport' AND document_number LIKE %(passport_number_like)s
            )
        """
        filters["passport_number_like"] = f"%{filters['passport_number']}%"
    if filters.get("emirates_id"):
        conditions += """
            AND name IN (
                SELECT parent FROM `tabDocument Details Table Employee`
                WHERE document_name = 'Emirates ID' AND document_number LIKE %(emirates_id_like)s
            )
        """
        filters["emirates_id_like"] = f"%{filters['emirates_id']}%"

    employees = frappe.db.sql(f"""
        SELECT
            name AS employee,
            employee_name,
            gender,
            status,
            date_of_birth,
            custom_age,
            date_of_joining,
            custom_years_of_experience,
            custom_experience_band,
            branch,
            custom_company_emirates,
            custom_section,
            custom_division,
            department,
            designation,
            reports_to,
            company_email AS prefered_email,
            cell_number,
            marital_status,
            custom_religion AS custom_religion,
            blood_group,
            custom_heightin_cm AS custom_height,
            custom_weight_in_kg AS custom_weight,
            custom_insurance_plan,
            custom_staff_accommodation,
            custom_monthly_cost,
            custom_yearly_cost,
            custom_dependants_ AS custom_dependents,
            custom_insurance_cost_1_yr AS custom_insurance_cost,
            custom_monthly_cost,
            custom_yearly_cost,
            custom_category_ AS custom_mol_category,
            custom_emp_mol_id AS custom_mol_id,
            bank_name,
            iban AS iban_number,
            custom_routing_code AS swift_code,
            custom_country,
            custom_race
        FROM `tabEmployee`
        WHERE 1=1 {conditions}
    """, filters, as_dict=True)

    data = []

    for emp in employees:
        row = emp.copy()

        # 🆔 Parse numeric ID
        try:
            row["id"] = int(emp["employee"].strip())
        except:
            row["id"] = 0

        # 📄 Fetch document numbers from child table
        docs = frappe.get_all("Document Details Table Employee",
            filters={"parent": emp.employee},
            fields=["document_name", "document_number", "expiry_date"]
        )
        doc_map = {frappe.scrub(d.document_name): d for d in docs}

        row["emirates_id_number"] = doc_map.get("emirates_id", {}).get("document_number", "")
        row["emirates_id_expiry_date"] = doc_map.get("emirates_id", {}).get("expiry_date", "")
        row["passport_number"] = doc_map.get("passport", {}).get("document_number", "")
        row["passport_expiry_date"] = doc_map.get("passport", {}).get("expiry_date", "")
        row["visa_number"] = doc_map.get("visa", {}).get("document_number", "")
        row["visa_expiry_date"] = doc_map.get("visa", {}).get("expiry_date", "")
        row["work_permit_number"] = doc_map.get("work_permit", {}).get("document_number", "")
        row["work_permit_expiry_date"] = doc_map.get("work_permit", {}).get("expiry_date", "")
        row["custom_insurance_expiry"] = doc_map.get("emp_insurance", {}).get("expiry_date", "")

        # 🕓 Internal Work History — get last row
        history = frappe.get_all("Employee Internal Work History",
            filters={"parent": emp.employee},
            fields=["from_date", "to_date"],
            order_by="creation desc",
            limit=1
        )
        if history:
            row["custom_contract_start"] = history[0].from_date
            row["custom_contract_end"] = history[0].to_date
        else:
            row["custom_contract_start"] = ""
            row["custom_contract_end"] = ""

        # 💰 Salary info
        salary = frappe.db.sql("""
            SELECT
                base,
                custom_total,
                variable,
                v1,
                v2,
                custom_fix_overtime_allowance
            FROM `tabSalary Structure Assignment`
            WHERE employee = %s
            ORDER BY from_date DESC, creation DESC
            LIMIT 1
        """, emp.employee, as_dict=True)

        if salary:
            row.update(salary[0])
        else:
            row.update({
                "base": 0,
                "custom_total": 0,
                "variable": 0,
                "v1": 0,
                "v2": 0,
                "custom_fix_overtime_allowance": 0
            })

        data.append(row)

    # 🔢 Sort by numeric ID
    data.sort(key=lambda x: x["id"])
    return data
