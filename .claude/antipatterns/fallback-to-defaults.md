# Fallback to Default Values Antipattern

## Overview

This antipattern occurs when a system silently falls back to default values or behaviors when the expected data or configuration is not available. This is particularly dangerous in systems that should be explicit about failures.

## Why This is an Antipattern

1. **Silent Failures**: Issues are hidden rather than surfaced
2. **Unexpected Behavior**: Users experience different behavior than configured
3. **Debugging Nightmare**: Problems become hard to trace when defaults kick in
4. **Data Integrity**: Default values can corrupt data or calculations
5. **Security Risks**: Fallback behaviors might bypass security controls

## Examples of Violations

### ❌ Bad: Silent fallback to hardcoded patterns

```python
# ANTIPATTERN: Silently falling back to defaults
if not self.patterns:
    self.patterns = get_critical_mechanical_patterns()

# ANTIPATTERN: Multiple layers of fallback
if not self.patterns:
    # If still no patterns, use LLM-optimized defaults
    self.patterns = get_critical_mechanical_patterns()
```

```python
# ANTIPATTERN: Fallback when dynamic generation fails
try:
    self.patterns = await dynamic_loader.load_patterns(rule_files)
except Exception:
    # Silently fallback to hardcoded patterns
    self.patterns = get_default_patterns()
```

```python
# ANTIPATTERN: Configuration fallback chain
if patterns:
    self.patterns = patterns
elif use_config:
    self.patterns = load_from_config()
else:
    # Fall back to hardcoded defaults
    if llm_optimized:
        self.patterns = get_critical_mechanical_patterns()
    else:
        self.patterns = get_all_patterns()
```

### ❌ Bad: Silent fallback when method doesn't exist

```python
# ANTIPATTERN: Catching all exceptions and falling back
# Real example from antipattern_guard/patterns/generator.py
try:
    # Attempt to call method that might not exist
    response = await self._analyzer.analyze_content(
        content=prompt,
        file_path="pattern_generation",
        language="markdown",
    )
    patterns = self._parse_llm_response(response, rule_path)
    return validated_patterns

except Exception as e:
    # Silent fallback to heuristic pattern extraction
    # This hides AttributeError when analyze_content doesn't exist!
    return self._heuristic_pattern_extraction(
        violation_examples, descriptions, rule_path
    )
```

This antipattern is particularly dangerous because:
- **AttributeError is hidden**: Method doesn't exist but code continues with fallback
- **User gets unexpected behavior**: Thinks LLM analysis is running but gets hardcoded patterns
- **Debugging nightmare**: No indication that the primary code path failed
- **False confidence**: System appears to work but uses completely different logic

### ✅ Good: Explicit error handling

```python
# GOOD: Fail explicitly when patterns cannot be loaded
if not self.patterns:
    raise ValueError(
        "No patterns could be loaded. Please provide rule files via "
        "--rules or configure them in .antipattern/config.yaml"
    )
```

```python
# GOOD: Make defaults explicit and optional
def __init__(self, patterns=None, use_defaults=False):
    if patterns:
        self.patterns = patterns
    elif use_defaults:
        logger.warning("Using default patterns as explicitly requested")
        self.patterns = self.get_default_patterns()
    else:
        raise ValueError("No patterns provided and defaults not enabled")
```

```python
# GOOD: Explicit empty state
if not self.patterns:
    logger.info("No patterns configured - mechanical detection disabled")
    self.patterns = []  # Explicit empty state, not hidden defaults
```

## How to Fix

1. **Fail Fast**: Raise exceptions when expected resources are unavailable
2. **Explicit Defaults**: Make default usage a conscious choice with flags/options
3. **Log Warnings**: Always log when fallback behavior is triggered
4. **Configuration Required**: Make configuration mandatory for critical features
5. **Empty States**: Use empty collections instead of default values

## Real Impact

- **Hidden Bugs**: A misconfigured path silently uses hardcoded patterns instead of custom rules
- **False Security**: Users think their custom rules are active but defaults are running
- **Inconsistent Behavior**: Different environments behave differently based on available resources

### ❌ Bad: JSON parsing with multiple fallback attempts

```python
# ANTIPATTERN: Multiple fallback attempts hide LLM quality issues
# Real example that was implemented in _parse_llm_response

# Try 1: Direct JSON (our new format)
if response_text.startswith('{') and response_text.endswith('}'):
    json_str = response_text
    logger.debug("Found direct JSON format")

# Try 2: Markdown JSON block (legacy format)  ← FALLBACK!
elif '```json' in response_text:
    json_match = re.search(r'```json\s*\n(.*?)\n```', response_text, re.DOTALL)
    if json_match:
        json_str = json_match.group(1).strip()
        logger.debug("Found markdown JSON block")

# Try 3: Any JSON object in text               ← HEURISTIC GUESSING!
else:
    json_match = re.search(r'\{.*?"patterns".*?\}', response_text, re.DOTALL)
    if json_match:
        json_str = json_match.group(0)
        logger.debug("Found JSON object in text")
```

**Why this is dangerous:**
- **Masks LLM prompt quality issues**: Claude not following instructions is hidden
- **Unpredictable parsing**: Different response formats lead to different behavior
- **Technical debt accumulation**: Multiple parsers to maintain and test
- **False success**: System appears to work but uses degraded parsing logic

### ✅ Good: Anti-Fallback JSON parsing

```python
# GOOD: Strict format enforcement following Anti-Fallback Architecture
# ANTI-FALLBACK: Only accept the expected direct JSON format
# No fallback to markdown blocks, no heuristic extraction
if not (response_text.startswith('{') and response_text.endswith('}')):
    logger.error(f"LLM response format violation for {rule_path}")
    raise RuntimeError(
        f"LLM response format violation for {rule_path}. "
        f"Expected direct JSON format, but received: {response_text[:100]}... "
        f"This indicates Claude is not following the prompt instructions. "
        f"Fix the prompt or Claude configuration instead of implementing fallback parsing."
    )
```

**Benefits:**
- **Forces root cause fixes**: Poor prompts must be improved
- **Consistent behavior**: Only one parsing path to test and maintain
- **Explicit failures**: Problems surface immediately rather than hiding
- **Quality improvement**: LLM responses improve over time due to strict requirements

### ❌ Bad: Tool detects its own antipattern

The most ironic example: **Antipattern Guard implementing the exact antipatterns it's designed to prevent**.

During development, we implemented multiple JSON parsing fallbacks thinking it would make the system "more robust". Instead, it violated the tool's core **Anti-Fallback Architecture** principle:

> "Traditional tools fall back to simpler methods when advanced analysis fails. Antipattern Guard rejects this approach because fallback patterns are precisely what it's designed to prevent."

**Learning:** Even tools designed to prevent antipatterns can accidentally implement them. Strict adherence to principles requires constant vigilance.

## Detection Patterns

Look for:
- Multiple fallback levels in conditional chains
- Silent exception handling with default returns
- Cascading if-elif-else with final hardcoded values
- Functions like `get_default_*()` or `fallback_to_*()`
- Comments containing "fall back", "default to", "use ... if available"
- Multiple "Try X" approaches with fallback chains
- Regex patterns that attempt to parse various formats