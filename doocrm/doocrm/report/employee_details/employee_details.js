frappe.query_reports["Employee Details"] = {
	"filters": [
				{
			"label": "Employee",
			"fieldname": "employee",
			"fieldtype": "Link",
			"options": "Employee"
		},
		{
			"label": "Division",
			"fieldname": "custom_division",
			"fieldtype": "Link",
			"options": "Division"
		},
		{
			"label": "Status",
			"fieldname": "status",
			"fieldtype": "Select",
			"options": "\nActive\nInactive\nSuspended\nLeft\nAbscond", // Adjust to your actual status values
			"default": "Active"
		},
				{
			"label": "Department",
			"fieldname": "department",
			"fieldtype": "Link",
			"options": "Department"
		},
		{
			"label": "Company",
			"fieldname": "company",
			"fieldtype": "Link",
			"options": "Company"
		},
		{
			"label": "Branch",
			"fieldname": "branch",
			"fieldtype": "Link",
			"options": "Branch"
		},
		{
			"label": "Passport Number",
			"fieldname": "passport_number",
			"fieldtype": "Data"
		},
		{
			"label": "Emirates ID",
			"fieldname": "emirates_id",
			"fieldtype": "Data"
		}
	],
	onload: function(report) {
        report.page.add_inner_button(__("Export Excel File"), function() {
            const filters = report.get_values();
            const report_name = "Employee Details";

            const url = `/api/method/baugette_custom.reportformat.export_report_xlsx?report_name=${encodeURIComponent(report_name)}&filters=${encodeURIComponent(JSON.stringify(filters))}`;

            window.open(url);
        });
    }
};
