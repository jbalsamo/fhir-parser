/**
 * TypeScript interfaces for EMR patient data structures
 */

/**
 * Patient gender following FHIR standard
 */
export type Gender = 'male' | 'female' | 'other' | 'unknown';

/**
 * Blood type with Rh factor
 */
export type BloodType = 'A+' | 'A-' | 'B+' | 'B-' | 'AB+' | 'AB-' | 'O+' | 'O-';

/**
 * Patient demographic information
 */
export interface PatientDemographics {
  /** Medical Record Number - unique identifier */
  mrn: string;
  /** Patient's first name */
  firstName: string;
  /** Patient's last name */
  lastName: string;
  /** Date of birth in ISO format (YYYY-MM-DD) */
  dateOfBirth: string;
  /** Calculated age in years */
  age: number;
  /** Administrative gender */
  gender: Gender;
  /** Blood type */
  bloodType: BloodType;
  /** Social Security Number (formatted XXX-XX-XXXX) */
  ssn: string;
  /** Primary phone number */
  phoneNumber: string;
  /** Email address */
  email: string;
  /** Street address */
  address: {
    street: string;
    city: string;
    state: string;
    zipCode: string;
  };
}

/**
 * Vital signs measurements
 * Ranges based on adult normal values
 */
export interface VitalSigns {
  /** Timestamp of measurement */
  timestamp: string;
  /** Systolic blood pressure (mmHg) - Normal: 90-120 */
  bloodPressureSystolic: number;
  /** Diastolic blood pressure (mmHg) - Normal: 60-80 */
  bloodPressureDiastolic: number;
  /** Heart rate (beats per minute) - Normal: 60-100 */
  heartRate: number;
  /** Respiratory rate (breaths per minute) - Normal: 12-20 */
  respiratoryRate: number;
  /** Body temperature (°F) - Normal: 97.0-99.0 */
  temperatureFahrenheit: number;
  /** Oxygen saturation (%) - Normal: 95-100 */
  oxygenSaturation: number;
  /** Height in centimeters */
  heightCm: number;
  /** Weight in kilograms */
  weightKg: number;
  /** Body Mass Index - calculated from height/weight */
  bmi: number;
}

/**
 * Complete Blood Count (CBC) panel
 * Reference ranges for adults
 */
export interface CompleteBloodCount {
  /** White Blood Cell count (×10⁹/L) - Normal: 4.5-11.0 */
  wbc: number;
  /** Red Blood Cell count (×10¹²/L) - Normal: M: 4.5-5.9, F: 4.1-5.1 */
  rbc: number;
  /** Hemoglobin (g/dL) - Normal: M: 13.5-17.5, F: 12.0-15.5 */
  hemoglobin: number;
  /** Hematocrit (%) - Normal: M: 38.8-50.0, F: 34.9-44.5 */
  hematocrit: number;
  /** Platelet count (×10⁹/L) - Normal: 150-400 */
  platelets: number;
}

/**
 * Basic Metabolic Panel (BMP)
 * Electrolytes and kidney function markers
 */
export interface BasicMetabolicPanel {
  /** Sodium (mmol/L) - Normal: 136-145 */
  sodium: number;
  /** Potassium (mmol/L) - Normal: 3.5-5.0 */
  potassium: number;
  /** Chloride (mmol/L) - Normal: 96-106 */
  chloride: number;
  /** Carbon Dioxide (mmol/L) - Normal: 23-29 */
  co2: number;
  /** Blood Urea Nitrogen (mg/dL) - Normal: 7-20 */
  bun: number;
  /** Creatinine (mg/dL) - Normal: M: 0.7-1.3, F: 0.6-1.1 */
  creatinine: number;
  /** Glucose (mg/dL) - Fasting normal: 70-100 */
  glucose: number;
  /** Calcium (mg/dL) - Normal: 8.5-10.5 */
  calcium: number;
}

/**
 * Liver Function Tests (LFTs)
 */
export interface LiverFunctionTests {
  /** Aspartate Aminotransferase (U/L) - Normal: 10-40 */
  ast: number;
  /** Alanine Aminotransferase (U/L) - Normal: 7-56 */
  alt: number;
  /** Alkaline Phosphatase (U/L) - Normal: 44-147 */
  alkalinePhosphatase: number;
  /** Total Bilirubin (mg/dL) - Normal: 0.1-1.2 */
  totalBilirubin: number;
  /** Albumin (g/dL) - Normal: 3.5-5.5 */
  albumin: number;
  /** Total Protein (g/dL) - Normal: 6.0-8.3 */
  totalProtein: number;
}

/**
 * Lipid Panel
 * Cholesterol and triglyceride levels
 */
export interface LipidPanel {
  /** Total Cholesterol (mg/dL) - Desirable: <200 */
  totalCholesterol: number;
  /** HDL Cholesterol (mg/dL) - Optimal: >60 */
  hdlCholesterol: number;
  /** LDL Cholesterol (mg/dL) - Optimal: <100 */
  ldlCholesterol: number;
  /** Triglycerides (mg/dL) - Normal: <150 */
  triglycerides: number;
}

/**
 * All laboratory results for a patient
 */
export interface LabResults {
  /** Timestamp of sample collection */
  timestamp: string;
  /** Complete Blood Count */
  cbc: CompleteBloodCount;
  /** Basic Metabolic Panel */
  bmp: BasicMetabolicPanel;
  /** Liver Function Tests */
  lft: LiverFunctionTests;
  /** Lipid Panel */
  lipidPanel: LipidPanel;
}

/**
 * Complete patient record with demographics, vitals, and labs
 */
export interface PatientRecord {
  demographics: PatientDemographics;
  vitalSigns: VitalSigns;
  labResults: LabResults;
  /** ISO timestamp of record creation */
  recordCreatedAt: string;
}

/**
 * Configuration options for data generation
 */
export interface GeneratorConfig {
  /** Number of patients to generate */
  count: number;
  /** Percentage of patients with abnormal vital signs (0-100) */
  abnormalVitalsPercentage?: number;
  /** Percentage of patients with abnormal lab values (0-100) */
  abnormalLabsPercentage?: number;
  /** Minimum age for generated patients */
  minAge?: number;
  /** Maximum age for generated patients */
  maxAge?: number;
}
