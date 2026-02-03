/**
 * Priority Pathfinder engine - ported from Python engine.py
 * Handles scenario filtering and decision logic
 */

/**
 * Filter scenarios by matching all key-value pairs in selections
 */
function filterScenarios(scenarios, selections) {
    const filtered = [];
    for (const scenario of scenarios) {
        let match = true;
        for (const [key, value] of Object.entries(selections)) {
            if (!scenario.selections.hasOwnProperty(key) || scenario.selections[key] !== value) {
                match = false;
                break;
            }
        }
        if (match) {
            filtered.push(scenario);
        }
    }
    return filtered;
}

/**
 * Get the base dimension order
 */
function getDimensions() {
    return ["surface", "endpoint", "content_type", "audience"];
}

/**
 * Filter scenarios by current selections and return valid options for next dimension
 *
 * Returns:
 *   {
 *     selections: current_selections,
 *     next_dimension: str or null,
 *     options: [str] or null,
 *     done_possible: bool
 *   }
 */
function getValidNextOptions(scenarios, currentSelections) {
    // Filter scenarios matching current selections
    const filtered = filterScenarios(scenarios, currentSelections);

    if (filtered.length === 0) {
        return {
            selections: currentSelections,
            next_dimension: null,
            options: null,
            done_possible: false,
            error: "No scenarios match current selections"
        };
    }

    // Check if exactly one scenario remains
    if (filtered.length === 1) {
        return {
            selections: currentSelections,
            next_dimension: null,
            options: null,
            done_possible: true
        };
    }

    // Find next dimension to ask about
    const baseDimensions = getDimensions();

    for (const dim of baseDimensions) {
        if (!currentSelections.hasOwnProperty(dim)) {
            // Get valid options for this dimension
            const options = new Set();
            for (const scenario of filtered) {
                if (scenario.selections.hasOwnProperty(dim)) {
                    const value = scenario.selections[dim];
                    // Filter out n/a, other, and All Endpoints
                    if (value !== "n/a" && value !== "other" && value !== "All Endpoints") {
                        options.add(value);
                    }
                }
            }

            // Skip this dimension if no valid options
            if (options.size === 0) {
                continue;
            }

            // Custom ordering for surface dimension
            let sortedOptions;
            if (dim === "surface") {
                const surfaceOrder = ["onedrive", "copilot", "m365_apps", "our_team"];
                sortedOptions = surfaceOrder.filter(opt => options.has(opt));
                // Add any remaining options not in the custom order
                const remaining = Array.from(options).filter(opt => !surfaceOrder.includes(opt)).sort();
                sortedOptions.push(...remaining);
            } else if (dim === "content_type") {
                // Custom ordering for content_type
                const contentOrder = ["files", "photos", "search_quality"];
                sortedOptions = contentOrder.filter(opt => options.has(opt));
                const remaining = Array.from(options).filter(opt => !contentOrder.includes(opt)).sort();
                sortedOptions.push(...remaining);
            } else {
                sortedOptions = Array.from(options).sort();
            }

            return {
                selections: currentSelections,
                next_dimension: dim,
                options: sortedOptions,
                done_possible: false
            };
        }
    }

    // If all base dimensions are selected, check conditional dimensions
    const surface = currentSelections.surface;
    let conditionalDims = [];

    if (surface === "meta_outcomes") {
        conditionalDims = ["meta_outcome"];
    } else if (surface === "our_team") {
        conditionalDims = ["how_we_work"];
    } else if (surface === "catalyst") {
        conditionalDims = ["catalyst_type"];
    }

    for (const dim of conditionalDims) {
        if (!currentSelections.hasOwnProperty(dim)) {
            const options = new Set();
            for (const scenario of filtered) {
                if (scenario.selections.hasOwnProperty(dim) && scenario.selections[dim] !== null) {
                    options.add(scenario.selections[dim]);
                }
            }

            if (options.size > 0) {
                return {
                    selections: currentSelections,
                    next_dimension: dim,
                    options: Array.from(options).sort(),
                    done_possible: false
                };
            }
        }
    }

    // Should not reach here if scenarios are well-formed
    return {
        selections: currentSelections,
        next_dimension: null,
        options: null,
        done_possible: filtered.length === 1
    };
}

/**
 * Find the scenario matching the given selections
 *
 * Returns:
 *   {
 *     found: bool,
 *     actual_priority: str or null,
 *     current: str or null,
 *     label: str or null,
 *     category_path: list or null,
 *     error: str or null
 *   }
 */
function resolveScenario(scenarios, selections) {
    const filtered = filterScenarios(scenarios, selections);

    if (filtered.length === 0) {
        return { found: false, error: "No scenario matches selections" };
    } else if (filtered.length > 1) {
        return { found: false, error: `Multiple scenarios match (${filtered.length} found)` };
    } else {
        const scenario = filtered[0];
        return {
            found: true,
            actual_priority: scenario.actual_priority,
            current: scenario.current,
            label: scenario.label,
            category_path: scenario.category_path,
            error: null
        };
    }
}

// Export functions
export { filterScenarios, getValidNextOptions, resolveScenario };
