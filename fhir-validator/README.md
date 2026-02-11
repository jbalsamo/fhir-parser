# FHIR R4 Patient Resource Validator

A comprehensive Python validator for FHIR R4 Patient resources with detailed error reporting and extensive test coverage.

## Features

- ✅ **Validates FHIR R4 Patient resources** according to the specification
- ✅ **Required field validation** (resourceType, name)
- ✅ **Data type checking** for all fields
- ✅ **Date format validation** (YYYY-MM-DD) with logical checks
- ✅ **Enumerated value validation** (gender, telecom systems, address types, etc.)
- ✅ **Nested structure validation** (name, telecom, address arrays)
- ✅ **Age calculation** with birthday adjustment
- ✅ **Detailed error reporting** with field paths
- ✅ **Multiple error collection** (doesn't stop at first error)
- ✅ **Type hints** throughout for better IDE support
- ✅ **Comprehensive test suite** (51 tests)

## Installation

```bash
# Using uv package manager
uv add pytest

# Or using pip
pip install pytest
```

## Quick Start

```python
from validator import validate_patient

# Define a patient resource
patient = {
    "resourceType": "Patient",
    "id": "example-123",
    "name": [
        {
            "family": "Doe",
            "given": ["John"]
        }
    ],
    "gender": "male",
    "birthDate": "1990-05-15"
}

# Validate the patient
result = validate_patient(patient)

# Check if valid
if result.is_valid:
    print("✓ Patient is valid!")
else:
    # Print all errors
    for error in result.errors:
        print(f"Error in {error.field}: {error.message}")
```

## Validation Rules

### Required Fields

- **resourceType**: Must be "Patient" (string)
- **name**: Must be a non-empty array of name objects
  - Each name can have `family` (string), `given` (array of strings), `use` (enum)

### Optional Fields

- **id**: String (if present, cannot be empty)
- **active**: Boolean
- **gender**: Must be one of: "male", "female", "other", "unknown"
- **birthDate**: YYYY-MM-DD format, not in future, reasonable range (warns if >150 years old)
- **telecom**: Array of contact point objects
  - `system`: "phone", "fax", "email", "pager", "url", "sms", "other"
  - `value`: Required string
  - `use`: "home", "work", "temp", "old", "mobile"
- **address**: Array of address objects
  - `use`: "home", "work", "temp", "old", "billing"
  - `type`: "postal", "physical", "both"
  - `line`: Array of strings
  - `city`, `state`, `postalCode`, `country`: Strings
- **deceased**: Boolean or date string (YYYY-MM-DD)

## Usage Examples

### Example 1: Minimal Valid Patient

```python
patient = {
    "resourceType": "Patient",
    "id": "example-123",
    "name": [{"family": "Doe", "given": ["John"]}]
}

result = validate_patient(patient)
# result.is_valid = True
```

### Example 2: Complete Patient with All Fields

```python
patient = {
    "resourceType": "Patient",
    "id": "patient-456",
    "active": True,
    "name": [
        {
            "use": "official",
            "family": "Smith",
            "given": ["Jane", "Marie"]
        }
    ],
    "gender": "female",
    "birthDate": "1990-05-15",
    "telecom": [
        {
            "system": "phone",
            "value": "+1-555-1234",
            "use": "home"
        },
        {
            "system": "email",
            "value": "jane.smith@example.com",
            "use": "work"
        }
    ],
    "address": [
        {
            "use": "home",
            "type": "both",
            "line": ["123 Main St", "Apt 4B"],
            "city": "Springfield",
            "state": "IL",
            "postalCode": "62701",
            "country": "USA"
        }
    ]
}

result = validate_patient(patient)
# result.is_valid = True
```

### Example 3: Handling Validation Errors

```python
patient = {
    "resourceType": "Observation",  # Wrong type
    "id": 123,  # Wrong type (should be string)
    "name": "John Doe",  # Wrong type (should be array)
    "gender": "invalid"  # Invalid value
}

result = validate_patient(patient)
# result.is_valid = False
# result.errors = [
#   ValidationError(field='resourceType', message="Expected 'Patient' but got 'Observation'"),
#   ValidationError(field='id', message="Field 'id' must be a string"),
#   ValidationError(field='name', message="Field 'name' must be an array"),
#   ValidationError(field='gender', message="Invalid gender: 'invalid'")
# ]

# Print all errors
for error in result.errors:
    print(f"{error.field}: {error.message}")
```

### Example 4: Age Calculation

```python
from validator import calculate_age

age = calculate_age("1990-05-15")
# Returns age in years (e.g., 35)

# Handles invalid dates
age = calculate_age("invalid-date")
# Returns None
```

### Example 5: JSON Output

```python
result = validate_patient(patient)
report = result.to_dict()

# Output:
# {
#   "valid": False,
#   "error_count": 2,
#   "errors": [
#     {
#       "field": "name",
#       "message": "Required field 'name' is missing",
#       "value": null
#     }
#   ],
#   "warnings": []
# }
```

### Example 6: Batch Validation

```python
patients = [patient1, patient2, patient3]

for i, patient in enumerate(patients):
    result = validate_patient(patient)
    if result.is_valid:
        print(f"Patient {i+1}: ✓ VALID")
    else:
        print(f"Patient {i+1}: ✗ INVALID ({len(result.errors)} errors)")
```

## API Reference

### `validate_patient(patient: Dict[str, Any]) -> ValidationResult`

Convenience function to validate a FHIR Patient resource.

**Parameters:**
- `patient`: Dictionary containing patient data

**Returns:**
- `ValidationResult` object with validation results

### `calculate_age(birth_date: str) -> Optional[int]`

Calculate age from birth date string.

**Parameters:**
- `birth_date`: Date string in YYYY-MM-DD format

**Returns:**
- Age in years, or None if date is invalid

### Class: `FHIRPatientValidator`

Main validator class.

**Methods:**
- `validate(patient: Dict[str, Any]) -> ValidationResult`: Validate a patient resource

### Class: `ValidationResult`

Result object containing validation outcome.

**Properties:**
- `is_valid`: Boolean indicating if validation passed
- `errors`: List of `ValidationError` objects
- `warnings`: List of warning messages

**Methods:**
- `add_error(field: str, message: str, value: Any = None)`: Add a validation error
- `add_warning(message: str)`: Add a warning
- `to_dict() -> Dict[str, Any]`: Convert to dictionary

### Class: `ValidationError`

Individual validation error.

**Properties:**
- `field`: Field path where error occurred (e.g., "name[0].family")
- `message`: Human-readable error message
- `value`: The invalid value that caused the error

**Methods:**
- `to_dict() -> Dict[str, Any]`: Convert to dictionary

## Running Tests

```bash
# Run all tests
uv run pytest test_validator.py -v

# Run specific test class
uv run pytest test_validator.py::TestGenderValidation -v

# Run with coverage
uv run pytest test_validator.py --cov=validator --cov-report=html
```

## Running Examples

```bash
# Run all examples
uv run python examples.py

# Or with standard Python
python examples.py
```

## Test Coverage

The test suite includes 51 tests covering:

- ✅ Valid patient resources (minimal and complete)
- ✅ Missing required fields
- ✅ Invalid data types
- ✅ Invalid date formats and logic
- ✅ Invalid gender values
- ✅ Invalid telecom entries
- ✅ Invalid address entries
- ✅ Invalid name entries
- ✅ Deceased patient validation
- ✅ Age calculation edge cases
- ✅ Multiple error collection
- ✅ ValidationResult and ValidationError classes

## FHIR R4 Specification

This validator implements validation rules from the FHIR R4 Patient resource specification:
https://www.hl7.org/fhir/patient.html

## Project Structure

```
fhir-validator/
├── validator.py          # Main validator implementation
├── test_validator.py     # Comprehensive test suite (51 tests)
├── examples.py           # Usage examples and demonstrations
├── README.md            # This file
└── pyproject.toml       # Project dependencies
```

## License

This is an example implementation for educational and testing purposes.

## Contributing

Contributions are welcome! Please ensure:
1. All tests pass: `uv run pytest test_validator.py`
2. Code follows PEP 8 style guidelines
3. Type hints are included for all functions
4. Docstrings follow the existing format
