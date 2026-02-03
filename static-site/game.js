/**
 * Priority Pathfinder - Game Logic
 * Handles UI interactions and game flow
 */

import { getValidNextOptions, resolveScenario } from './engine.js';

// Global state
let APP_DATA = null;
let selections = {};
let dimensions = [];
let history = [];
let isRevealed = false;

/**
 * Load data from data.json
 */
async function loadData() {
    try {
        const response = await fetch('./data.json');
        APP_DATA = await response.json();
        console.log('Data loaded successfully:', APP_DATA);
    } catch (error) {
        console.error('Failed to load data:', error);
        alert('Failed to load application data. Please refresh the page.');
    }
}

/**
 * Parse markdown-like text into HTML
 */
function parseMarkdown(text) {
    if (!text) return '';

    // Convert **text** to <strong>text</strong>
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

    // Convert *text* to <em>text</em>
    text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');

    return text;
}

/**
 * Render mission section
 */
function renderMission() {
    const missionDiv = document.getElementById('mission-content');
    if (missionDiv && APP_DATA.spec.mission) {
        missionDiv.innerHTML = `<p>${parseMarkdown(APP_DATA.spec.mission)}</p>`;
    }
}

/**
 * Render maturity scale progression
 */
function renderMaturityScale() {
    const maturityDiv = document.getElementById('maturity-scale-content');
    if (!maturityDiv || !APP_DATA.spec.maturity_scale) return;

    const maturityIcons = {
        'absent': '🚫',
        'foundational': '🌱',
        'effective': '👍',
        'best-in-class': '🌟'
    };

    const maturityColors = {
        'absent': '#ffd4d4',
        'foundational': '#ffa726',
        'effective': '#0078d4',
        'best-in-class': '#22c55e'
    };

    const maturityOrder = ['absent', 'foundational', 'effective', 'best-in-class'];

    let html = '<div class="progression-container"><div class="progression-items-wrapper">';

    maturityOrder.forEach((level, index) => {
        const descriptions = APP_DATA.spec.maturity_scale[level];
        if (!descriptions) return;

        const icon = maturityIcons[level];
        const color = maturityColors[level];

        let descriptionHTML = '<div class="progression-description">';
        descriptions.forEach(desc => {
            descriptionHTML += `<p>${parseMarkdown(desc)}</p>`;
        });
        descriptionHTML += '</div>';

        html += `
            <div class="progression-item">
                <div class="progression-node" style="background: ${color};">
                    <div class="progression-icon">${icon}</div>
                </div>
                <div class="progression-label">${level.replace(/-/g, ' ')}</div>
                ${descriptionHTML}
            </div>
        `;

        // Add line between items (except after last)
        if (index < maturityOrder.length - 1) {
            html += '<div class="progression-line"></div>';
        }
    });

    html += '</div></div>';
    maturityDiv.innerHTML = html;
}

/**
 * Initialize the app
 */
async function initApp() {
    await loadData();
    if (APP_DATA) {
        renderMission();
        renderMaturityScale();
    }
}

/**
 * Start the game
 */
function startGame() {
    document.getElementById('intro').style.display = 'none';
    document.getElementById('game').style.display = 'block';
    resetScenario();
}

/**
 * Reset scenario to start fresh
 */
async function resetScenario() {
    selections = {};
    dimensions = [];
    isRevealed = false;
    document.getElementById('steps').innerHTML = '';
    await loadNextStep();
}

/**
 * Clear history
 */
function clearHistory() {
    history = [];
    updateHistory();
}

/**
 * Load next step in the decision tree
 */
async function loadNextStep() {
    try {
        const data = getValidNextOptions(APP_DATA.scenarios, selections);

        if (data.error) {
            alert('Error: ' + data.error);
            return;
        }

        if (data.done_possible) {
            // Automatically reveal when selections are complete
            await autoReveal();
        } else {
            // Show next dimension selection
            showDimensionStep(data.next_dimension, data.options);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to load next step');
    }
}

/**
 * Show a dimension selection step
 */
function showDimensionStep(dimension, options) {
    // Track this dimension
    if (!dimensions.includes(dimension)) {
        dimensions.push(dimension);
    }

    // Render all steps
    renderSteps();
}

/**
 * Render all steps
 */
function renderSteps() {
    const stepsDiv = document.getElementById('steps');
    stepsDiv.innerHTML = '';

    dimensions.forEach((dim, index) => {
        const step = document.createElement('div');
        step.className = 'step';

        // Regular dimension step
        const isCompleted = selections.hasOwnProperty(dim);
        const isActive = !isCompleted && index === Object.keys(selections).length;

        if (isCompleted) {
            step.className = isRevealed ? 'step completed locked' : 'step completed';
            if (!isRevealed) {
                step.onclick = () => backtrack(dim);
            }
        } else if (isActive) {
            step.className = 'step active step-enter';
        } else {
            step.className = 'step pending';
        }

        const label = formatDimensionLabel(dim);
        step.innerHTML = `<div class="step-label">${label}</div>`;

        if (isCompleted) {
            step.innerHTML += `<div class="options">
                <button class="option-btn selected" disabled>${formatOptionLabel(selections[dim])}</button>
            </div>`;
        } else if (isActive) {
            step.innerHTML += `<div class="options options-enter" id="options-${dim}"></div>`;
            setTimeout(() => loadOptionsForDimension(dim), 0);
        } else {
            step.innerHTML += `<div style="color:#999;">Waiting...</div>`;
        }

        stepsDiv.appendChild(step);
    });

    // Add reveal result if revealed
    if (isRevealed && window.revealData) {
        const maturityIcons = {
            'absent': '🚫',
            'foundational': '🌱',
            'effective': '👍',
            'best-in-class': '🌟'
        };
        const maturityColors = {
            'absent': '#ffd4d4',
            'foundational': '#ffa726',
            'effective': '#0078d4',
            'best-in-class': '#22c55e'
        };

        const currentIcon = maturityIcons[window.revealData.current_priority] || '•';
        const targetIcon = maturityIcons[window.revealData.actual_priority] || '•';
        const targetColor = maturityColors[window.revealData.actual_priority] || '#22c55e';

        const resultStep = document.createElement('div');
        resultStep.className = 'step active reveal-card';
        resultStep.innerHTML = `
            <div class="reveal-container" style="border-color: ${targetColor};">
                <div class="reveal-scenario-label">${window.revealData.scenario_label}</div>
                <div class="reveal-journey">
                    <div class="reveal-current">
                        <div class="reveal-icon">${currentIcon}</div>
                        <div class="reveal-maturity-label">${capitalizeFirst(window.revealData.current_priority)}</div>
                        <div class="reveal-badge">Current</div>
                    </div>
                    <div class="reveal-arrow">➜</div>
                    <div class="reveal-target" style="--target-color: ${targetColor};">
                        <div class="reveal-icon reveal-icon-large">${targetIcon}</div>
                        <div class="reveal-maturity-label reveal-target-text">${capitalizeFirst(window.revealData.actual_priority)}</div>
                        <div class="reveal-badge reveal-badge-target" style="background: ${targetColor};">CY26 H1 Target</div>
                    </div>
                </div>
            </div>
        `;
        stepsDiv.appendChild(resultStep);
    }

    // Smooth scroll to the newest content
    setTimeout(() => {
        const lastStep = stepsDiv.lastElementChild;
        if (lastStep) {
            lastStep.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            });
        }
    }, 100);
}

/**
 * Capitalize first letter of each word
 */
function capitalizeFirst(str) {
    return str.replace(/-/g, ' ').split(' ').map(word =>
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

/**
 * Load options for a specific dimension
 */
async function loadOptionsForDimension(dimension) {
    const data = getValidNextOptions(APP_DATA.scenarios, selections);

    if (data.next_dimension === dimension && data.options) {
        const optionsDiv = document.getElementById(`options-${dimension}`);
        if (optionsDiv) {
            optionsDiv.innerHTML = data.options.map((opt, index) =>
                `<button class="option-btn" style="animation-delay: ${index * 0.03}s" onclick="window.selectOption('${dimension}', '${opt}')">${formatOptionLabel(opt)}</button>`
            ).join('');
        }
    }
}

/**
 * Select an option for a dimension
 */
function selectOption(dimension, value) {
    selections[dimension] = value;
    loadNextStep();
}

/**
 * Backtrack to a previous step
 */
function backtrack(dimension) {
    if (isRevealed) return; // Can't backtrack after revealing

    // Remove this dimension and all after it
    const index = dimensions.indexOf(dimension);
    dimensions = dimensions.slice(0, index + 1);

    // Remove selections after this dimension
    const dimOrder = dimensions.slice(0, -1);
    const newSelections = {};
    dimOrder.forEach(dim => {
        if (selections[dim]) {
            newSelections[dim] = selections[dim];
        }
    });
    selections = newSelections;

    // Reload
    renderSteps();
    loadNextStep();
}

/**
 * Automatically reveal the priority
 */
async function autoReveal() {
    try {
        const data = resolveScenario(APP_DATA.scenarios, selections);

        if (data.error) {
            alert('Error: ' + data.error);
            return;
        }

        // Store reveal data and mark as revealed
        isRevealed = true;
        window.revealData = {
            scenario_label: data.label,
            actual_priority: data.actual_priority,
            current_priority: data.current
        };

        // Add to history
        history.unshift({
            label: data.label,
            actual: data.actual_priority,
            current: data.current,
            selections: {...selections}
        });
        if (history.length > 10) history.pop();

        updateHistory();
        renderSteps();
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to reveal priority');
    }
}

/**
 * Update history display
 */
function updateHistory() {
    const historySection = document.getElementById('history-section');
    const historyList = document.getElementById('history-list');

    if (history.length === 0) {
        historySection.style.display = 'none';
        return;
    }

    historySection.style.display = 'block';
    historyList.innerHTML = history.map(item => `
        <div class="history-item correct">
            <strong>${item.label}</strong><br>
            Current: ${item.current} → Target: ${item.actual}
        </div>
    `).join('');
}

/**
 * Format dimension label for display
 */
function formatDimensionLabel(dim) {
    const labels = {
        'surface': 'Product',
        'content_type': 'Content Type',
        'endpoint': 'Endpoint',
        'audience': 'Audience',
        'meta_outcome': 'Meta Outcome',
        'how_we_work': 'How We Work',
        'catalyst_type': 'Catalyst Type'
    };
    return labels[dim] || dim;
}

/**
 * Format option label for display
 */
function formatOptionLabel(option) {
    // Convert to uppercase and replace underscores with spaces
    return option.replace(/_/g, ' ').toUpperCase();
}

// Export functions to window for onclick handlers
window.startGame = startGame;
window.resetScenario = resetScenario;
window.clearHistory = clearHistory;
window.selectOption = selectOption;

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', initApp);
