#!/usr/bin/env node

/**
 * EMR Mock Data Generator CLI
 * Command-line tool to generate mock patient data for testing
 */

import { writeFileSync } from 'fs';
import { generatePatients } from './generator.js';
import type { GeneratorConfig } from './types.js';

/**
 * Parse command line arguments
 */
function parseArgs(): GeneratorConfig {
  const args = process.argv.slice(2);

  const config: GeneratorConfig = {
    count: 10, // Default to 10 patients
    abnormalVitalsPercentage: 20,
    abnormalLabsPercentage: 20,
    minAge: 18,
    maxAge: 90,
  };

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];

    switch (arg) {
      case '-n':
      case '--count':
        config.count = parseInt(args[++i], 10);
        break;
      case '-v':
      case '--abnormal-vitals':
        config.abnormalVitalsPercentage = parseInt(args[++i], 10);
        break;
      case '-l':
      case '--abnormal-labs':
        config.abnormalLabsPercentage = parseInt(args[++i], 10);
        break;
      case '-o':
      case '--output':
        // Output file will be handled separately
        break;
      case '-h':
      case '--help':
        printHelp();
        process.exit(0);
        break;
    }
  }

  return config;
}

/**
 * Get output filename from arguments or use default
 */
function getOutputFilename(): string {
  const args = process.argv.slice(2);
  const outputIndex = args.findIndex(arg => arg === '-o' || arg === '--output');

  if (outputIndex !== -1 && outputIndex + 1 < args.length) {
    return args[outputIndex + 1];
  }

  // Default filename with timestamp
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').split('T')[0];
  return `mock-patients-${timestamp}.json`;
}

/**
 * Print usage help
 */
function printHelp(): void {
  console.log(`
EMR Mock Data Generator - CLI Tool

Usage:
  npm run dev -- [options]
  npm start -- [options]

Options:
  -n, --count <number>              Number of patients to generate (default: 10)
  -v, --abnormal-vitals <percent>   Percentage of patients with abnormal vitals (default: 20)
  -l, --abnormal-labs <percent>     Percentage of patients with abnormal labs (default: 20)
  -o, --output <filename>           Output JSON filename (default: mock-patients-YYYY-MM-DD.json)
  -h, --help                        Show this help message

Examples:
  # Generate 10 patients with default settings
  npm run dev

  # Generate 50 patients
  npm run dev -- -n 50

  # Generate 100 patients with 30% abnormal vitals and 25% abnormal labs
  npm run dev -- -n 100 -v 30 -l 25

  # Generate patients and save to specific file
  npm run dev -- -n 20 -o patients.json

Output:
  The generated patient data will be saved as a JSON file containing an array of patient records.
  Each record includes demographics, vital signs, and laboratory results.
  `);
}

/**
 * Format and display summary statistics
 */
function printSummary(config: GeneratorConfig, filename: string): void {
  console.log('\n✅ EMR Mock Data Generation Complete!\n');
  console.log('📊 Summary:');
  console.log(`  • Patients generated: ${config.count}`);
  console.log(`  • Abnormal vitals: ~${config.abnormalVitalsPercentage}%`);
  console.log(`  • Abnormal labs: ~${config.abnormalLabsPercentage}%`);
  console.log(`  • Output file: ${filename}\n`);
  console.log('📋 Generated data includes:');
  console.log('  ✓ Demographics (MRN, name, DOB, contact info)');
  console.log('  ✓ Vital Signs (BP, HR, temp, SpO2, height, weight, BMI)');
  console.log('  ✓ Complete Blood Count (CBC)');
  console.log('  ✓ Basic Metabolic Panel (BMP)');
  console.log('  ✓ Liver Function Tests (LFT)');
  console.log('  ✓ Lipid Panel\n');
}

/**
 * Main execution function
 */
function main(): void {
  try {
    console.log('🏥 EMR Mock Data Generator\n');

    // Parse configuration from command line arguments
    const config = parseArgs();
    const outputFilename = getOutputFilename();

    console.log('⚙️  Configuration:');
    console.log(`  • Count: ${config.count} patients`);
    console.log(`  • Abnormal vitals: ${config.abnormalVitalsPercentage}%`);
    console.log(`  • Abnormal labs: ${config.abnormalLabsPercentage}%\n`);

    console.log('🔄 Generating patient data...\n');

    // Generate patients
    const patients = generatePatients(config);

    // Write to JSON file
    const jsonOutput = JSON.stringify(patients, null, 2);
    writeFileSync(outputFilename, jsonOutput, 'utf-8');

    // Display summary
    printSummary(config, outputFilename);

    console.log('💡 Tip: Use this data for testing healthcare applications, EMR systems,');
    console.log('   or FHIR integration workflows.\n');

  } catch (error) {
    console.error('❌ Error generating patient data:');
    console.error(error);
    process.exit(1);
  }
}

// Run the CLI
main();
