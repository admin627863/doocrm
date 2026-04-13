// Copyright (c) 2025, Admin and contributors
// For license information, please see license.txt

frappe.query_reports["WPS transfer Details Report"] = {
    "filters": [
        {
            "fieldname": "employee",
            "label": __("Employee"),
            "fieldtype": "Link",
            "options": "Employee",
            "reqd": 0
        },
            {
            "fieldname": "month",
            "label": "Month",
            "fieldtype": "Select",
            "options": "January\nFebruary\nMarch\nApril\nMay\nJune\nJuly\nAugust\nSeptember\nOctober\nNovember\nDecember",
            "reqd": 1
        },
        {
            "fieldname": "year",
            "label": "Year",
            "fieldtype": "Int",
            "default": new Date().getFullYear(),
            "reqd": 1
        },
        {
            "fieldname": "branch",
            "label": __("Company"),
            "fieldtype": "Link",
            "options": "Branch"
        },
        {
            "fieldname": "custom_division",
            "label": __("Division"),
            "fieldtype": "Link",
			"options": "Division"
        },
        {
            "fieldname": "department",
            "label": __("Department"),
            "fieldtype": "Link",
            "options": "Department"
        },
        {
            "fieldname": "designation",
            "label": __("Position"),
            "fieldtype": "Link",
			"options": "Designation"
        },
        {
            "fieldname": "employee_status",
            "label": __("Employee Type"),
            "fieldtype": "Select",
            "options": "Active\nRelieved\nAll",
            "default": "Active"
        }


    ],
    onload: function(report) {
        report.page.add_inner_button(__("Export Excel File"), function() {
            const filters = report.get_values();
            const report_name = "WPS transfer Details Report";

            const url = `/api/method/baugette_custom.reportformat.export_report_xlsx?report_name=${encodeURIComponent(report_name)}&filters=${encodeURIComponent(JSON.stringify(filters))}`;

            window.open(url);
        });
    }

};