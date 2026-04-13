import frappe
from frappe.utils import getdate, today
from datetime import timedelta, date
from hrms.hr.doctype.leave_application.leave_application import get_leave_balance_on

def execute(filters=None):
	if not filters:
		filters = {}
		
	as_on_date = getdate(filters.get("as_on_date")) if filters.get("as_on_date") else getdate(today())

	
	columns = [
		{"label": "Employee ID", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 120},
		{"label": "Employee Name", "fieldname": "employee_name", "fieldtype": "Data", "width": 150},
			{"label": "Department", "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 120},
		{"label": "Division", "fieldname": "custom_division", "fieldtype": "Link", "options": "Division", "width": 120},
		{"label": "Branch", "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 120},
		{"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 180},
		{"label": "Date of Joining", "fieldname": "date_of_joining", "fieldtype": "Date", "width": 110},
				{"label": "Basic Salary", "fieldname": "basic_salary", "fieldtype": "Currency", "width": 120},
		{"label": "Total Salary", "fieldname": "total_salary", "fieldtype": "Currency", "width": 120},
		{"label": "Last Rejoin", "fieldname": "last_rejoin_date", "fieldtype": "Date", "width": 110},
		{"label": "Actual Leave Days", "fieldname": "actual_leave_balance", "fieldtype": "Float", "width": 100},
		{"label": "Leave Days", "fieldname": "leave_balance", "fieldtype": "Float", "width": 100},
		{"label": "Leave Provision", "fieldname": "leave_provision", "fieldtype": "Currency", "width": 110,},
		{"label": "Year End Date", "fieldname": "year_end_date", "fieldtype": "Date", "width": 110},
		{"label": "Leave Salary Amount", "fieldname": "leave_salary_amount", "fieldtype": "Currency", "width": 120},
		{"label": "Last Working Day", "fieldname": "last_working_day", "fieldtype": "Date", "width": 110},
		{"label": "Service Days", "fieldname": "service_days", "fieldtype": "Int", "width": 100},
		{"label": "(1-5/21)", "fieldname": "first_5_years", "fieldtype": "Int", "width": 100, "hidden": 1},
		{"label": "(5>/30)", "fieldname": "after_5_years", "fieldtype": "Int", "width": 100, "hidden": 1},
		{"label": "EOS Days", "fieldname": "eos_days", "fieldtype": "Float", "width": 100, "hidden": 1},
		{"label": "EOS Amount", "fieldname": "eos_amount", "fieldtype": "Currency", "width": 120},

	]

	data = []

	# Get employees based on filters
	employee_filters = {"status": "Active"}
	if filters.get("company"): employee_filters["company"] = filters["company"]
	if filters.get("department"): employee_filters["department"] = filters["department"]
	if filters.get("branch"): employee_filters["branch"] = filters["branch"]
	if filters.get("division"): employee_filters["division"] = filters["division"]
	if filters.get("employee"): employee_filters["name"] = filters["employee"]

	employees = frappe.get_all("Employee", filters=employee_filters, fields=[
		"name", "employee_name", "company", "department", "branch", "division", "date_of_joining", 'relieving_date'
	])

	for emp in employees:
		# Get last rejoining date from custom_Rejoining_Date table
		rejoin_date = frappe.db.sql("""
			SELECT rejoining_date FROM `tabRejoining Date`
			WHERE parent = %s ORDER BY creation DESC LIMIT 1
		""", (emp.name,), as_dict=True)

		last_rejoin = getdate(rejoin_date[0].rejoining_date) if rejoin_date else getdate(emp.date_of_joining)
		# shivam
		actual_leave_balance = get_leave_balance_on(emp.name, "Annual Leave", today()) or 0
		# actual_leave_balance = get_leave_balance_on(
		# 	emp.name,
		# 	"Annual Leave",
		# 	as_on_date
		# ) or 0

		doj = getdate(emp.date_of_joining)
		# today_date = getdate(today())
		today_date = as_on_date
		# shivam change
		days_since_joining = (today_date - doj).days

		if days_since_joining >= 365:
			# Base leave balance
			base_leave = actual_leave_balance

			# Days passed in the current month
			current_day = today_date.day

			# Calculate leave balance as per your formula
			leave_balance = base_leave - 2.5 + (current_day * 0.08)
		else:
			# If less than 1 year, you can default to zero or existing leave balance logic
			leave_balance = get_leave_balance_on(emp.name, "Annual Leave", today()) or 0
		# Last Working Day and Today
		# shivam
		# year_end_date = date.today().replace(month=12, day=31)
		# last_working_day = emp.relieving_date if emp.relieving_date else year_end_date

		# year_end_date = today()
		last_working_day = (
			getdate(emp.relieving_date)
			if emp.relieving_date and getdate(emp.relieving_date) <= as_on_date
			else as_on_date
		)

		year_end_date = as_on_date

		# shivam change
		# today_date = getdate(today())

		# last_working_day = (
		# 	getdate(emp.relieving_date)
		# 	if emp.relieving_date
		# 	else today_date
		# )

		# year_end_date = today_date


		# Service Days calculation
		# service_days = (getdate(last_working_day) - getdate(emp.date_of_joining)).days 
		service_days = (last_working_day - getdate(emp.date_of_joining)).days
		# shivam
		# total_eos = round((basic_salary / 30 * eos_days), 2)
		# Salary Structure
		salary_doc = frappe.db.get_all("Salary Structure Assignment",
			filters={"employee": emp.name},
			fields=["name", "base", "custom_total"],
			order_by="from_date desc",
			limit=1
		)
		basic_salary = salary_doc[0].base if salary_doc else 0
		total_salary = salary_doc[0].custom_total if salary_doc else 0
		# EOS calculation
		if service_days <= 1825:
			total_eos = (basic_salary / 30) * 21 * (service_days / 365)
			first_5_years = service_days
			after_5_years = 0
		else:
			total_eos = (basic_salary / 30) * 21 * 5 + (basic_salary / 30) * 30 * ((service_days - 1825) / 365)
			first_5_years = 1825
			after_5_years = service_days - 1825

		eos_days = service_days  # just storing total service days for reference
		leave_provision = total_salary / 30 * leave_balance
		row = {
			"employee": emp.name,
			"employee_name": emp.employee_name,
				"department": emp.department,
			"custom_division": emp.custom_division,
			"branch": emp.branch,
			"company": emp.company,
			"date_of_joining": emp.date_of_joining,
			"last_rejoin_date": last_rejoin,
			"actual_leave_balance": actual_leave_balance,
			"leave_balance": leave_balance,
			"leave_provision": leave_provision,
			"year_end_date": year_end_date,
			"leave_salary_amount": total_salary,  # left blank
			"last_working_day": last_working_day,
			"service_days": service_days,
			"first_5_years": first_5_years,
			"after_5_years": after_5_years,
			"eos_days": eos_days,
			"eos_amount": total_eos,  # left blank
			"basic_salary": basic_salary,
			"total_salary": total_salary
		}

		data.append(row)

	return columns, data
