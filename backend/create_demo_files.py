import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

print("Creating source Excel file with 3 sheets...")

# ============================================================================
# SHEET 1: Employee Data - 10,000 rows, 10 columns
# ============================================================================
print("Generating Employee data (10,000 rows)...")

employee_ids = [f"EMP{str(i).zfill(5)}" for i in range(1, 10001)]
first_names = ['John', 'Sarah', 'Michael', 'Emily', 'David', 'Jessica', 'James', 'Jennifer', 'Robert', 'Linda',
               'William', 'Mary', 'Richard', 'Patricia', 'Charles', 'Barbara', 'Joseph', 'Elizabeth', 'Thomas', 'Susan']
last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
              'Wilson', 'Anderson', 'Taylor', 'Thomas', 'Moore', 'Jackson', 'White', 'Harris', 'Martin', 'Thompson']
departments = ['Sales', 'Engineering', 'HR', 'Finance', 'Marketing', 'Operations', 'IT', 'Legal', 'Support', 'Admin']
job_titles = ['Manager', 'Senior Developer', 'Analyst', 'Specialist', 'Coordinator', 'Director', 'Associate',
              'Lead', 'Consultant', 'Executive']
locations = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio',
             'San Diego', 'Dallas', 'San Jose']

# Generate employee data
employee_data = {
    'Employee_ID': employee_ids,
    'First_Name': [random.choice(first_names) for _ in range(10000)],
    'Last_Name': [random.choice(last_names) for _ in range(10000)],
    'Email': [f"{employee_ids[i].lower()}@company.com" for i in range(10000)],
    'Department': [random.choice(departments) for _ in range(10000)],
    'Job_Title': [random.choice(job_titles) for _ in range(10000)],
    'Salary': np.random.randint(40000, 150000, 10000),
    'Hire_Date': [(datetime(2015, 1, 1) + timedelta(days=random.randint(0, 3650))).strftime('%Y-%m-%d') for _ in range(10000)],
    'Location': [random.choice(locations) for _ in range(10000)],
    'Status': [random.choices(['Active', 'On Leave', 'Inactive'], weights=[0.9, 0.05, 0.05])[0] for _ in range(10000)]
}

df_employees = pd.DataFrame(employee_data)

# ============================================================================
# SHEET 2: Department Data - 1,000 rows, 10 columns
# ============================================================================
print("Generating Department data (1,000 rows)...")

dept_codes = [f"DEPT{str(i).zfill(4)}" for i in range(1, 1001)]
dept_names = [f"{random.choice(departments)} - {random.choice(['North', 'South', 'East', 'West', 'Central'])}" for _ in range(1000)]

department_data = {
    'Department_Code': dept_codes,
    'Department_Name': dept_names,
    'Manager_Name': [f"{random.choice(first_names)} {random.choice(last_names)}" for _ in range(1000)],
    'Budget': np.random.randint(100000, 5000000, 1000),
    'Employee_Count': np.random.randint(5, 200, 1000),
    'Cost_Center': [f"CC{random.randint(1000, 9999)}" for _ in range(1000)],
    'Location': [random.choice(locations) for _ in range(1000)],
    'Established_Date': [(datetime(2010, 1, 1) + timedelta(days=random.randint(0, 4000))).strftime('%Y-%m-%d') for _ in range(1000)],
    'Division': [random.choice(['North America', 'Europe', 'Asia Pacific', 'Latin America']) for _ in range(1000)],
    'Status': [random.choices(['Active', 'Closed', 'Pending'], weights=[0.85, 0.1, 0.05])[0] for _ in range(1000)]
}

df_departments = pd.DataFrame(department_data)

# ============================================================================
# SHEET 3: Project Assignment Data - 5,000 rows, 10 columns
# ============================================================================
print("Generating Project Assignment data (5,000 rows)...")

project_ids = [f"PRJ{str(i).zfill(5)}" for i in range(1, 5001)]
project_names = ['Website Redesign', 'CRM Implementation', 'Data Migration', 'Mobile App', 'ERP Upgrade',
                 'Cloud Migration', 'Security Audit', 'Process Automation', 'Analytics Dashboard', 'API Integration']

project_data = {
    'Project_ID': project_ids,
    'Project_Name': [random.choice(project_names) for _ in range(5000)],
    'Employee_ID': [random.choice(employee_ids) for _ in range(5000)],
    'Start_Date': [(datetime(2023, 1, 1) + timedelta(days=random.randint(0, 500))).strftime('%Y-%m-%d') for _ in range(5000)],
    'End_Date': [(datetime(2024, 1, 1) + timedelta(days=random.randint(0, 500))).strftime('%Y-%m-%d') for _ in range(5000)],
    'Hours_Allocated': np.random.randint(10, 500, 5000),
    'Project_Status': [random.choices(['In Progress', 'Completed', 'On Hold', 'Cancelled'], weights=[0.5, 0.3, 0.15, 0.05])[0] for _ in range(5000)],
    'Budget_Allocated': np.random.randint(10000, 500000, 5000),
    'Priority': [random.choice(['High', 'Medium', 'Low']) for _ in range(5000)],
    'Department': [random.choice(departments) for _ in range(5000)]
}

df_projects = pd.DataFrame(project_data)

# Save source file
print("\nSaving SOURCE Excel file...")
with pd.ExcelWriter('DEMO_SOURCE_DATA.xlsx', engine='openpyxl') as writer:
    df_employees.to_excel(writer, sheet_name='Employee_Records', index=False)
    df_departments.to_excel(writer, sheet_name='Department_Master', index=False)
    df_projects.to_excel(writer, sheet_name='Project_Assignments', index=False)

print("[OK] Source file created: DEMO_SOURCE_DATA.xlsx")
print(f"  - Sheet 1: Employee_Records ({len(df_employees)} rows)")
print(f"  - Sheet 2: Department_Master ({len(df_departments)} rows)")
print(f"  - Sheet 3: Project_Assignments ({len(df_projects)} rows)")

# ============================================================================
# TARGET FILE: Modified data with mismatches
# ============================================================================
print("\nCreating TARGET Excel file with mismatches...")

# Copy employee data and introduce mismatches
df_employees_target = df_employees.copy()

# Rename columns (simulate schema changes)
df_employees_target.rename(columns={
    'Employee_ID': 'EmpID',
    'First_Name': 'FirstName',
    'Last_Name': 'LastName',
    'Email': 'Email_Address',
    'Department': 'Dept',
    'Job_Title': 'Position',
    'Hire_Date': 'JoinDate',
    'Location': 'Office_Location'
}, inplace=True)

# Introduce intentional mismatches (5% of data)
mismatch_indices = random.sample(range(len(df_employees_target)), 500)

for idx in mismatch_indices:
    change_type = random.choice(['salary', 'department', 'status', 'email', 'location'])

    if change_type == 'salary':
        df_employees_target.at[idx, 'Salary'] += random.randint(-5000, 5000)
    elif change_type == 'department':
        df_employees_target.at[idx, 'Dept'] = random.choice(departments)
    elif change_type == 'status':
        df_employees_target.at[idx, 'Status'] = 'Terminated'
    elif change_type == 'email':
        df_employees_target.at[idx, 'Email_Address'] = f"changed_{df_employees_target.at[idx, 'Email_Address']}"
    elif change_type == 'location':
        df_employees_target.at[idx, 'Office_Location'] = random.choice(locations)

# Remove some rows (simulate deletions)
df_employees_target = df_employees_target.drop(random.sample(range(len(df_employees_target)), 50))

# Add some new rows (simulate additions)
new_rows = []
for i in range(30):
    new_rows.append({
        'EmpID': f"EMP{str(10001 + i).zfill(5)}",
        'FirstName': random.choice(first_names),
        'LastName': random.choice(last_names),
        'Email_Address': f"emp{str(10001 + i).zfill(5)}@company.com",
        'Dept': random.choice(departments),
        'Position': random.choice(job_titles),
        'Salary': random.randint(40000, 150000),
        'JoinDate': datetime.now().strftime('%Y-%m-%d'),
        'Office_Location': random.choice(locations),
        'Status': 'Active'
    })
df_employees_target = pd.concat([df_employees_target, pd.DataFrame(new_rows)], ignore_index=True)

# Copy department data with changes
df_departments_target = df_departments.copy()
df_departments_target.rename(columns={
    'Department_Code': 'DeptCode',
    'Department_Name': 'DeptName',
    'Manager_Name': 'ManagerName',
    'Employee_Count': 'TotalEmployees',
    'Cost_Center': 'CostCenter',
    'Established_Date': 'EstDate'
}, inplace=True)

# Introduce mismatches in department data (10%)
dept_mismatch = random.sample(range(len(df_departments_target)), 100)
for idx in dept_mismatch:
    change = random.choice(['budget', 'count', 'manager'])
    if change == 'budget':
        df_departments_target.at[idx, 'Budget'] += random.randint(-100000, 100000)
    elif change == 'count':
        df_departments_target.at[idx, 'TotalEmployees'] += random.randint(-10, 20)
    elif change == 'manager':
        df_departments_target.at[idx, 'ManagerName'] = f"{random.choice(first_names)} {random.choice(last_names)}"

# Copy project data with changes
df_projects_target = df_projects.copy()
df_projects_target.rename(columns={
    'Project_ID': 'ProjectID',
    'Project_Name': 'ProjectName',
    'Employee_ID': 'EmpID',
    'Start_Date': 'StartDate',
    'End_Date': 'EndDate',
    'Hours_Allocated': 'AllocatedHours',
    'Project_Status': 'Status',
    'Budget_Allocated': 'ProjectBudget',
    'Department': 'Dept'
}, inplace=True)

# Introduce project mismatches (8%)
proj_mismatch = random.sample(range(len(df_projects_target)), 400)
for idx in proj_mismatch:
    change = random.choice(['status', 'hours', 'budget', 'priority'])
    if change == 'status':
        df_projects_target.at[idx, 'Status'] = random.choice(['Completed', 'Cancelled', 'Delayed'])
    elif change == 'hours':
        df_projects_target.at[idx, 'AllocatedHours'] += random.randint(-50, 100)
    elif change == 'budget':
        df_projects_target.at[idx, 'ProjectBudget'] += random.randint(-50000, 50000)
    elif change == 'priority':
        df_projects_target.at[idx, 'Priority'] = random.choice(['Critical', 'Low'])

# Save target file with different sheet names
print("Saving TARGET Excel file...")
with pd.ExcelWriter('DEMO_TARGET_DATA.xlsx', engine='openpyxl') as writer:
    df_employees_target.to_excel(writer, sheet_name='Employees', index=False)
    df_departments_target.to_excel(writer, sheet_name='Departments', index=False)
    df_projects_target.to_excel(writer, sheet_name='Projects', index=False)

print("[OK] Target file created: DEMO_TARGET_DATA.xlsx")
print(f"  - Sheet 1: Employees ({len(df_employees_target)} rows) - Different columns!")
print(f"  - Sheet 2: Departments ({len(df_departments_target)} rows) - Different columns!")
print(f"  - Sheet 3: Projects ({len(df_projects_target)} rows) - Different columns!")

print("\n" + "="*70)
print("DEMO FILES CREATED SUCCESSFULLY!")
print("="*70)
print("\nSOURCE FILE: DEMO_SOURCE_DATA.xlsx")
print("  - Employee_Records: 10,000 rows, 10 columns")
print("  - Department_Master: 1,000 rows, 10 columns")
print("  - Project_Assignments: 5,000 rows, 10 columns")
print("\nTARGET FILE: DEMO_TARGET_DATA.xlsx")
print("  - Employees: ~9,980 rows (50 deleted, 30 added)")
print("  - Departments: 1,000 rows")
print("  - Projects: 5,000 rows")
print("\nMISMATCHES INTRODUCED:")
print("  - Employee data: ~500 mismatches (5%)")
print("  - Department data: ~100 mismatches (10%)")
print("  - Project data: ~400 mismatches (8%)")
print("  - Column names: DIFFERENT between source and target")
print("  - Sheet names: DIFFERENT between source and target")
print("\nExpected match rate: ~92-95%")
print("\nFILES READY FOR CLIENT DEMO!")
print("="*70)
