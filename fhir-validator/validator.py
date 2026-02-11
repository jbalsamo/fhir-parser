"""
FHIR R4 Patient Resource Validator

Validates FHIR R4 Patient resources according to the specification:
https://www.hl7.org/fhir/patient.html

This validator checks:
- Required fields
- Data types
- Date formats
- Allowed values (gender, telecom systems, etc.)
- Age calculations
- Structural integrity
"""

from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import re


class ValidationError:
    """Represents a single validation error."""

    def __init__(self, field: str, message: str, value: Any = None):
        """
        Initialize a validation error.

        Args:
            field: The field path where the error occurred (e.g., "name[0].family")
            message: Human-readable error message
            value: The invalid value that caused the error
        """
        self.field = field
        self.message = message
        self.value = value

    def to_dict(self) -> Dict[str, Any]:
        """Convert the error to a dictionary."""
        return {
            "field": self.field,
            "message": self.message,
            "value": self.value,
        }

    def __repr__(self) -> str:
        return f"ValidationError(field='{self.field}', message='{self.message}')"


class ValidationResult:
    """Result of validating a FHIR Patient resource."""

    def __init__(self):
        """Initialize an empty validation result."""
        self.errors: List[ValidationError] = []
        self.warnings: List[str] = []

    def add_error(self, field: str, message: str, value: Any = None) -> None:
        """Add a validation error."""
        self.errors.append(ValidationError(field, message, value))

    def add_warning(self, message: str) -> None:
        """Add a validation warning."""
        self.warnings.append(message)

    @property
    def is_valid(self) -> bool:
        """Check if the validation passed (no errors)."""
        return len(self.errors) == 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert the result to a dictionary."""
        return {
            "valid": self.is_valid,
            "error_count": len(self.errors),
            "errors": [error.to_dict() for error in self.errors],
            "warnings": self.warnings,
        }

    def __repr__(self) -> str:
        status = "VALID" if self.is_valid else "INVALID"
        return f"ValidationResult({status}, errors={len(self.errors)})"


class FHIRPatientValidator:
    """
    Validator for FHIR R4 Patient resources.

    Validates patient data according to FHIR R4 specification.
    """

    # FHIR R4 allowed values
    ALLOWED_GENDERS = {"male", "female", "other", "unknown"}
    ALLOWED_TELECOM_SYSTEMS = {"phone", "fax", "email", "pager", "url", "sms", "other"}
    ALLOWED_TELECOM_USES = {"home", "work", "temp", "old", "mobile"}
    ALLOWED_ADDRESS_USES = {"home", "work", "temp", "old", "billing"}
    ALLOWED_ADDRESS_TYPES = {"postal", "physical", "both"}

    # Date format regex (YYYY-MM-DD)
    DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

    def __init__(self):
        """Initialize the validator."""
        self.result = ValidationResult()

    def validate(self, patient: Dict[str, Any]) -> ValidationResult:
        """
        Validate a FHIR Patient resource.

        Args:
            patient: Dictionary containing patient data

        Returns:
            ValidationResult object with validation errors and warnings
        """
        self.result = ValidationResult()

        if not isinstance(patient, dict):
            self.result.add_error("root", "Patient must be a dictionary object", patient)
            return self.result

        # Validate required fields
        self._validate_resource_type(patient)
        self._validate_id(patient)
        self._validate_name(patient)

        # Validate optional fields if present
        if "gender" in patient:
            self._validate_gender(patient["gender"])

        if "birthDate" in patient:
            self._validate_birth_date(patient["birthDate"])

        if "telecom" in patient:
            self._validate_telecom(patient["telecom"])

        if "address" in patient:
            self._validate_address(patient["address"])

        if "active" in patient:
            self._validate_active(patient["active"])

        if "deceased" in patient:
            self._validate_deceased(patient)

        return self.result

    def _validate_resource_type(self, patient: Dict[str, Any]) -> None:
        """Validate the resourceType field."""
        if "resourceType" not in patient:
            self.result.add_error(
                "resourceType",
                "Required field 'resourceType' is missing"
            )
        elif not isinstance(patient["resourceType"], str):
            self.result.add_error(
                "resourceType",
                "Field 'resourceType' must be a string",
                patient["resourceType"]
            )
        elif patient["resourceType"] != "Patient":
            self.result.add_error(
                "resourceType",
                f"Expected 'Patient' but got '{patient['resourceType']}'",
                patient["resourceType"]
            )

    def _validate_id(self, patient: Dict[str, Any]) -> None:
        """Validate the id field."""
        if "id" not in patient:
            self.result.add_warning("Optional field 'id' is not present")
        elif not isinstance(patient["id"], str):
            self.result.add_error(
                "id",
                "Field 'id' must be a string",
                patient["id"]
            )
        elif not patient["id"].strip():
            self.result.add_error(
                "id",
                "Field 'id' cannot be empty",
                patient["id"]
            )

    def _validate_name(self, patient: Dict[str, Any]) -> None:
        """Validate the name array."""
        if "name" not in patient:
            self.result.add_error("name", "Required field 'name' is missing")
            return

        if not isinstance(patient["name"], list):
            self.result.add_error(
                "name",
                "Field 'name' must be an array",
                type(patient["name"]).__name__
            )
            return

        if len(patient["name"]) == 0:
            self.result.add_error("name", "Field 'name' cannot be empty array")
            return

        for idx, name in enumerate(patient["name"]):
            if not isinstance(name, dict):
                self.result.add_error(
                    f"name[{idx}]",
                    "Name entry must be an object",
                    type(name).__name__
                )
                continue

            # Validate name fields
            if "family" in name:
                if not isinstance(name["family"], str):
                    self.result.add_error(
                        f"name[{idx}].family",
                        "Field 'family' must be a string",
                        type(name["family"]).__name__
                    )

            if "given" in name:
                if not isinstance(name["given"], list):
                    self.result.add_error(
                        f"name[{idx}].given",
                        "Field 'given' must be an array",
                        type(name["given"]).__name__
                    )
                else:
                    for gidx, given in enumerate(name["given"]):
                        if not isinstance(given, str):
                            self.result.add_error(
                                f"name[{idx}].given[{gidx}]",
                                "Given name must be a string",
                                type(given).__name__
                            )

            if "use" in name:
                allowed_uses = {"usual", "official", "temp", "nickname", "anonymous", "old", "maiden"}
                if name["use"] not in allowed_uses:
                    self.result.add_error(
                        f"name[{idx}].use",
                        f"Invalid name use: '{name['use']}'. Must be one of {allowed_uses}",
                        name["use"]
                    )

    def _validate_gender(self, gender: Any) -> None:
        """Validate the gender field."""
        if not isinstance(gender, str):
            self.result.add_error(
                "gender",
                "Field 'gender' must be a string",
                type(gender).__name__
            )
        elif gender not in self.ALLOWED_GENDERS:
            self.result.add_error(
                "gender",
                f"Invalid gender: '{gender}'. Must be one of {self.ALLOWED_GENDERS}",
                gender
            )

    def _validate_birth_date(self, birth_date: Any) -> None:
        """Validate the birthDate field."""
        if not isinstance(birth_date, str):
            self.result.add_error(
                "birthDate",
                "Field 'birthDate' must be a string",
                type(birth_date).__name__
            )
            return

        if not self.DATE_PATTERN.match(birth_date):
            self.result.add_error(
                "birthDate",
                "Field 'birthDate' must be in YYYY-MM-DD format",
                birth_date
            )
            return

        # Validate it's a valid date
        try:
            date_obj = datetime.strptime(birth_date, "%Y-%m-%d")

            # Check if date is not in the future
            if date_obj > datetime.now():
                self.result.add_error(
                    "birthDate",
                    "Birth date cannot be in the future",
                    birth_date
                )

            # Check if date is reasonable (not too far in past)
            age = (datetime.now() - date_obj).days // 365
            if age > 150:
                self.result.add_warning(
                    f"Birth date indicates age of {age} years, which is unusual"
                )

        except ValueError:
            self.result.add_error(
                "birthDate",
                "Invalid date value",
                birth_date
            )

    def _validate_telecom(self, telecom: Any) -> None:
        """Validate the telecom array."""
        if not isinstance(telecom, list):
            self.result.add_error(
                "telecom",
                "Field 'telecom' must be an array",
                type(telecom).__name__
            )
            return

        for idx, contact in enumerate(telecom):
            if not isinstance(contact, dict):
                self.result.add_error(
                    f"telecom[{idx}]",
                    "Telecom entry must be an object",
                    type(contact).__name__
                )
                continue

            # Validate system
            if "system" in contact:
                if contact["system"] not in self.ALLOWED_TELECOM_SYSTEMS:
                    self.result.add_error(
                        f"telecom[{idx}].system",
                        f"Invalid system: '{contact['system']}'. Must be one of {self.ALLOWED_TELECOM_SYSTEMS}",
                        contact["system"]
                    )

            # Validate value
            if "value" not in contact:
                self.result.add_error(
                    f"telecom[{idx}].value",
                    "Telecom entry must have a 'value' field"
                )
            elif not isinstance(contact["value"], str):
                self.result.add_error(
                    f"telecom[{idx}].value",
                    "Telecom value must be a string",
                    type(contact["value"]).__name__
                )

            # Validate use
            if "use" in contact:
                if contact["use"] not in self.ALLOWED_TELECOM_USES:
                    self.result.add_error(
                        f"telecom[{idx}].use",
                        f"Invalid use: '{contact['use']}'. Must be one of {self.ALLOWED_TELECOM_USES}",
                        contact["use"]
                    )

    def _validate_address(self, address: Any) -> None:
        """Validate the address array."""
        if not isinstance(address, list):
            self.result.add_error(
                "address",
                "Field 'address' must be an array",
                type(address).__name__
            )
            return

        for idx, addr in enumerate(address):
            if not isinstance(addr, dict):
                self.result.add_error(
                    f"address[{idx}]",
                    "Address entry must be an object",
                    type(addr).__name__
                )
                continue

            # Validate use
            if "use" in addr:
                if addr["use"] not in self.ALLOWED_ADDRESS_USES:
                    self.result.add_error(
                        f"address[{idx}].use",
                        f"Invalid use: '{addr['use']}'. Must be one of {self.ALLOWED_ADDRESS_USES}",
                        addr["use"]
                    )

            # Validate type
            if "type" in addr:
                if addr["type"] not in self.ALLOWED_ADDRESS_TYPES:
                    self.result.add_error(
                        f"address[{idx}].type",
                        f"Invalid type: '{addr['type']}'. Must be one of {self.ALLOWED_ADDRESS_TYPES}",
                        addr["type"]
                    )

            # Validate line (if present)
            if "line" in addr:
                if not isinstance(addr["line"], list):
                    self.result.add_error(
                        f"address[{idx}].line",
                        "Address line must be an array",
                        type(addr["line"]).__name__
                    )
                else:
                    for lidx, line in enumerate(addr["line"]):
                        if not isinstance(line, str):
                            self.result.add_error(
                                f"address[{idx}].line[{lidx}]",
                                "Address line must be a string",
                                type(line).__name__
                            )

            # Validate string fields
            for field in ["city", "state", "postalCode", "country"]:
                if field in addr and not isinstance(addr[field], str):
                    self.result.add_error(
                        f"address[{idx}].{field}",
                        f"Field '{field}' must be a string",
                        type(addr[field]).__name__
                    )

    def _validate_active(self, active: Any) -> None:
        """Validate the active field."""
        if not isinstance(active, bool):
            self.result.add_error(
                "active",
                "Field 'active' must be a boolean",
                type(active).__name__
            )

    def _validate_deceased(self, patient: Dict[str, Any]) -> None:
        """Validate deceased field (can be boolean or dateTime)."""
        deceased = patient["deceased"]

        # Can be either deceasedBoolean or deceasedDateTime
        if isinstance(deceased, bool):
            return  # Valid
        elif isinstance(deceased, str):
            # Should be a datetime string
            if not self.DATE_PATTERN.match(deceased):
                self.result.add_error(
                    "deceased",
                    "Deceased date must be in YYYY-MM-DD format",
                    deceased
                )
        else:
            self.result.add_error(
                "deceased",
                "Field 'deceased' must be a boolean or date string",
                type(deceased).__name__
            )


def validate_patient(patient: Dict[str, Any]) -> ValidationResult:
    """
    Convenience function to validate a FHIR Patient resource.

    Args:
        patient: Dictionary containing patient data

    Returns:
        ValidationResult object

    Example:
        >>> result = validate_patient(patient_data)
        >>> if result.is_valid:
        ...     print("Patient is valid!")
        ... else:
        ...     for error in result.errors:
        ...         print(f"{error.field}: {error.message}")
    """
    validator = FHIRPatientValidator()
    return validator.validate(patient)


def calculate_age(birth_date: str) -> Optional[int]:
    """
    Calculate age from birth date string.

    Args:
        birth_date: Date string in YYYY-MM-DD format

    Returns:
        Age in years, or None if date is invalid

    Example:
        >>> calculate_age("1990-05-15")
        33
    """
    try:
        birth = datetime.strptime(birth_date, "%Y-%m-%d")
        today = datetime.now()
        age = today.year - birth.year

        # Adjust if birthday hasn't occurred this year
        if (today.month, today.day) < (birth.month, birth.day):
            age -= 1

        return age
    except (ValueError, AttributeError):
        return None
