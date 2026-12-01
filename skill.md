# Ponytail Skill Definition

## Skill: ponytail
**Category:** Productivity / Minimal Code Development  
**Version:** 0.9.3  
**Forces the laziest solution that actually works**

### Philosophy
- **YAGNI**: Question whether the task needs to exist at all
- **Standard library first**: Reach for stdlib before custom code
- **Native features**: Use platform features before dependencies
- **One line before fifty**: Keep it under 50 lines if possible
- **Minimal code**: Simplest, shortest solution that works

### Intensity Levels
- `lite`: Minimal interference, standard practices
- `full` (default): Standard minimal approach
- `ultra`: Most aggressive minimalism

### Usage Triggers
- User says "ponytail", "be lazy", "lazy mode"
- "simplest solution", "minimal solution"
- "yagni", "do less", "shortest path"
- Complaints about over-engineering, bloat, boilerplate
- Unnecessary dependencies

### Do NOT Use For
- Non-coding requests (general knowledge, prose, translation, summaries, recipes)

### Install
```
npx get-skill add dietrichgebert/ponytail
```

### Example
```python
# Before (over-engineered):
def process(data):
    processor = DataProcessor()
    validator = Validator()
    enricher = Enricher()
    return processor.process(validator.enrich(data))

# After (ponytail minimal):
def process(data):
    return [x for x in data if x]  # One line does it
```