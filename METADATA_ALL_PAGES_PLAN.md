# Metadata Fields - Complete Implementation Plan

## Goal
Add metadata fields (Category, DevCycle, Developer, QA, BusinessUser) to:
1. ✅ Excel Single Validation (DONE)
2. ✅ CSV Single Validation (DONE)
3. 🚧 Excel Batch Validation
4. 🚧 CSV Batch Validation
5. 🚧 PDF Single Validation
6. 🚧 PDF Batch Validation
7. 🚧 Display in Dashboard tables
8. 🚧 Display in ValidationHistory tables

## Implementation Steps

### Phase 1: Add to Remaining Pages (30 min)

#### Excel Batch
- Add state variables (5 fields)
- Add metadata UI section
- Pass to API call
- Update API function
- Update backend routes

#### CSV Batch
- Same as Excel Batch

#### PDF Single
- Same as Excel Single

#### PDF Batch
- Same as Excel Batch

### Phase 2: Display in UI Tables (30 min)

#### Dashboard Updates
- Add metadata columns to tables
- Filter/search by metadata
- Show in job details

#### ValidationHistory Updates
- Add metadata columns
- Show in expanded view
- Export with metadata

### Phase 3: Backend Storage (15 min)

#### Job Data Model
- Ensure metadata stored in JSON
- Available in job history API
- Returned in stats API

## Quick Reference - Required Changes

### Frontend Page Pattern
```typescript
// State
const [category, setCategory] = useState<string>('')
const [devCycle, setDevCycle] = useState<string>('')
const [developer, setDeveloper] = useState<string>('')
const [qa, setQa] = useState<string>('')
const [businessUser, setBusinessUser] = useState<string>('')

// UI Section (after Key Column)
<Box sx={{ mb: 3 }}>
  <Typography variant="subtitle1">Metadata (Optional)</Typography>
  <Grid container spacing={2}>
    {/* 5 text fields */}
  </Grid>
</Box>

// API Call
await validationApi.validateXXX(..., {
  category, devCycle, developer, qa, businessUser
})

// Reset
setCategory('')
setDevCycle('')
// etc.
```

### API Client Pattern
```typescript
validateXXX: async (..., metadata?: MetadataFields) => {
  const formData = new FormData()
  // ... existing fields
  if (metadata?.category) formData.append('category', metadata.category)
  if (metadata?.devCycle) formData.append('dev_cycle', metadata.devCycle)
  if (metadata?.developer) formData.append('developer', metadata.developer)
  if (metadata?.qa) formData.append('qa', metadata.qa)
  if (metadata?.businessUser) formData.append('business_user', metadata.businessUser)
  // ... post
}
```

### Backend Route Pattern
```python
@router.post("/validate/xxx/xxx")
async def validate_xxx(
    ...,
    category: Optional[str] = Form(""),
    dev_cycle: Optional[str] = Form(""),
    developer: Optional[str] = Form(""),
    qa: Optional[str] = Form(""),
    business_user: Optional[str] = Form(""),
):
    await validation_service.validate_xxx(
        ...,
        metadata={
            'category': category or '',
            'dev_cycle': dev_cycle or '',
            'developer': developer or '',
            'qa': qa or '',
            'business_user': business_user or '',
        }
    )
```

## Let's Execute This Plan

Due to the repetitive nature, I'll create a faster approach:
1. Copy metadata section from ExcelSingleValidation
2. Apply to each page with find/replace
3. Update all API calls at once
4. Add columns to tables
