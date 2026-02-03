"""
Priority Pathfinder engine: convert parsed spec into scenarios with dimensions.
"""
import re


def build_scenarios(spec: dict) -> list:
    """
    Convert priority entries from spec into scenarios with derived dimensions.

    Each scenario has:
        {
            "selections": {dimension: value, ...},
            "actual_priority": str (future),
            "current": str,
            "label": str,
            "category_path": list
        }
    """
    scenarios = []

    for priority in spec["priorities"]:
        label = priority["label"]
        category_path = priority["category_path"]

        # Derive dimensions using heuristics
        selections = {}

        # content_type
        if label.startswith("Files"):
            selections["content_type"] = "files"
        elif label.startswith("Photos"):
            selections["content_type"] = "photos"
        elif "RAG Quality" in label or "Search" in label:
            selections["content_type"] = "search_quality"
        else:
            selections["content_type"] = "other"

        # surface - based on category_path keywords
        surface = _derive_surface(category_path, label)
        selections["surface"] = surface

        # endpoint - extract from label (skip for search_quality)
        if selections.get("content_type") != "search_quality":
            selections["endpoint"] = _extract_endpoint(label)

        # audience
        if "- Commercial" in label or "Commercial" in label:
            selections["audience"] = "commercial"
        elif "- Consumer" in label or "Consumer" in label:
            selections["audience"] = "consumer"
        else:
            selections["audience"] = "n/a"

        # Conditional dimensions based on surface
        if surface == "meta_outcomes":
            # Extract first phrase as meta_outcome
            meta_outcome = label.split(':')[0].strip()
            if meta_outcome.startswith('**'):
                meta_outcome = meta_outcome[2:]
            if meta_outcome.endswith('**'):
                meta_outcome = meta_outcome[:-2]
            selections["meta_outcome"] = meta_outcome

        elif surface == "our_team":
            how_we_work = label.split(':')[0].strip()
            if how_we_work.startswith('**'):
                how_we_work = how_we_work[2:]
            if how_we_work.endswith('**'):
                how_we_work = how_we_work[:-2]
            selections["how_we_work"] = how_we_work

        elif surface == "catalyst":
            # catalyst_type
            if "(M365 Copilot)" in label:
                selections["catalyst_type"] = "m365"
            elif "(MAI Copilot)" in label:
                selections["catalyst_type"] = "mai"
            else:
                selections["catalyst_type"] = None

        scenario = {
            "selections": selections,
            "actual_priority": priority["future"],
            "current": priority["current"],
            "label": label,
            "category_path": category_path
        }
        scenarios.append(scenario)

    return scenarios


def _derive_surface(category_path: list, label: str) -> str:
    """Derive surface dimension from category path and label keywords."""
    path_str = " ".join(category_path).lower()

    if "within onedrive" in path_str or "od apps" in path_str:
        return "onedrive"
    elif "within copilot app surfaces" in path_str:
        return "copilot"
    elif "within m365 app surfaces" in path_str:
        return "m365_apps"
    elif "how we work" in path_str:
        return "our_team"
    elif "meta outcomes" in path_str or "rag quality" in path_str or "funnel growth" in path_str:
        return "meta_outcomes"
    elif "catalyst" in path_str or label.startswith("Catalyst"):
        return "catalyst"
    else:
        return "other"


def _extract_endpoint(label: str) -> str:
    """Extract endpoint from label using 'on <endpoint> - ' pattern."""
    match = re.search(r' on ([^-]+?)(?:\s*-|$)', label)
    if match:
        return match.group(1).strip()
    return "n/a"


def get_dimensions() -> list:
    """
    Return ordered dimension definitions for progressive reveal UI.

    Returns list of dimension names in order.
    """
    return ["surface", "endpoint", "content_type", "audience"]


def valid_next_options(scenarios: list, current_selections: dict) -> dict:
    """
    Filter scenarios by current selections and return valid options for next dimension(s).

    Returns:
        {
            "selections": current_selections,
            "next_dimension": str or None,
            "options": [str] or None,
            "done_possible": bool
        }
    """
    # Filter scenarios matching current selections
    filtered = _filter_scenarios(scenarios, current_selections)

    if not filtered:
        return {
            "selections": current_selections,
            "next_dimension": None,
            "options": None,
            "done_possible": False,
            "error": "No scenarios match current selections"
        }

    # Check if exactly one scenario remains
    if len(filtered) == 1:
        return {
            "selections": current_selections,
            "next_dimension": None,
            "options": None,
            "done_possible": True
        }

    # Find next dimension to ask about
    base_dimensions = get_dimensions()

    for dim in base_dimensions:
        if dim not in current_selections:
            # Get valid options for this dimension
            options = set()
            for scenario in filtered:
                if dim in scenario["selections"]:
                    value = scenario["selections"][dim]
                    # Filter out n/a, other, and All Endpoints
                    if value not in ["n/a", "other", "All Endpoints"]:
                        options.add(value)

            # Skip this dimension if no valid options
            if not options:
                continue

            # Custom ordering for surface dimension
            if dim == "surface":
                surface_order = ["onedrive", "copilot", "m365_apps", "our_team"]
                sorted_options = [opt for opt in surface_order if opt in options]
                # Add any remaining options not in the custom order
                sorted_options.extend([opt for opt in sorted(options) if opt not in surface_order])
            elif dim == "content_type":
                # Custom ordering for content_type
                content_order = ["files", "photos", "search_quality"]
                sorted_options = [opt for opt in content_order if opt in options]
                sorted_options.extend([opt for opt in sorted(options) if opt not in content_order])
            else:
                sorted_options = sorted(list(options))

            return {
                "selections": current_selections,
                "next_dimension": dim,
                "options": sorted_options,
                "done_possible": False
            }

    # If all base dimensions are selected, check conditional dimensions
    # Determine which conditional dimensions apply based on surface
    surface = current_selections.get("surface")
    conditional_dims = []

    if surface == "meta_outcomes":
        conditional_dims = ["meta_outcome"]
    elif surface == "our_team":
        conditional_dims = ["how_we_work"]
    elif surface == "catalyst":
        conditional_dims = ["catalyst_type"]

    for dim in conditional_dims:
        if dim not in current_selections:
            options = set()
            for scenario in filtered:
                if dim in scenario["selections"] and scenario["selections"][dim] is not None:
                    options.add(scenario["selections"][dim])

            if options:
                return {
                    "selections": current_selections,
                    "next_dimension": dim,
                    "options": sorted(list(options)),
                    "done_possible": False
                }

    # Should not reach here if scenarios are well-formed
    return {
        "selections": current_selections,
        "next_dimension": None,
        "options": None,
        "done_possible": len(filtered) == 1
    }


def resolve_scenario(scenarios: list, selections: dict) -> dict:
    """
    Find the scenario matching the given selections.

    Returns:
        {
            "found": bool,
            "actual_priority": str or None,
            "current": str or None,
            "label": str or None,
            "category_path": list or None,
            "error": str or None
        }
    """
    filtered = _filter_scenarios(scenarios, selections)

    if len(filtered) == 0:
        return {"found": False, "error": "No scenario matches selections"}
    elif len(filtered) > 1:
        return {"found": False, "error": f"Multiple scenarios match ({len(filtered)} found)"}
    else:
        scenario = filtered[0]
        return {
            "found": True,
            "actual_priority": scenario["actual_priority"],
            "current": scenario["current"],
            "label": scenario["label"],
            "category_path": scenario["category_path"],
            "error": None
        }


def _filter_scenarios(scenarios: list, selections: dict) -> list:
    """Filter scenarios by matching all key-value pairs in selections."""
    filtered = []
    for scenario in scenarios:
        match = True
        for key, value in selections.items():
            if key not in scenario["selections"] or scenario["selections"][key] != value:
                match = False
                break
        if match:
            filtered.append(scenario)
    return filtered
