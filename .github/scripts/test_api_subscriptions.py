#!/usr/bin/env python3
"""
Equivalence test for the variables of the Blueprint's "API Subscriptions" step.

Renders the variables of two versions of the Blueprint, up to `api_subscriptions`, with mocked Home Assistant
state and Blueprint inputs, and compares the resulting list: the subscriptions pushed to the panel (entity,
page, component, attribute, icon, icon color and inverted flag), in order. Meant for refactorings that must not
change what the panel subscribes to (issue #657): run it against the version before the change.

The cases cover the weather entity and the indoor and outdoor temperatures of the summary's fixed cards 1 and 2
(empty, single entity or list, sensor, climate, weather or the panel's own sensor), the temperature calibration reference (empty, sensor, climate, the panel's own entities, with
and without the embedded thermostat) and the wake-up sensors (none, a single entity or a list with gaps).
The button pages and the summary cards (entities page 01) are checked separately, against fixed expectations:
the entity's binding and the optional value, colour, State Indicator Entity and icon attribute bindings, and the
card's highlight (cardNN, cardNN:a) and tap (cardNN:d) bindings.

Usage:
  test_api_subscriptions.py REFERENCE_BLUEPRINT [BLUEPRINT]

  REFERENCE_BLUEPRINT  Blueprint before the change, e.g. from
                       `git show origin/dev:nspanel_essential_blueprint.yaml > /tmp/reference.yaml`
  BLUEPRINT            Blueprint to test (default: nspanel_essential_blueprint.yaml)

Requires PyYAML and Jinja2, pinned in .github/requirements.txt (`pip install -r .github/requirements.txt`).
Exit code: 0 when both render the same, 1 on any difference.
"""

import random
import sys

import yaml

from test_variable_entity import MockHomeAssistant, MockState, find, render

STEP_ALIAS = "API Subscriptions"
GLOBALS_ALIAS = "Global variables"
RESULT_NAME = "api_subscriptions"

NSPANEL_TEMP = "sensor.nspanel_temperature"
THERMOSTAT_EMBEDDED = "climate.nspanel_thermostat"
WEATHER_ENTITY = "weather.home"

CASES = 4000
SEED = 657
MAX_REPORTED_DIFFERENCES = 20

# Values each kind of input takes in the cases
TEMP_ENTITY_SAMPLES = ("", None, "sensor.outdoor", ["sensor.outdoor"], [], "climate.living", ["climate.living"],
                       WEATHER_ENTITY, NSPANEL_TEMP, "invalid")
CALIBRATION_SAMPLES = ("", "sensor.reference", ["sensor.reference"], [], "climate.reference",
                       ["climate.reference"], NSPANEL_TEMP, THERMOSTAT_EMBEDDED, "invalid")
WAKE_UP_SAMPLES = (None, [], "", "binary_sensor.motion", ["binary_sensor.motion"],
                   ["binary_sensor.motion", "", "binary_sensor.door"], ["", "", "binary_sensor.door"])


class InputRef:
    """An `!input` tag, resolved per case."""

    def __init__(self, name):
        self.name = name


class InputLoader(yaml.SafeLoader):
    """SafeLoader keeping `!input` tags as InputRef."""


InputLoader.add_multi_constructor("!", lambda loader, suffix, node: InputRef(loader.construct_scalar(node)))


def resolve(node, inputs):
    """Replace every InputRef under node with the case's value (None when not set, like an empty input)."""
    if isinstance(node, InputRef):
        return inputs.get(node.name)
    if isinstance(node, dict):
        return {key: resolve(value, inputs) for key, value in node.items()}
    if isinstance(node, list):
        return [resolve(value, inputs) for value in node]
    return node


def load(path):
    """Return the variables of the step, in order up to the result, and the global `home_page` variable (if any)."""
    with open(path, encoding="utf-8") as f:
        data = yaml.load(f, Loader=InputLoader)  # nosec B506 - SafeLoader subclass
    step = find(data.get("actions"), lambda d: d.get("alias") == STEP_ALIAS)
    global_step = find(data.get("actions"), lambda d: d.get("alias") == GLOBALS_ALIAS)
    if step is None or global_step is None:
        sys.exit(f"ERROR: '{STEP_ALIAS}' or '{GLOBALS_ALIAS}' not found in {path}")
    variables = []
    for item in step["sequence"]:
        found = item.get("variables") if isinstance(item, dict) else None
        if found is None:
            continue
        variables.extend(found.items())
        if RESULT_NAME in found:
            return variables, global_step["variables"].get("home_page", {})
    sys.exit(f"ERROR: '{RESULT_NAME}' not found in '{STEP_ALIAS}' of {path}")


def run(hass, variables, home_page, case):
    """Render the variables in order, each seeing the ones before it, and return the result."""
    hass.db = case["db"]
    context = {
        "nspaneltemp": NSPANEL_TEMP,
        "thermostat_embedded": THERMOSTAT_EMBEDDED,
        "home_page": render(hass, resolve(home_page, case["inputs"]), {}),
        # Global variable; the button pages are checked by button_checks(), so the random cases leave them empty
        "buttons_pages": {"labels": {}, "buttons": case.get("buttons", [])},
        "entities_pages": {"labels": {}, "entities": case.get("entities", [])},
    }
    for name, value in variables:
        context[name] = render(hass, resolve(value, case["inputs"]), context)
    return context[RESULT_NAME]


def cases():
    """Random cases (seeded) over the inputs and the entities present."""
    rng = random.Random(SEED)
    for _ in range(CASES):
        inputs = {
            "weather_entity": rng.choice(("", WEATHER_ENTITY, None)),
            "indoortemp": rng.choice(TEMP_ENTITY_SAMPLES),
            "outdoortemp": rng.choice(TEMP_ENTITY_SAMPLES),
            "temp_calibration_reference": rng.choice(CALIBRATION_SAMPLES),
            "thermostat_use_temp_reference": rng.choice((True, False)),
            "wake_up_sensors": rng.choice(WAKE_UP_SAMPLES),
        }
        db = {}
        if rng.random() < 0.7:
            db[WEATHER_ENTITY] = MockState(WEATHER_ENTITY, "sunny", {"temperature": 7})
        if rng.random() < 0.5:
            db[THERMOSTAT_EMBEDDED] = MockState(THERMOSTAT_EMBEDDED, "heat", {"current_temperature": 21})
        yield {"inputs": inputs, "db": db}


def button(component, entity, **fields):
    """A button of buttonpage01 as the `buttons_pages` global variable holds it."""
    item = {"entity": entity, "name": "", "icon": "", "icon_color_rgb": [], "confirm": False, "state_entity": "",
            "state_value": "", "page": "buttonpage01", "component": component}
    item.update(fields)
    return item


def button_checks(hass, version):
    """Check the button page bindings of the tested version against fixed expectations; return the failures."""
    inputs = next(cases())["inputs"]
    inputs.update({"weather_entity": "", "indoortemp": "", "outdoortemp": "", "wake_up_sensors": [],
                   "temp_calibration_reference": ""})
    db = {
        "light.desk": MockState("light.desk", "on", {"icon": "mdi:lamp"}),
        "switch.fan": MockState("switch.fan", "off", {}),
        "script.night": MockState("script.night", "off", {}),
        "input_select.mode": MockState("input_select.mode", "Movie", {}),
    }
    buttons = [
        button("button01", "light.desk"),                                         # value, colour and icon attribute
        button("button02", "light.desk", icon="mdi:lightbulb"),                   # icon override: no icon attribute
        button("button03", "switch.fan", state_entity="input_select.mode"),       # State Indicator Entity
        button("button04", "script.night", state_entity="script.night"),          # same entity: no :s
        button("button05", "invalid"),                                            # not an entity_id
        button("button06", []),                                                   # unset
    ]
    expected = [
        ("light.desk", "button01", None), ("light.desk", "button01:v", "brightness"),
        ("light.desk", "button01:c", "rgb_color"), ("light.desk", "button01:i", "icon"),
        ("light.desk", "button02", None), ("light.desk", "button02:v", "brightness"),
        ("light.desk", "button02:c", "rgb_color"),
        ("switch.fan", "button03", None), ("input_select.mode", "button03:s", None),
        ("script.night", "button04", None), ("script.night", "button04:v", "last_triggered"),
    ]
    result = run_safely(hass, version, {"inputs": inputs, "db": db, "buttons": buttons})
    if isinstance(result, str):
        return [result]
    actual = [(item["entity"], item["component"], item.get("attribute")) for item in result
              if item.get("page") == "buttonpage01"]
    return [] if actual == expected else [f"button bindings: expected {expected}, got {actual}"]


def card(number, entity, destaque="nenhum", toque=False):
    """A summary card (entities page 01) as the `entities_pages` global variable holds it."""
    return {"entity": entity, "name": "", "icon": "", "page": "entitypage01", "component": f"value{number:02d}",
            "destaque": destaque, "toque": toque, "card": f"card{number:02d}"}


def card_checks(hass, version):
    """Check the summary card bindings of the tested version against fixed expectations; return the failures."""
    inputs = next(cases())["inputs"]
    inputs.update({"weather_entity": "", "indoortemp": "", "outdoortemp": "", "wake_up_sensors": [],
                   "temp_calibration_reference": ""})
    entities = [
        card(3, "light.desk", "ativo"),                    # highlight while active
        card(4, "binary_sensor.door", "alerta", True),     # alert highlight, tap opens the details
        card(5, "switch.fan", "nenhum", True),             # tap only
        card(6, "sensor.a"),                               # nothing bound
        card(7, "invalid", "ativo", True),                 # not an entity_id
        {"entity": "light.desk", "page": "entitypage01", "component": "value08"},  # no card
    ]
    failures = []
    checks = (
        # Without weather and temperatures: no fixed bindings (the panel shows its own sensor on card 1)
        ({}, []),
        # Weather entity only: its condition and its temperature attribute on card 2
        ({"weather_entity": WEATHER_ENTITY},
         [(WEATHER_ENTITY, "card02:w", None), (WEATHER_ENTITY, "card02:t", "temperature")]),
        # A climate as indoor temperature, a sensor outside; the panel's own sensor needs no binding
        ({"weather_entity": WEATHER_ENTITY, "indoortemp": "climate.living", "outdoortemp": ["sensor.outdoor"]},
         [("climate.living", "card01:t", "current_temperature"), (WEATHER_ENTITY, "card02:w", None),
          ("sensor.outdoor", "card02:t", None)]),
        ({"indoortemp": NSPANEL_TEMP}, []),
    )
    cards = [
        ("light.desk", "card03", None), ("binary_sensor.door", "card04:a", None),
        ("binary_sensor.door", "card04:d", None), ("switch.fan", "card05:d", None),
    ]
    for extra, fixed in checks:
        case_inputs = dict(inputs, **extra)
        result = run_safely(hass, version, {"inputs": case_inputs, "db": {}, "entities": entities})
        if isinstance(result, str):
            failures.append(result)
            continue
        actual = [(item["entity"], item["component"], item.get("attribute") or None) for item in result
                  if item.get("page") == "entitypage01"]
        expected = fixed + cards
        if actual != expected:
            failures.append(f"card bindings with {extra}: expected {expected}, got {actual}")
    return failures


def run_safely(hass, version, case):
    """Run one version; an error becomes a comparable result, so the same error in both versions is no difference."""
    try:
        return run(hass, *version, case)
    except Exception as error:  # pylint: disable=broad-except - any error is a result to compare
        return f"ERROR: {error!r}"


def main():
    """Compare both versions over all cases and report the differences."""
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    reference = load(sys.argv[1])
    candidate = load(sys.argv[2] if len(sys.argv) == 3 else "nspanel_essential_blueprint.yaml")
    hass = MockHomeAssistant()
    hass.env.filters["combine"] = lambda *dicts: {key: value for d in dicts for key, value in d.items()}

    differences = 0
    total = 0
    for case in cases():
        total += 1
        expected = run_safely(hass, reference, case)
        actual = run_safely(hass, candidate, case)
        if actual != expected:
            differences += 1
            if differences <= MAX_REPORTED_DIFFERENCES:
                print(f"DIFF inputs={case['inputs']} db={sorted(case['db'])}\n  reference: {expected}\n"
                      f"  tested:    {actual}")
    print(f"{total} cases, {differences} differences")

    failures = button_checks(hass, candidate)
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"Button page bindings: {'FAIL' if failures else 'OK'}")
    card_failures = card_checks(hass, candidate)
    for failure in card_failures:
        print(f"FAIL {failure}")
    print(f"Summary card bindings: {'FAIL' if card_failures else 'OK'}")
    return 1 if differences or failures or card_failures else 0


if __name__ == "__main__":
    sys.exit(main())
