// Copyright (c) 2025, Admin and contributors
// For license information, please see license.txt

frappe.query_reports["Leave Provision and EOS"] = {
 filters: [
        {
            fieldname: "employee",
            label: "Employee",
            fieldtype: "Link",
            options: "Employee",
            reqd: 0
        },
        {
            fieldname: "department",
            label: "Department",
            fieldtype: "Link",
            options: "Department",
            reqd: 0
        },
        {
            fieldname: "division",
            label: "Division",
            fieldtype: "Link",
            options: "Division",
            reqd: 0
        },
        {
            fieldname: "branch",
            label: "Branch",
            fieldtype: "Link",
            options: "Branch",
            reqd: 0
        },
        {
            fieldname: "company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            reqd: 0
        },
        {
            fieldname: "as_on_date",
            label: "As On Date",
            fieldtype: "Date",
            reqd: 0,
            default: "Today"
        }

    ]
};