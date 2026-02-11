"""
FHIR Patient Validator - Usage Examples

Demonstrates how to use the FHIR Patient validator with various scenarios:
- Valid patient resources
- Common validation errors
- Error handling patterns
- Integration examples
"""

from validator import validate_patient, calculate_age, FHIRPatientValidator
import json
from typing import Dict, Any


def print_validation_result(patient: Dict[str, Any], description: str) -> None:
    """
    Validate a patient and print the results.

    Args:
        patient: FHIR Patient resource dictionary
        description: Description of the example
    """
    print(f"\n{'='*70}")
    print(f"Example: {description}")
    print(f"{'='*70}")

    result = validate_patient(patient)

    if result.is_valid:
        print("✓ Patient is VALID")
    else:
        print(f"✗ Patient is INVALID ({len(result.errors)} errors)")
        for error in result.errors:
            print(f"  - {error.field}: {error.message}")
            if error.value is not None:
                print(f"    Value: {error.value}")

    if result.warnings:
        print(f"\n⚠ Warnings ({len(result.warnings)}):")
        for warning in result.warnings:
            print(f"  - {warning}")

    print()


def example_1_minimal_valid_patient():
    """Example 1: Minimal valid patient with only required fields."""
    patient = {
        "resourceType": "Patient",
        "id": "example-123",
        "name": [
            {
                "family": "Doe",
                "given": ["John"]
            }
        ]
    }
    print_validation_result(patient, "Minimal Valid Patient")


def example_2_complete_valid_patient():
    """Example 2: Complete valid patient with all common fields."""
    patient = {
        "resourceType": "Patient",
        "id": "patient-456",
        "active": True,
        "name": [
            {
                "use": "official",
                "family": "Smith",
                "given": ["Jane", "Marie"]
            },
            {
                "use": "nickname",
                "given": ["Janie"]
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
                "line": ["123 Main Street", "Apartment 4B"],
                "city": "Springfield",
                "state": "IL",
                "postalCode": "62701",
                "country": "USA"
            }
        ],
        "deceased": False
    }
    print_validation_result(patient, "Complete Valid Patient")


def example_3_missing_required_fields():
    """Example 3: Patient missing required fields."""
    patient = {
        "id": "missing-resource-type"
        # Missing resourceType and name
    }
    print_validation_result(patient, "Missing Required Fields")


def example_4_invalid_data_types():
    """Example 4: Patient with invalid data types."""
    patient = {
        "resourceType": "Patient",
        "id": 12345,  # Should be string
        "name": "John Doe",  # Should be array
        "gender": 1,  # Should be string
        "active": "true"  # Should be boolean
    }
    print_validation_result(patient, "Invalid Data Types")


def example_5_invalid_gender():
    """Example 5: Patient with invalid gender value."""
    patient = {
        "resourceType": "Patient",
        "id": "test-123",
        "name": [{"family": "Doe", "given": ["John"]}],
        "gender": "non-binary"  # Not in FHIR R4 allowed values
    }
    print_validation_result(patient, "Invalid Gender Value")


def example_6_invalid_date_format():
    """Example 6: Patient with invalid birth date format."""
    patient = {
        "resourceType": "Patient",
        "id": "test-456",
        "name": [{"family": "Smith", "given": ["Jane"]}],
        "birthDate": "05/15/1990"  # Wrong format, should be YYYY-MM-DD
    }
    print_validation_result(patient, "Invalid Date Format")


def example_7_future_birth_date():
    """Example 7: Patient with future birth date."""
    patient = {
        "resourceType": "Patient",
        "id": "test-789",
        "name": [{"family": "Future", "given": ["Baby"]}],
        "birthDate": "2030-01-01"  # Future date
    }
    print_validation_result(patient, "Future Birth Date")


def example_8_invalid_telecom():
    """Example 8: Patient with invalid telecom entries."""
    patient = {
        "resourceType": "Patient",
        "id": "test-telecom",
        "name": [{"family": "Contact", "given": ["Test"]}],
        "telecom": [
            {
                "system": "telegram",  # Invalid system
                "value": "@username"
            },
            {
                "system": "phone"
                # Missing required 'value' field
            }
        ]
    }
    print_validation_result(patient, "Invalid Telecom Entries")


def example_9_invalid_address():
    """Example 9: Patient with invalid address entries."""
    patient = {
        "resourceType": "Patient",
        "id": "test-address",
        "name": [{"family": "Address", "given": ["Test"]}],
        "address": [
            {
                "use": "vacation",  # Invalid use
                "type": "residential",  # Invalid type
                "line": "123 Main St",  # Should be array
                "city": 12345  # Should be string
            }
        ]
    }
    print_validation_result(patient, "Invalid Address Entries")


def example_10_deceased_patient():
    """Example 10: Valid deceased patient with date."""
    patient = {
        "resourceType": "Patient",
        "id": "deceased-patient",
        "name": [{"family": "Deceased", "given": ["Test"]}],
        "birthDate": "1950-03-20",
        "deceased": "2020-12-15"  # Deceased with date
    }
    print_validation_result(patient, "Deceased Patient with Date")


def example_11_age_calculation():
    """Example 11: Demonstrate age calculation."""
    print(f"\n{'='*70}")
    print("Example: Age Calculation")
    print(f"{'='*70}")

    test_dates = [
        "1990-05-15",
        "2000-01-01",
        "1975-12-31",
        "invalid-date"
    ]

    for birth_date in test_dates:
        age = calculate_age(birth_date)
        if age is not None:
            print(f"Birth date: {birth_date} → Age: {age} years")
        else:
            print(f"Birth date: {birth_date} → Invalid date format")
    print()


def example_12_batch_validation():
    """Example 12: Validate multiple patients and generate report."""
    print(f"\n{'='*70}")
    print("Example: Batch Validation Report")
    print(f"{'='*70}")

    patients = [
        {
            "resourceType": "Patient",
            "id": "valid-1",
            "name": [{"family": "Valid", "given": ["Patient"]}]
        },
        {
            "resourceType": "Observation",  # Wrong type
            "id": "invalid-1",
            "name": [{"family": "Invalid"}]
        },
        {
            "id": "invalid-2",
            # Missing resourceType and name
        },
        {
            "resourceType": "Patient",
            "id": "valid-2",
            "name": [{"family": "Another", "given": ["Valid"]}],
            "birthDate": "1985-07-20"
        }
    ]

    valid_count = 0
    invalid_count = 0
    total_errors = 0

    for i, patient in enumerate(patients, 1):
        result = validate_patient(patient)
        if result.is_valid:
            valid_count += 1
            print(f"Patient {i}: ✓ VALID")
        else:
            invalid_count += 1
            total_errors += len(result.errors)
            print(f"Patient {i}: ✗ INVALID ({len(result.errors)} errors)")

    print(f"\nSummary:")
    print(f"  Total patients: {len(patients)}")
    print(f"  Valid: {valid_count}")
    print(f"  Invalid: {invalid_count}")
    print(f"  Total errors: {total_errors}")
    print()


def example_13_json_output():
    """Example 13: Generate JSON validation report."""
    print(f"\n{'='*70}")
    print("Example: JSON Validation Report")
    print(f"{'='*70}")

    patient = {
        "resourceType": "Observation",  # Wrong
        "id": 123,  # Wrong type
        "name": "Test",  # Wrong type
        "gender": "invalid"  # Invalid value
    }

    result = validate_patient(patient)
    report = result.to_dict()

    print(json.dumps(report, indent=2))
    print()


def example_14_custom_validator_usage():
    """Example 14: Using the validator class directly."""
    print(f"\n{'='*70}")
    print("Example: Custom Validator Usage")
    print(f"{'='*70}")

    validator = FHIRPatientValidator()

    patient = {
        "resourceType": "Patient",
        "id": "custom-validation",
        "name": [{"family": "Test", "given": ["Custom"]}],
        "birthDate": "2000-06-15"
    }

    result = validator.validate(patient)

    print(f"Validation complete: {result.is_valid}")
    print(f"Validator instance: {validator}")
    print(f"Result: {result}")
    print()


def example_15_integration_pattern():
    """Example 15: Integration pattern for API validation."""
    print(f"\n{'='*70}")
    print("Example: API Integration Pattern")
    print(f"{'='*70}")

    def validate_patient_api(patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Example API endpoint validation function.

        Returns:
            Dictionary with status and validation details
        """
        result = validate_patient(patient_data)

        if result.is_valid:
            return {
                "status": "success",
                "message": "Patient data is valid",
                "patient_id": patient_data.get("id")
            }
        else:
            return {
                "status": "error",
                "message": "Patient data validation failed",
                "errors": [error.to_dict() for error in result.errors],
                "warnings": result.warnings
            }

    # Test with valid patient
    valid_patient = {
        "resourceType": "Patient",
        "id": "api-test-1",
        "name": [{"family": "API", "given": ["Test"]}]
    }

    # Test with invalid patient
    invalid_patient = {
        "resourceType": "Patient",
        "name": "Invalid"  # Wrong type
    }

    print("Valid patient response:")
    print(json.dumps(validate_patient_api(valid_patient), indent=2))

    print("\nInvalid patient response:")
    print(json.dumps(validate_patient_api(invalid_patient), indent=2))
    print()


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("FHIR R4 Patient Validator - Usage Examples")
    print("="*70)

    example_1_minimal_valid_patient()
    example_2_complete_valid_patient()
    example_3_missing_required_fields()
    example_4_invalid_data_types()
    example_5_invalid_gender()
    example_6_invalid_date_format()
    example_7_future_birth_date()
    example_8_invalid_telecom()
    example_9_invalid_address()
    example_10_deceased_patient()
    example_11_age_calculation()
    example_12_batch_validation()
    example_13_json_output()
    example_14_custom_validator_usage()
    example_15_integration_pattern()

    print("="*70)
    print("All examples completed!")
    print("="*70)


if __name__ == "__main__":
    main()
