"""
Test API integration with framework

Quick test to verify framework works through the API
"""

import requests
from pathlib import Path

# Test files
source_file = Path("./temp_uploads/056af11c-d748-45b2-855d-61108ab3b9f8/BOBJ_Home_Hardware_Detention_Analysis_MTD_Report.xlsx")
target_file = Path("./temp_uploads/056af11c-d748-45b2-855d-61108ab3b9f8/PBI_Home Hardware Detention Analysis MTD Report.xlsx")

if not source_file.exists() or not target_file.exists():
    print("Test files not found!")
    exit(1)

print("Testing API integration with framework...")
print(f"Source: {source_file.name}")
print(f"Target: {target_file.name}")
print()

# Prepare files for upload
files = {
    'source_file': (source_file.name, open(source_file, 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
    'target_file': (target_file.name, open(target_file, 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
}

data = {
    'output_name': 'API_Test_Report',
    'category': 'Test',
    'dev_cycle': 'Sprint 1',
    'developer': 'Framework Test',
    'qa': 'Automated',
    'business_user': 'Test User'
}

print("Uploading files to API...")
response = requests.post(
    'http://localhost:8000/api/validate/excel/single',
    files=files,
    data=data
)

print(f"Response status: {response.status_code}")
print(f"Response: {response.json()}")
print()

if response.status_code == 200:
    result = response.json()
    job_id = result['job_id']

    print(f"Job created: {job_id}")
    print(f"Status: {result['status']}")
    print()
    print("[OK] API integration working!")
    print(f"\nYou can check job status at:")
    print(f"  http://localhost:8000/api/jobs/{job_id}/status")
    print(f"  http://localhost:8000/api/jobs/{job_id}/result")
else:
    print("[ERROR] API request failed!")
    print(response.text)
