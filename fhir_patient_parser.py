"""
FHIR R4 Patient Resource Parser

This module provides functionality to parse and extract information from
FHIR R4 Patient resources, including demographic data, contact information,
and calculated fields like age.
"""

import json
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from pathlib import Path


class FHIRPatientParser:
    """
    Parser for FHIR R4 Patient resources.

    This class provides methods to extract and format patient demographic
    information from FHIR-compliant JSON data.
    """

    def __init__(self, file_path: str):
        """
        Initialize the parser with a FHIR Patient JSON file.

        Args:
            file_path: Path to the FHIR Patient JSON file

        Raises:
            FileNotFoundError: If the specified file does not exist
            json.JSONDecodeError: If the file contains invalid JSON
        """
        self.file_path = Path(file_path)
        self.patient_data: Dict[str, Any] = {}
        self._load_patient_data()

    def _load_patient_data(self) -> None:
        """Load and validate patient data from JSON file."""
        if not self.file_path.exists():
            raise FileNotFoundError(f"Patient file not found: {self.file_path}")

        with open(self.file_path, 'r', encoding='utf-8') as f:
            self.patient_data = json.load(f)

        if self.patient_data.get('resourceType') != 'Patient':
            raise ValueError(
                f"Invalid resource type: {self.patient_data.get('resourceType')}. "
                "Expected 'Patient'"
            )

    def get_patient_id(self) -> Optional[str]:
        """
        Extract the patient ID.

        Returns:
            Patient ID or None if not found
        """
        return self.patient_data.get('id')

    def get_full_name(self) -> Optional[str]:
        """
        Extract the patient's full name from the name array.

        Prioritizes 'official' use names, falls back to first available name.
        Combines given names and family name into a single string.

        Returns:
            Full name as "GivenName(s) FamilyName" or None if not found
        """
        names = self.patient_data.get('name', [])
        if not names:
            return None

        # Try to find official name first
        official_name = next(
            (name for name in names if name.get('use') == 'official'),
            names[0]  # Fall back to first name
        )

        given_names = official_name.get('given', [])
        family_name = official_name.get('family', '')

        given_str = ' '.join(given_names) if given_names else ''
        full_name = f"{given_str} {family_name}".strip()

        return full_name if full_name else None

    def get_birth_date(self) -> Optional[str]:
        """
        Extract the patient's birth date.

        Returns:
            Birth date in YYYY-MM-DD format or None if not found
        """
        return self.patient_data.get('birthDate')

    def calculate_age(self) -> Optional[int]:
        """
        Calculate the patient's age based on birth date.

        Returns:
            Age in years or None if birth date is not available
        """
        birth_date_str = self.get_birth_date()
        if not birth_date_str:
            return None

        try:
            birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            today = date.today()
            age = today.year - birth_date.year

            # Adjust if birthday hasn't occurred this year
            if (today.month, today.day) < (birth_date.month, birth_date.day):
                age -= 1

            return age
        except ValueError:
            return None

    def get_gender(self) -> Optional[str]:
        """
        Extract the patient's gender.

        Returns:
            Gender (male, female, other, unknown) or None if not found
        """
        return self.patient_data.get('gender')

    def get_phone_numbers(self) -> List[str]:
        """
        Extract all phone numbers from telecom array.

        Returns:
            List of phone numbers with their use context (e.g., "home", "work")
        """
        telecoms = self.patient_data.get('telecom', [])
        phones = []

        for telecom in telecoms:
            if telecom.get('system') == 'phone':
                value = telecom.get('value', '')
                use = telecom.get('use', '')
                phone_str = f"{value} ({use})" if use else value
                if value:
                    phones.append(phone_str)

        return phones

    def get_emails(self) -> List[str]:
        """
        Extract all email addresses from telecom array.

        Returns:
            List of email addresses
        """
        telecoms = self.patient_data.get('telecom', [])
        emails = []

        for telecom in telecoms:
            if telecom.get('system') == 'email':
                value = telecom.get('value', '')
                if value:
                    emails.append(value)

        return emails

    def get_addresses(self) -> List[Dict[str, Any]]:
        """
        Extract all addresses from the address array.

        Returns:
            List of dictionaries containing formatted address information
        """
        addresses = self.patient_data.get('address', [])
        formatted_addresses = []

        for addr in addresses:
            formatted_addr = {
                'use': addr.get('use', 'unknown'),
                'lines': addr.get('line', []),
                'city': addr.get('city', ''),
                'state': addr.get('state', ''),
                'postal_code': addr.get('postalCode', ''),
                'country': addr.get('country', '')
            }
            formatted_addresses.append(formatted_addr)

        return formatted_addresses

    def format_address(self, address: Dict[str, Any]) -> str:
        """
        Format an address dictionary into a readable string.

        Args:
            address: Dictionary containing address components

        Returns:
            Formatted address string
        """
        lines = address.get('lines', [])
        city = address.get('city', '')
        state = address.get('state', '')
        postal = address.get('postal_code', '')
        country = address.get('country', '')
        use = address.get('use', '')

        parts = []
        if lines:
            parts.extend(lines)

        city_state_zip = ', '.join(filter(None, [city, state, postal]))
        if city_state_zip:
            parts.append(city_state_zip)

        if country:
            parts.append(country)

        address_str = '\n    '.join(parts)
        if use:
            return f"  {use.title()}: {address_str}"
        return f"  {address_str}"

    def print_patient_info(self) -> None:
        """
        Print all extracted patient information in a readable format.
        """
        print("=" * 60)
        print("FHIR PATIENT INFORMATION")
        print("=" * 60)

        # Patient ID
        patient_id = self.get_patient_id()
        print(f"\nPatient ID: {patient_id or 'Not provided'}")

        # Full Name
        full_name = self.get_full_name()
        print(f"Name: {full_name or 'Not provided'}")

        # Birth Date and Age
        birth_date = self.get_birth_date()
        age = self.calculate_age()
        birth_info = birth_date or 'Not provided'
        if age is not None:
            birth_info += f" (Age: {age} years)"
        print(f"Birth Date: {birth_info}")

        # Gender
        gender = self.get_gender()
        print(f"Gender: {gender.title() if gender else 'Not provided'}")

        # Phone Numbers
        phones = self.get_phone_numbers()
        print(f"\nPhone Number(s):")
        if phones:
            for phone in phones:
                print(f"  - {phone}")
        else:
            print("  Not provided")

        # Email Addresses
        emails = self.get_emails()
        print(f"\nEmail Address(es):")
        if emails:
            for email in emails:
                print(f"  - {email}")
        else:
            print("  Not provided")

        # Addresses
        addresses = self.get_addresses()
        print(f"\nAddress(es):")
        if addresses:
            for addr in addresses:
                print(self.format_address(addr))
        else:
            print("  Not provided")

        print("\n" + "=" * 60)


def parse_fhir_patient(file_path: str) -> FHIRPatientParser:
    """
    Convenience function to parse a FHIR Patient file and return the parser.

    Args:
        file_path: Path to the FHIR Patient JSON file

    Returns:
        FHIRPatientParser instance

    Raises:
        FileNotFoundError: If the file does not exist
        json.JSONDecodeError: If the file contains invalid JSON
        ValueError: If the resource is not a Patient resource
    """
    return FHIRPatientParser(file_path)


def main() -> None:
    """
    Main function demonstrating usage of the FHIR Patient parser.
    """
    import sys

    if len(sys.argv) < 2:
        print("Usage: python fhir_patient_parser.py <path_to_patient_json>")
        print("\nExample:")
        print("  python fhir_patient_parser.py sample_patient.json")
        sys.exit(1)

    file_path = sys.argv[1]

    try:
        parser = parse_fhir_patient(file_path)
        parser.print_patient_info()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format - {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
