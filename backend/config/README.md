# User Configuration

This file contains the dropdown options for validation forms.

## File Location
`backend/config/users.json`

## How to Add New Names

### Add a New Developer:
1. Open `backend/config/users.json`
2. Find the `"developers"` array
3. Add the new name in quotes, separated by comma:
```json
"developers": [
  "Raheel",
  "Priya",
  "Kiran",
  "Divyanshu",
  "Lokesh",
  "NewDeveloperName"  ← Add here
]
```

### Add a New QA Tester:
```json
"qa_testers": [
  "Anjani",
  "Siva",
  "Keshava",
  "NewTesterName"  ← Add here
]
```

### Add a New Business User:
```json
"business_users": [
  "John Smith",
  "Sarah Johnson",
  "NewBusinessUser"  ← Add here
]
```

### Add a New Dev Cycle:
```json
"dev_cycles": [
  "2",
  "3",
  "4",
  "5",
  "6",
  "7",
  "8",
  "9"  ← Add here
]
```

### Add a New Category:
```json
"categories": [
  "Finance",
  "Railway",
  "Healthcare",
  "NewCategory"  ← Add here
]
```

## Important Notes:
1. **Format**: Always use double quotes `"` around text
2. **Commas**: Add a comma after each item except the last one
3. **Save**: Save the file after making changes
4. **No Restart**: Changes take effect immediately (no server restart needed)
5. **Validation**: Make sure your JSON is valid (use a JSON validator if unsure)

## Example of Valid Format:
```json
{
  "developers": [
    "Name1",
    "Name2",
    "Name3"
  ]
}
```

## Example of Invalid Format (Missing Comma):
```json
{
  "developers": [
    "Name1"
    "Name2"  ← ERROR: Missing comma after Name1
  ]
}
```

## Testing Your Changes:
1. Edit `backend/config/users.json`
2. Save the file
3. Open the validation form in your browser
4. Refresh the page (F5)
5. Check if your new names appear in the dropdowns

## Troubleshooting:
- If dropdowns are empty, check JSON syntax
- Use https://jsonlint.com/ to validate your JSON
- Make sure the file is saved in UTF-8 encoding
