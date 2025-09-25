# Legacy Code Maintenance Antipattern

## Overview

This antipattern occurs when a codebase maintains multiple implementations of the same functionality, especially when one is deprecated or outdated. This leads to confusion, maintenance overhead, and inconsistent user experience.

## Why This is an Antipattern

1. **Maintenance Burden**: Two codebases to maintain, test, and debug
2. **User Confusion**: Multiple ways to achieve the same goal confuses users
3. **Feature Fragmentation**: New features may only be available in one implementation
4. **Technical Debt**: Legacy code prevents architectural improvements
5. **Documentation Overhead**: Must document multiple interfaces

## Examples of Violations

### ❌ Bad: Dual CLI implementations

```python
# ANTIPATTERN: Maintaining both old and new CLI implementations
# Real example from current codebase

# Old CLI implementation (cli/main.py) - Click-based
@cli.command()
@click.option("--staged", is_flag=True, default=True)
@click.option("--commit", type=str)
def check_commit(staged: bool, commit: Optional[str]) -> None:
    """Check commit changes using LLM analysis."""
    # Legacy implementation with complex logic

# New CLI implementation (cli_typer.py) - Typer-based
@app.command()
def check(
    path: Annotated[Path, typer.Argument()],
    mechanical: Annotated[bool, typer.Option()] = False,
) -> None:
    """Check files for antipatterns."""
    # Modern implementation but missing commit analysis
```

**Problems:**
- **Feature Inconsistency**: `check-commit` only exists in legacy CLI
- **User Confusion**: `apg check` vs `antipattern-guard check-commit`
- **Double Maintenance**: Bug fixes needed in both implementations
- **Testing Overhead**: Both CLIs need comprehensive test coverage

### ❌ Bad: Parallel command structures

```bash
# ANTIPATTERN: Multiple command interfaces for same functionality

# Legacy command (still functional)
antipattern-guard check-commit --staged --show-progress

# Modern command (missing key features)
apg check . --mechanical

# User must know which command has which features!
```

### ❌ Bad: Code duplication across implementations

```python
# ANTIPATTERN: Duplicated logic between CLI implementations

# In cli/main.py (legacy)
def check_commit():
    diff_analyzer = DiffAnalyzer()
    analysis = diff_analyzer.analyze_staged_changes()
    # Complex analysis logic...

# In cli_typer.py (modern)
def check():
    # Different approach, missing diff analysis
    detector = PatternDetector()
    # Simplified logic, lacks commit-specific features
```

## Real Impact

This exact antipattern exists in our current codebase:

- **Two CLI frameworks**: Click (legacy) vs Typer (modern)
- **Feature gaps**: `check-commit` missing from new implementation
- **User confusion**: Must remember which command has which features
- **Maintenance burden**: Exception handling fixes needed in both

## How to Fix

### ✅ Good: Unified CLI implementation

```python
# GOOD: Single, comprehensive CLI implementation
@app.command()
def check(
    path: Annotated[Path, typer.Argument()],
    commit_mode: Annotated[bool, typer.Option("--commit")] = False,
    staged: Annotated[bool, typer.Option()] = False,
    mechanical: Annotated[bool, typer.Option()] = False,
) -> None:
    """Check files or commits for antipatterns.

    Unified command supporting both file and commit analysis.
    """
    if commit_mode or staged:
        # Use diff analyzer for commit/staged analysis
        return analyze_commit_changes(staged=staged)
    else:
        # Use standard file analysis
        return analyze_files(path, mechanical=mechanical)
```

### ✅ Good: Migration strategy

1. **Phase 1**: Add missing features to new CLI
2. **Phase 2**: Deprecation warnings in legacy CLI
3. **Phase 3**: Remove legacy CLI entirely
4. **Phase 4**: Update all documentation

```python
# GOOD: Deprecation warning during transition
@cli.command()
def check_commit():
    console.print("[yellow]⚠️  DEPRECATED: Use 'apg check --commit' instead[/yellow]")
    console.print("[dim]This command will be removed in v2.0[/dim]")
    # Delegate to new implementation
    return new_cli.check(commit_mode=True)
```

### ✅ Good: Feature parity checklist

```markdown
# Migration Checklist
- [ ] Commit analysis (`check-commit` → `check --commit`)
- [ ] Staged changes (`--staged` flag)
- [ ] Progress display (`--show-progress`)
- [ ] JSON output (`--json-output`)
- [ ] LLM timeout configuration
- [ ] All CLI options and flags
- [ ] Error handling consistency
- [ ] Help documentation
```

## Detection Patterns

Look for:
- Multiple CLI entry points (`main.py`, `cli_typer.py`)
- Duplicated command logic
- Feature gaps between implementations
- Comments mentioning "legacy", "old", "deprecated"
- Multiple ways to invoke the same functionality
- Inconsistent option naming between implementations

## Best Practices

1. **Single Source of Truth**: One implementation per feature
2. **Feature Parity**: New implementation must match old functionality
3. **Gradual Migration**: Deprecation warnings before removal
4. **User Communication**: Clear migration path documentation
5. **Testing**: Comprehensive tests for unified implementation

## Current Status

**ACTION REQUIRED**: Merge `cli_typer.py` and `cli/main.py` into single implementation

Priority tasks:
1. Add commit analysis to `apg` command
2. Implement `--staged`, `--commit` flags in Typer CLI
3. Add deprecation warnings to Click CLI
4. Update documentation to use unified commands
5. Remove legacy CLI after migration period