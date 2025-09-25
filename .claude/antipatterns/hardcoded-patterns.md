# Hardcoded Pattern Antipattern

## Overview

This antipattern occurs when detection patterns are hardcoded directly in source code instead of being configurable or dynamically generated. This makes the system inflexible and difficult to maintain.

## Why This is an Antipattern

1. **Inflexibility**: Patterns cannot be updated without modifying source code
2. **Maintenance Burden**: Every pattern change requires code changes, testing, and deployment
3. **Domain Coupling**: Business rules are tightly coupled to implementation
4. **Poor Extensibility**: Users cannot add custom patterns for their specific needs
5. **Version Control Issues**: Pattern updates pollute git history with business logic changes

## Examples of Violations

### ❌ Bad: Hardcoded patterns in source code

```python
# In patterns.py - ANTIPATTERN
IMMUTABLE_PATTERNS: List[PatternDefinition] = [
    SOME_PATTERN_DEFINITION,
    ANOTHER_PATTERN_DEFINITION,
]

def get_all_patterns() -> List[PatternDefinition]:
    return list(PATTERN_REGISTRY.values())

def get_critical_mechanical_patterns() -> List[PatternDefinition]:
    critical_ids = {"PAT001", "PAT002"}
    return [pattern for pattern in IMMUTABLE_PATTERNS]

PATTERN_REGISTRY: Dict[str, PatternDefinition] = {
    pattern.id: pattern for pattern in IMMUTABLE_PATTERNS
}

IMMUTABLE_PATTERNS: List[PatternDefinition] = [
    FINANCIAL_DATA_FABRICATION,  # Hardcoded collection
    PRICE_CALCULATION,
    DATE_HARDCODING,
]
```

```python
def get_critical_mechanical_patterns() -> List[PatternDefinition]:
    """ANTIPATTERN: Returns hardcoded patterns"""
    critical_ids = {"FIN001", "FIN002"}  # Hardcoded IDs
    return [
        pattern for pattern in IMMUTABLE_PATTERNS
        if pattern.id in critical_ids
    ]
```

### ❌ Bad: CLI hardcoded timeout

```python
# ANTIPATTERN: Hardcoded timeout value
timeout = 10.0  # Magic number!
llm_timeout: float = 10.0,  # Hardcoded default
```

### ✅ Good: Dynamic timeout calculation

```python
# GOOD: Dynamic calculation based on file size
timeout = calculate_timeout(file_size)
llm_timeout: Optional[float] = None,  # Dynamic default
```

### ✅ Good: Patterns loaded from configuration

```python
# Patterns defined in external files (.md, .yaml, etc.)
async def load_patterns(self, rule_files: List[str]) -> List[PatternDefinition]:
    """Load patterns from external rule files"""
    patterns = []
    for file in rule_files:
        content = await self.read_rule_file(file)
        patterns.extend(self.generate_patterns_from_rules(content))
    return patterns
```

```yaml
# In .antipattern/config.yaml - GOOD
rules:
  sources:
    - path: .claude/antipatterns/
      patterns: ["*.md"]
    - path: custom-rules/
      patterns: ["*.yaml"]
```

## How to Fix

1. **Move patterns to configuration files** (YAML, JSON, Markdown)
2. **Implement dynamic pattern loading** from external sources
3. **Use pattern generation** from rule descriptions when possible
4. **Provide configuration APIs** for runtime pattern management
5. **Support pattern discovery** from conventional directories

## Real Impact

- **Before**: Adding a new pattern requires code changes, PR review, testing, and deployment
- **After**: Teams can add patterns by creating a simple markdown file in `.claude/antipatterns/`

## Detection Patterns

Look for:
- Pattern definitions directly in source code files
- Collections of patterns defined as code constants
- Functions that return hardcoded pattern lists
- Immutable/frozen pattern definitions in code
- Pattern IDs or names hardcoded in logic