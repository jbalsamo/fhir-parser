# EMR Mock Data Generator

A TypeScript-based mock data generator for Electronic Medical Record (EMR) systems. Generates clinically realistic patient data for testing healthcare applications, FHIR integrations, and EMR workflows.

## Features

- **Comprehensive Patient Demographics**: MRN, names, DOB, contact information, blood type
- **Vital Signs**: BP, heart rate, respiratory rate, temperature, SpO2, height, weight, BMI
- **Complete Blood Count (CBC)**: WBC, RBC, hemoglobin, hematocrit, platelets
- **Basic Metabolic Panel (BMP)**: Electrolytes, kidney function markers
- **Liver Function Tests (LFTs)**: AST, ALT, bilirubin, albumin
- **Lipid Panel**: Cholesterol levels, triglycerides
- **Configurable Abnormal Values**: Generate realistic abnormal lab results and vitals
- **Clinically Accurate Ranges**: All values based on adult reference ranges
- **TypeScript Types**: Full type safety with comprehensive interfaces

## Installation

```bash
# Install dependencies
npm install

# For development with ts-node
npm install -g tsx
```

## Usage

### Quick Start

Generate 10 patients with default settings:
```bash
npm run dev
```

### Custom Generation

Generate specific number of patients:
```bash
npm run dev -- -n 50
```

Generate with custom abnormal percentages:
```bash
npm run dev -- -n 100 -v 30 -l 25
```

Save to specific file:
```bash
npm run dev -- -n 20 -o my-patients.json
```

### CLI Options

- `-n, --count <number>` - Number of patients to generate (default: 10)
- `-v, --abnormal-vitals <percent>` - Percentage with abnormal vitals (default: 20)
- `-l, --abnormal-labs <percent>` - Percentage with abnormal labs (default: 20)
- `-o, --output <filename>` - Output filename (default: mock-patients-YYYY-MM-DD.json)
- `-h, --help` - Show help message

### Building for Production

```bash
# Compile TypeScript
npm run build

# Run compiled version
npm start
```

## Clinical Ranges

### Vital Signs (Adult Normal Ranges)
- **Blood Pressure**: 90-120 / 60-80 mmHg
- **Heart Rate**: 60-100 bpm
- **Respiratory Rate**: 12-20 breaths/min
- **Temperature**: 97.0-99.0°F
- **Oxygen Saturation**: 95-100%
- **BMI**: 18.5-24.9 (healthy weight)

### Laboratory Values

#### Complete Blood Count (CBC)
- WBC: 4.5-11.0 ×10⁹/L
- RBC: Male 4.5-5.9, Female 4.1-5.1 ×10¹²/L
- Hemoglobin: Male 13.5-17.5, Female 12.0-15.5 g/dL
- Hematocrit: Male 38.8-50.0, Female 34.9-44.5 %
- Platelets: 150-400 ×10⁹/L

#### Basic Metabolic Panel (BMP)
- Sodium: 136-145 mmol/L
- Potassium: 3.5-5.0 mmol/L
- Chloride: 96-106 mmol/L
- CO2: 23-29 mmol/L
- BUN: 7-20 mg/dL
- Creatinine: Male 0.7-1.3, Female 0.6-1.1 mg/dL
- Glucose: 70-100 mg/dL (fasting)
- Calcium: 8.5-10.5 mg/dL

#### Liver Function Tests (LFTs)
- AST: 10-40 U/L
- ALT: 7-56 U/L
- Alkaline Phosphatase: 44-147 U/L
- Total Bilirubin: 0.1-1.2 mg/dL
- Albumin: 3.5-5.5 g/dL
- Total Protein: 6.0-8.3 g/dL

#### Lipid Panel
- Total Cholesterol: <200 mg/dL (desirable)
- HDL Cholesterol: >60 mg/dL (optimal)
- LDL Cholesterol: <100 mg/dL (optimal)
- Triglycerides: <150 mg/dL

## Example Output

```json
{
  "demographics": {
    "mrn": "MRN12345678",
    "firstName": "John",
    "lastName": "Doe",
    "dateOfBirth": "1975-03-15",
    "age": 48,
    "gender": "male",
    "bloodType": "O+",
    "ssn": "123-45-6789",
    "phoneNumber": "(555) 123-4567",
    "email": "john.doe@email.com",
    "address": {
      "street": "123 Main St",
      "city": "Springfield",
      "state": "IL",
      "zipCode": "62701"
    }
  },
  "vitalSigns": {
    "timestamp": "2024-02-11T10:30:00.000Z",
    "bloodPressureSystolic": 118,
    "bloodPressureDiastolic": 76,
    "heartRate": 72,
    "respiratoryRate": 16,
    "temperatureFahrenheit": 98.2,
    "oxygenSaturation": 98,
    "heightCm": 175.5,
    "weightKg": 75.2,
    "bmi": 24.4
  },
  "labResults": {
    "timestamp": "2024-02-11T10:30:00.000Z",
    "cbc": {
      "wbc": 7.2,
      "rbc": 5.1,
      "hemoglobin": 15.2,
      "hematocrit": 44.1,
      "platelets": 250
    },
    "bmp": {
      "sodium": 140,
      "potassium": 4.2,
      "chloride": 102,
      "co2": 26,
      "bun": 14,
      "creatinine": 1.0,
      "glucose": 92,
      "calcium": 9.5
    },
    "lft": {
      "ast": 28,
      "alt": 32,
      "alkalinePhosphatase": 85,
      "totalBilirubin": 0.8,
      "albumin": 4.2,
      "totalProtein": 7.1
    },
    "lipidPanel": {
      "totalCholesterol": 180,
      "hdlCholesterol": 55,
      "ldlCholesterol": 95,
      "triglycerides": 120
    }
  },
  "recordCreatedAt": "2024-02-11T10:30:00.000Z"
}
```

## Use Cases

- **Testing EMR Systems**: Populate test environments with realistic patient data
- **FHIR Integration**: Generate test data for FHIR resource mapping
- **UI/UX Development**: Create realistic mock data for healthcare app interfaces
- **Performance Testing**: Generate large datasets for load testing
- **Training**: Provide sample data for healthcare IT training
- **Demo Environments**: Populate demo instances with realistic patient records

## TypeScript Types

All data structures are fully typed. Import types for use in your projects:

```typescript
import type { PatientRecord, VitalSigns, LabResults } from './types.js';
```

## License

MIT

## Contributing

Contributions welcome! Please ensure clinical ranges remain accurate and cite sources for any changes to reference ranges.
