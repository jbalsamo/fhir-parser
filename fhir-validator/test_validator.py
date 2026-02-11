"""
Test Suite for FHIR R4 Patient Resource Validator

Tests all validation rules including:
- Required fields validation
- Data type validation
- Date format and logic validation
- Allowed values (enums)
- Edge cases and boundary conditions
"""

import pytest
from datetime import datetime, timedelta
from validator import (
    FHIRPatientValidator,
    ValidationResult,
    ValidationError,
    validate_patient,
    calculate_age,
)


class TestValidPatient:
    """Tests for valid FHIR Patient resources."""

    def test_minimal_valid_patient(self):
        """Test a minimal valid patient with only required fields."""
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
        result = validate_patient(patient)
        assert result.is_valid
        assert len(result.errors) == 0

    def test_complete_valid_patient(self):
        """Test a complete valid patient with all fields."""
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
            ],
            "deceased": False
        }
        result = validate_patient(patient)
        assert result.is_valid
        assert len(result.errors) == 0


class TestRequiredFields:
    """Tests for required field validation."""

    def test_missing_resource_type(self):
        """Test validation fails when resourceType is missing."""
        patient = {
            "id": "test-123",
            "name": [{"family": "Doe", "given": ["John"]}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any(e.field == "resourceType" for e in result.errors)

    def test_wrong_resource_type(self):
        """Test validation fails when resourceType is not 'Patient'."""
        patient = {
            "resourceType": "Observation",
            "id": "test-123",
            "name": [{"family": "Doe", "given": ["John"]}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        error = next(e for e in result.errors if e.field == "resourceType")
        assert "Expected 'Patient'" in error.message

    def test_missing_name(self):
        """Test validation fails when name array is missing."""
        patient = {
            "resourceType": "Patient",
            "id": "test-123"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any(e.field == "name" for e in result.errors)

    def test_empty_name_array(self):
        """Test validation fails when name array is empty."""
        patient = {
            "resourceType": "Patient",
            "id": "test-123",
            "name": []
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("empty array" in e.message for e in result.errors)


class TestDataTypes:
    """Tests for data type validation."""

    def test_non_dict_patient(self):
        """Test validation fails when patient is not a dictionary."""
        patient = "not a dictionary"
        result = validate_patient(patient)
        assert not result.is_valid
        assert result.errors[0].field == "root"

    def test_non_string_resource_type(self):
        """Test validation fails when resourceType is not a string."""
        patient = {
            "resourceType": 123,
            "id": "test",
            "name": [{"family": "Doe"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors if e.field == "resourceType")

    def test_non_string_id(self):
        """Test validation fails when id is not a string."""
        patient = {
            "resourceType": "Patient",
            "id": 12345,
            "name": [{"family": "Doe"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any(e.field == "id" for e in result.errors)

    def test_empty_string_id(self):
        """Test validation fails when id is an empty string."""
        patient = {
            "resourceType": "Patient",
            "id": "   ",
            "name": [{"family": "Doe"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("cannot be empty" in e.message for e in result.errors if e.field == "id")

    def test_name_not_array(self):
        """Test validation fails when name is not an array."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": "John Doe"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an array" in e.message for e in result.errors if e.field == "name")

    def test_name_entry_not_object(self):
        """Test validation fails when name entry is not an object."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": ["John Doe"]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an object" in e.message for e in result.errors)

    def test_given_name_not_array(self):
        """Test validation fails when given names is not an array."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe", "given": "John"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an array" in e.message for e in result.errors)

    def test_active_not_boolean(self):
        """Test validation fails when active is not a boolean."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "active": "true"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a boolean" in e.message for e in result.errors if e.field == "active")


class TestDateValidation:
    """Tests for date field validation."""

    def test_invalid_date_format(self):
        """Test validation fails for invalid date format."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "birthDate": "05/15/1990"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("YYYY-MM-DD format" in e.message for e in result.errors)

    def test_birthdate_not_string(self):
        """Test validation fails when birthDate is not a string."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "birthDate": 19900515
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors if e.field == "birthDate")

    def test_future_birthdate(self):
        """Test validation fails for future birth date."""
        future_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "birthDate": future_date
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("cannot be in the future" in e.message for e in result.errors)

    def test_invalid_date_value(self):
        """Test validation fails for invalid date value."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "birthDate": "1990-13-45"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any(e.field == "birthDate" for e in result.errors)

    def test_very_old_birthdate_warning(self):
        """Test warning is generated for very old birth date."""
        old_date = (datetime.now() - timedelta(days=365 * 160)).strftime("%Y-%m-%d")
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "birthDate": old_date
        }
        result = validate_patient(patient)
        assert len(result.warnings) > 0
        assert any("unusual" in w for w in result.warnings)


class TestGenderValidation:
    """Tests for gender field validation."""

    def test_valid_genders(self):
        """Test all valid gender values are accepted."""
        valid_genders = ["male", "female", "other", "unknown"]
        for gender in valid_genders:
            patient = {
                "resourceType": "Patient",
                "id": "test",
                "name": [{"family": "Doe"}],
                "gender": gender
            }
            result = validate_patient(patient)
            assert result.is_valid

    def test_invalid_gender(self):
        """Test validation fails for invalid gender value."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "gender": "non-binary"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("Invalid gender" in e.message for e in result.errors)

    def test_gender_not_string(self):
        """Test validation fails when gender is not a string."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "gender": 1
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors if e.field == "gender")


class TestTelecomValidation:
    """Tests for telecom array validation."""

    def test_telecom_not_array(self):
        """Test validation fails when telecom is not an array."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "telecom": {"system": "phone", "value": "123"}
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an array" in e.message for e in result.errors if e.field == "telecom")

    def test_telecom_entry_not_object(self):
        """Test validation fails when telecom entry is not an object."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "telecom": ["phone:123-4567"]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an object" in e.message for e in result.errors)

    def test_missing_telecom_value(self):
        """Test validation fails when telecom entry missing value."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "telecom": [{"system": "phone"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must have a 'value'" in e.message for e in result.errors)

    def test_invalid_telecom_system(self):
        """Test validation fails for invalid telecom system."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "telecom": [{"system": "telegram", "value": "@user"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("Invalid system" in e.message for e in result.errors)

    def test_invalid_telecom_use(self):
        """Test validation fails for invalid telecom use."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "telecom": [{"system": "phone", "value": "123", "use": "business"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("Invalid use" in e.message for e in result.errors)

    def test_valid_telecom_systems(self):
        """Test all valid telecom systems are accepted."""
        systems = ["phone", "fax", "email", "pager", "url", "sms", "other"]
        for system in systems:
            patient = {
                "resourceType": "Patient",
                "id": "test",
                "name": [{"family": "Doe"}],
                "telecom": [{"system": system, "value": "test"}]
            }
            result = validate_patient(patient)
            assert result.is_valid


class TestAddressValidation:
    """Tests for address array validation."""

    def test_address_not_array(self):
        """Test validation fails when address is not an array."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "address": {"city": "Springfield"}
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an array" in e.message for e in result.errors if e.field == "address")

    def test_invalid_address_use(self):
        """Test validation fails for invalid address use."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "address": [{"use": "vacation", "city": "Miami"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("Invalid use" in e.message for e in result.errors)

    def test_invalid_address_type(self):
        """Test validation fails for invalid address type."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "address": [{"type": "residential", "city": "Boston"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("Invalid type" in e.message for e in result.errors)

    def test_address_line_not_array(self):
        """Test validation fails when address line is not an array."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "address": [{"line": "123 Main St", "city": "Boston"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be an array" in e.message for e in result.errors)

    def test_address_line_entry_not_string(self):
        """Test validation fails when address line entry is not a string."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "address": [{"line": [123, "Main St"], "city": "Boston"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors)

    def test_address_fields_not_string(self):
        """Test validation fails when address fields are not strings."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "address": [{"city": 12345, "state": "IL"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors)


class TestNameValidation:
    """Tests for name field validation."""

    def test_invalid_name_use(self):
        """Test validation fails for invalid name use."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"use": "preferred", "family": "Doe"}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("Invalid name use" in e.message for e in result.errors)

    def test_valid_name_uses(self):
        """Test all valid name uses are accepted."""
        valid_uses = ["usual", "official", "temp", "nickname", "anonymous", "old", "maiden"]
        for use in valid_uses:
            patient = {
                "resourceType": "Patient",
                "id": "test",
                "name": [{"use": use, "family": "Doe"}]
            }
            result = validate_patient(patient)
            assert result.is_valid

    def test_family_not_string(self):
        """Test validation fails when family name is not a string."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": 123}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors)

    def test_given_name_entry_not_string(self):
        """Test validation fails when given name entry is not a string."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe", "given": ["John", 123]}]
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("must be a string" in e.message for e in result.errors)


class TestDeceasedValidation:
    """Tests for deceased field validation."""

    def test_deceased_boolean_valid(self):
        """Test deceased as boolean is valid."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "deceased": True
        }
        result = validate_patient(patient)
        assert result.is_valid

    def test_deceased_date_valid(self):
        """Test deceased as date string is valid."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "deceased": "2020-05-15"
        }
        result = validate_patient(patient)
        assert result.is_valid

    def test_deceased_invalid_date_format(self):
        """Test validation fails for invalid deceased date format."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "deceased": "05/15/2020"
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("YYYY-MM-DD format" in e.message for e in result.errors)

    def test_deceased_invalid_type(self):
        """Test validation fails for invalid deceased type."""
        patient = {
            "resourceType": "Patient",
            "id": "test",
            "name": [{"family": "Doe"}],
            "deceased": 123
        }
        result = validate_patient(patient)
        assert not result.is_valid
        assert any("boolean or date string" in e.message for e in result.errors)


class TestCalculateAge:
    """Tests for the calculate_age helper function."""

    def test_calculate_age_valid(self):
        """Test age calculation for valid birth date."""
        birth_date = "1990-05-15"
        age = calculate_age(birth_date)
        assert age is not None
        assert age > 0

    def test_calculate_age_birthday_not_yet(self):
        """Test age calculation when birthday hasn't occurred this year."""
        today = datetime.now()
        last_year = today.year - 25
        # Set birth date to tomorrow's date but last year
        tomorrow = today + timedelta(days=1)
        birth_date = f"{last_year}-{tomorrow.month:02d}-{tomorrow.day:02d}"
        age = calculate_age(birth_date)
        # Should be 24, not 25, if birthday hasn't occurred
        assert age == 24

    def test_calculate_age_birthday_already_occurred(self):
        """Test age calculation when birthday already occurred this year."""
        today = datetime.now()
        birth_year = today.year - 25
        # Set birth date to yesterday's date
        yesterday = today - timedelta(days=1)
        birth_date = f"{birth_year}-{yesterday.month:02d}-{yesterday.day:02d}"
        age = calculate_age(birth_date)
        # Should be 25 since birthday already occurred
        assert age == 25

    def test_calculate_age_invalid_format(self):
        """Test age calculation returns None for invalid format."""
        age = calculate_age("05/15/1990")
        assert age is None

    def test_calculate_age_invalid_date(self):
        """Test age calculation returns None for invalid date."""
        age = calculate_age("1990-13-45")
        assert age is None


class TestValidationResult:
    """Tests for ValidationResult class."""

    def test_validation_result_to_dict(self):
        """Test conversion of ValidationResult to dictionary."""
        result = ValidationResult()
        result.add_error("field1", "Error message", "bad_value")
        result.add_warning("Warning message")

        result_dict = result.to_dict()
        assert result_dict["valid"] is False
        assert result_dict["error_count"] == 1
        assert len(result_dict["errors"]) == 1
        assert len(result_dict["warnings"]) == 1
        assert result_dict["errors"][0]["field"] == "field1"
        assert result_dict["errors"][0]["message"] == "Error message"
        assert result_dict["errors"][0]["value"] == "bad_value"

    def test_validation_error_representation(self):
        """Test ValidationError string representation."""
        error = ValidationError("test.field", "Test error message")
        assert "test.field" in repr(error)
        assert "Test error message" in repr(error)

    def test_validation_result_representation(self):
        """Test ValidationResult string representation."""
        result = ValidationResult()
        assert "VALID" in repr(result)

        result.add_error("field", "error")
        assert "INVALID" in repr(result)
        assert "errors=1" in repr(result)


class TestMultipleErrors:
    """Tests that validation collects multiple errors."""

    def test_multiple_errors_collected(self):
        """Test that validation doesn't stop at first error."""
        patient = {
            "resourceType": "Observation",  # Wrong type
            "id": 123,  # Wrong type
            "name": "John Doe",  # Wrong type (should be array)
            "gender": "invalid",  # Invalid value
            "birthDate": "05/15/1990"  # Wrong format
        }
        result = validate_patient(patient)
        assert not result.is_valid
        # Should have at least 5 errors (one for each invalid field)
        assert len(result.errors) >= 5
