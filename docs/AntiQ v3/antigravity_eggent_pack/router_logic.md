# Routing Logic

## Rule table
- trivial + single_file -> worker
- UI / CSS / markup -> worker
- multi_file -> specialist
- backend logic -> specialist
- hard reasoning -> supervisor
- architecture -> supervisor
- bug > 3 attempts -> supervisor

## Pseudocode
```
if task.complexity == trivial:
    use worker

if task.area == ui:
    use worker

if task.scope == multi_file:
    use specialist

if repeated_failures:
    use specialist

if specialist_failed:
    use supervisor

if architecture_decision:
    use supervisor
```
