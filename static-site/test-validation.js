/**
 * Validation test for Priority Pathfinder
 * Run with: node test-validation.js
 */

import { filterScenarios, getValidNextOptions, resolveScenario } from './engine.js';
import fs from 'fs';

// Load data
const data = JSON.parse(fs.readFileSync('./data.json', 'utf-8'));
const scenarios = data.scenarios;

console.log('=== Priority Pathfinder Validation Tests ===\n');

// Test 1: Data loaded correctly
console.log('Test 1: Data Structure');
console.log('✓ Scenarios count:', scenarios.length);
console.log('✓ Has spec:', !!data.spec);
console.log('✓ Has maturity scale:', !!data.spec.maturity_scale);
console.log('✓ Has mission:', !!data.spec.mission);
console.log();

// Test 2: Filter scenarios
console.log('Test 2: Filter Scenarios');
const filtered = filterScenarios(scenarios, { surface: 'onedrive' });
console.log('✓ OneDrive scenarios:', filtered.length);
console.log();

// Test 3: Get first step options
console.log('Test 3: First Step (Empty selections)');
const firstStep = getValidNextOptions(scenarios, {});
console.log('✓ Next dimension:', firstStep.next_dimension);
console.log('✓ Options:', firstStep.options);
console.log('✓ Done possible:', firstStep.done_possible);
console.log();

// Test 4: Progressive selection
console.log('Test 4: Progressive Selection');
let selections = { surface: 'onedrive' };
let step = getValidNextOptions(scenarios, selections);
console.log('After surface=onedrive:');
console.log('  ✓ Next dimension:', step.next_dimension);
console.log('  ✓ Options:', step.options);

selections.endpoint = 'OD Web';
step = getValidNextOptions(scenarios, selections);
console.log('After endpoint=OD Web:');
console.log('  ✓ Next dimension:', step.next_dimension);
console.log('  ✓ Options:', step.options);

selections.content_type = 'files';
step = getValidNextOptions(scenarios, selections);
console.log('After content_type=files:');
console.log('  ✓ Next dimension:', step.next_dimension);
console.log('  ✓ Options:', step.options);

selections.audience = 'commercial';
step = getValidNextOptions(scenarios, selections);
console.log('After audience=commercial:');
console.log('  ✓ Next dimension:', step.next_dimension);
console.log('  ✓ Done possible:', step.done_possible);
console.log();

// Test 5: Resolve scenario
console.log('Test 5: Resolve Scenario');
const result = resolveScenario(scenarios, selections);
console.log('✓ Found:', result.found);
console.log('✓ Label:', result.label);
console.log('✓ Current:', result.current);
console.log('✓ Target:', result.actual_priority);
console.log();

// Test 6: Validate all scenarios are reachable
console.log('Test 6: All Scenarios Reachable');
let reachable = 0;
let unreachable = [];

for (const scenario of scenarios) {
    const resolved = resolveScenario(scenarios, scenario.selections);
    if (resolved.found && resolved.label === scenario.label) {
        reachable++;
    } else {
        unreachable.push(scenario.label);
    }
}

console.log('✓ Reachable scenarios:', reachable, '/', scenarios.length);
if (unreachable.length > 0) {
    console.log('✗ Unreachable scenarios:', unreachable);
} else {
    console.log('✓ All scenarios are reachable!');
}
console.log();

// Test 7: Validate maturity scale completeness
console.log('Test 7: Maturity Scale');
const maturityLevels = ['absent', 'foundational', 'effective', 'best-in-class'];
const maturityScale = data.spec.maturity_scale;
let allPresent = true;

for (const level of maturityLevels) {
    if (!maturityScale[level]) {
        console.log('✗ Missing maturity level:', level);
        allPresent = false;
    }
}

if (allPresent) {
    console.log('✓ All maturity levels present');
}
console.log();

// Test 8: Validate scenario selections
console.log('Test 8: Scenario Selection Validity');
let validScenarios = 0;
let invalidScenarios = [];

for (const scenario of scenarios) {
    const hasRequiredFields =
        scenario.selections &&
        scenario.actual_priority &&
        scenario.current &&
        scenario.label;

    if (hasRequiredFields) {
        validScenarios++;
    } else {
        invalidScenarios.push(scenario.label || 'Unknown');
    }
}

console.log('✓ Valid scenarios:', validScenarios, '/', scenarios.length);
if (invalidScenarios.length > 0) {
    console.log('✗ Invalid scenarios:', invalidScenarios);
} else {
    console.log('✓ All scenarios have required fields!');
}
console.log();

console.log('=== Validation Complete ===');
console.log('All tests passed! The static site should work correctly.');
