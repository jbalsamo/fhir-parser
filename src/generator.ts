/**
 * EMR Mock Data Generator
 * Generates clinically realistic patient data for testing healthcare applications
 */

import { faker } from '@faker-js/faker';
import type {
  PatientRecord,
  PatientDemographics,
  VitalSigns,
  LabResults,
  CompleteBloodCount,
  BasicMetabolicPanel,
  LiverFunctionTests,
  LipidPanel,
  Gender,
  BloodType,
  GeneratorConfig,
} from './types.js';

/**
 * Utility function to generate a value within a range
 * @param min Minimum value
 * @param max Maximum value
 * @param decimals Number of decimal places (default: 1)
 */
function randomInRange(min: number, max: number, decimals: number = 1): number {
  const value = faker.number.float({ min, max, fractionDigits: decimals });
  return Number(value.toFixed(decimals));
}

/**
 * Generate a value with potential for abnormal results
 * @param normalMin Normal range minimum
 * @param normalMax Normal range maximum
 * @param isAbnormal Whether to generate abnormal value
 * @param decimals Decimal places
 */
function generateClinicalValue(
  normalMin: number,
  normalMax: number,
  isAbnormal: boolean,
  decimals: number = 1
): number {
  if (!isAbnormal) {
    return randomInRange(normalMin, normalMax, decimals);
  }

  // 50% chance of high vs low abnormal
  const isHigh = faker.datatype.boolean();
  if (isHigh) {
    // 10-50% above normal max
    const minValue = normalMax * 1.1;
    const maxValue = normalMax * 1.5;
    return randomInRange(minValue, maxValue, decimals);
  } else {
    // 20-50% below normal min
    const minValue = normalMin * 0.5;
    const maxValue = normalMin * 0.8;
    // Ensure min < max and range is wide enough for decimal precision
    const actualMin = Math.min(minValue, maxValue);
    const actualMax = Math.max(minValue, maxValue);
    const range = actualMax - actualMin;
    const minRange = Math.pow(10, -decimals);

    if (range < minRange * 2) {
      // Range too small, use wider range
      return randomInRange(actualMin, actualMin + minRange * 10, decimals);
    }
    return randomInRange(actualMin, actualMax, decimals);
  }
}

/**
 * Generate a Medical Record Number (MRN)
 * Format: MRN followed by 8 digits
 */
function generateMRN(): string {
  const number = faker.string.numeric(8);
  return `MRN${number}`;
}

/**
 * Generate a formatted SSN
 * Format: XXX-XX-XXXX
 */
function generateSSN(): string {
  const part1 = faker.string.numeric(3);
  const part2 = faker.string.numeric(2);
  const part3 = faker.string.numeric(4);
  return `${part1}-${part2}-${part3}`;
}

/**
 * Generate patient demographics
 */
export function generateDemographics(): PatientDemographics {
  // Generate gender first to inform name generation
  const genderOptions: Gender[] = ['male', 'female'];
  const gender = faker.helpers.arrayElement(genderOptions);

  const sexType = gender === 'male' ? 'male' : 'female';
  const firstName = faker.person.firstName(sexType);
  const lastName = faker.person.lastName();

  // Generate DOB for adults (18-90 years old by default)
  const age = faker.number.int({ min: 18, max: 90 });
  const dateOfBirth = faker.date.birthdate({ min: age, max: age, mode: 'age' });
  const dobString = dateOfBirth.toISOString().split('T')[0];

  const bloodTypes: BloodType[] = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];
  const bloodType = faker.helpers.arrayElement(bloodTypes);

  return {
    mrn: generateMRN(),
    firstName,
    lastName,
    dateOfBirth: dobString,
    age,
    gender,
    bloodType,
    ssn: generateSSN(),
    phoneNumber: faker.phone.number(),
    email: faker.internet.email({ firstName, lastName }).toLowerCase(),
    address: {
      street: faker.location.streetAddress(),
      city: faker.location.city(),
      state: faker.location.state({ abbreviated: true }),
      zipCode: faker.location.zipCode(),
    },
  };
}

/**
 * Calculate BMI from height (cm) and weight (kg)
 * BMI = weight(kg) / (height(m))²
 */
function calculateBMI(heightCm: number, weightKg: number): number {
  const heightM = heightCm / 100;
  return Number((weightKg / (heightM * heightM)).toFixed(1));
}

/**
 * Generate vital signs
 * @param isAbnormal Whether to generate abnormal values
 * @param gender Patient gender (affects some reference ranges)
 */
export function generateVitalSigns(
  isAbnormal: boolean = false,
  gender: Gender = 'male'
): VitalSigns {
  // Blood Pressure: Normal 90-120 / 60-80 mmHg
  const bloodPressureSystolic = Math.round(
    generateClinicalValue(90, 120, isAbnormal, 0)
  );
  const bloodPressureDiastolic = Math.round(
    generateClinicalValue(60, 80, isAbnormal, 0)
  );

  // Heart Rate: Normal 60-100 bpm
  const heartRate = Math.round(generateClinicalValue(60, 100, isAbnormal, 0));

  // Respiratory Rate: Normal 12-20 breaths/min
  const respiratoryRate = Math.round(
    generateClinicalValue(12, 20, isAbnormal, 0)
  );

  // Temperature: Normal 97.0-99.0°F
  const temperatureFahrenheit = generateClinicalValue(97.0, 99.0, isAbnormal, 1);

  // Oxygen Saturation: Normal 95-100%
  const oxygenSaturation = Math.round(
    generateClinicalValue(95, 100, isAbnormal, 0)
  );

  // Height: Average adult range 150-190 cm
  const heightCm = randomInRange(150, 190, 1);

  // Weight: Healthy range based on height (BMI 18.5-24.9)
  const heightM = heightCm / 100;
  const minWeight = 18.5 * heightM * heightM;
  const maxWeight = 24.9 * heightM * heightM;
  const weightKg = randomInRange(minWeight, maxWeight, 1);

  const bmi = calculateBMI(heightCm, weightKg);

  return {
    timestamp: new Date().toISOString(),
    bloodPressureSystolic,
    bloodPressureDiastolic,
    heartRate,
    respiratoryRate,
    temperatureFahrenheit,
    oxygenSaturation,
    heightCm,
    weightKg,
    bmi,
  };
}

/**
 * Generate Complete Blood Count (CBC)
 * @param isAbnormal Whether to generate abnormal values
 * @param gender Patient gender (affects reference ranges)
 */
function generateCBC(
  isAbnormal: boolean = false,
  gender: Gender = 'male'
): CompleteBloodCount {
  // WBC: Normal 4.5-11.0 ×10⁹/L
  const wbc = generateClinicalValue(4.5, 11.0, isAbnormal, 1);

  // RBC: Male 4.5-5.9, Female 4.1-5.1 ×10¹²/L
  const rbcMin = gender === 'female' ? 4.1 : 4.5;
  const rbcMax = gender === 'female' ? 5.1 : 5.9;
  const rbc = generateClinicalValue(rbcMin, rbcMax, isAbnormal, 2);

  // Hemoglobin: Male 13.5-17.5, Female 12.0-15.5 g/dL
  const hgbMin = gender === 'female' ? 12.0 : 13.5;
  const hgbMax = gender === 'female' ? 15.5 : 17.5;
  const hemoglobin = generateClinicalValue(hgbMin, hgbMax, isAbnormal, 1);

  // Hematocrit: Male 38.8-50.0, Female 34.9-44.5 %
  const hctMin = gender === 'female' ? 34.9 : 38.8;
  const hctMax = gender === 'female' ? 44.5 : 50.0;
  const hematocrit = generateClinicalValue(hctMin, hctMax, isAbnormal, 1);

  // Platelets: Normal 150-400 ×10⁹/L
  const platelets = Math.round(generateClinicalValue(150, 400, isAbnormal, 0));

  return {
    wbc,
    rbc,
    hemoglobin,
    hematocrit,
    platelets,
  };
}

/**
 * Generate Basic Metabolic Panel (BMP)
 * @param isAbnormal Whether to generate abnormal values
 * @param gender Patient gender
 */
function generateBMP(
  isAbnormal: boolean = false,
  gender: Gender = 'male'
): BasicMetabolicPanel {
  // Sodium: Normal 136-145 mmol/L
  const sodium = Math.round(generateClinicalValue(136, 145, isAbnormal, 0));

  // Potassium: Normal 3.5-5.0 mmol/L
  const potassium = generateClinicalValue(3.5, 5.0, isAbnormal, 1);

  // Chloride: Normal 96-106 mmol/L
  const chloride = Math.round(generateClinicalValue(96, 106, isAbnormal, 0));

  // CO2: Normal 23-29 mmol/L
  const co2 = Math.round(generateClinicalValue(23, 29, isAbnormal, 0));

  // BUN: Normal 7-20 mg/dL
  const bun = Math.round(generateClinicalValue(7, 20, isAbnormal, 0));

  // Creatinine: Male 0.7-1.3, Female 0.6-1.1 mg/dL
  const creatinineMin = gender === 'female' ? 0.6 : 0.7;
  const creatinineMax = gender === 'female' ? 1.1 : 1.3;
  const creatinine = generateClinicalValue(
    creatinineMin,
    creatinineMax,
    isAbnormal,
    2
  );

  // Glucose: Fasting normal 70-100 mg/dL
  const glucose = Math.round(generateClinicalValue(70, 100, isAbnormal, 0));

  // Calcium: Normal 8.5-10.5 mg/dL
  const calcium = generateClinicalValue(8.5, 10.5, isAbnormal, 1);

  return {
    sodium,
    potassium,
    chloride,
    co2,
    bun,
    creatinine,
    glucose,
    calcium,
  };
}

/**
 * Generate Liver Function Tests (LFTs)
 * @param isAbnormal Whether to generate abnormal values
 */
function generateLFT(isAbnormal: boolean = false): LiverFunctionTests {
  // AST: Normal 10-40 U/L
  const ast = Math.round(generateClinicalValue(10, 40, isAbnormal, 0));

  // ALT: Normal 7-56 U/L
  const alt = Math.round(generateClinicalValue(7, 56, isAbnormal, 0));

  // Alkaline Phosphatase: Normal 44-147 U/L
  const alkalinePhosphatase = Math.round(
    generateClinicalValue(44, 147, isAbnormal, 0)
  );

  // Total Bilirubin: Normal 0.1-1.2 mg/dL
  const totalBilirubin = generateClinicalValue(0.1, 1.2, isAbnormal, 1);

  // Albumin: Normal 3.5-5.5 g/dL
  const albumin = generateClinicalValue(3.5, 5.5, isAbnormal, 1);

  // Total Protein: Normal 6.0-8.3 g/dL
  const totalProtein = generateClinicalValue(6.0, 8.3, isAbnormal, 1);

  return {
    ast,
    alt,
    alkalinePhosphatase,
    totalBilirubin,
    albumin,
    totalProtein,
  };
}

/**
 * Generate Lipid Panel
 * @param isAbnormal Whether to generate abnormal values
 */
function generateLipidPanel(isAbnormal: boolean = false): LipidPanel {
  // Total Cholesterol: Desirable <200 mg/dL
  const totalCholesterol = Math.round(
    generateClinicalValue(120, 200, isAbnormal, 0)
  );

  // HDL Cholesterol: Optimal >60 mg/dL
  const hdlCholesterol = Math.round(
    generateClinicalValue(40, 80, isAbnormal, 0)
  );

  // LDL Cholesterol: Optimal <100 mg/dL
  const ldlCholesterol = Math.round(
    generateClinicalValue(50, 100, isAbnormal, 0)
  );

  // Triglycerides: Normal <150 mg/dL
  const triglycerides = Math.round(
    generateClinicalValue(50, 150, isAbnormal, 0)
  );

  return {
    totalCholesterol,
    hdlCholesterol,
    ldlCholesterol,
    triglycerides,
  };
}

/**
 * Generate complete lab results
 * @param isAbnormal Whether to generate abnormal values
 * @param gender Patient gender (affects some reference ranges)
 */
export function generateLabResults(
  isAbnormal: boolean = false,
  gender: Gender = 'male'
): LabResults {
  return {
    timestamp: new Date().toISOString(),
    cbc: generateCBC(isAbnormal, gender),
    bmp: generateBMP(isAbnormal, gender),
    lft: generateLFT(isAbnormal),
    lipidPanel: generateLipidPanel(isAbnormal),
  };
}

/**
 * Generate a complete patient record
 * @param config Optional configuration for abnormal value generation
 */
export function generatePatient(config?: {
  abnormalVitals?: boolean;
  abnormalLabs?: boolean;
}): PatientRecord {
  const demographics = generateDemographics();
  const abnormalVitals = config?.abnormalVitals ?? false;
  const abnormalLabs = config?.abnormalLabs ?? false;

  return {
    demographics,
    vitalSigns: generateVitalSigns(abnormalVitals, demographics.gender),
    labResults: generateLabResults(abnormalLabs, demographics.gender),
    recordCreatedAt: new Date().toISOString(),
  };
}

/**
 * Generate multiple patient records
 * @param config Configuration for batch generation
 */
export function generatePatients(config: GeneratorConfig): PatientRecord[] {
  const {
    count,
    abnormalVitalsPercentage = 20,
    abnormalLabsPercentage = 20,
  } = config;

  const patients: PatientRecord[] = [];

  for (let i = 0; i < count; i++) {
    // Determine if this patient should have abnormal values
    const abnormalVitals =
      faker.number.int({ min: 0, max: 100 }) < abnormalVitalsPercentage;
    const abnormalLabs =
      faker.number.int({ min: 0, max: 100 }) < abnormalLabsPercentage;

    patients.push(
      generatePatient({
        abnormalVitals,
        abnormalLabs,
      })
    );
  }

  return patients;
}
