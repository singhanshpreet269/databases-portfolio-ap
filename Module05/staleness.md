[← Back to Portfolio Overview](../README.md) | [Module 5 notes](normalization-notes.md)

```text
=== 1. before: both agree ===
| normalized_site | report_site |
|-----------------|-------------|
| Bielefeld       | Bielefeld   |
=== 2. after updating only machine: report is STALE ===
| normalized_site | report_site |
|-----------------|-------------|
| Hamburg         | Bielefeld   |
=== 3. fix A: scheduled rebuild ===
| report_rows |
|-------------|
|      200000 |
| normalized_site | report_site |
|-----------------|-------------|
| Hamburg         | Hamburg     |
=== 4. fix B: trigger keeps the report in sync ===
| normalized_site | report_site |
|-----------------|-------------|
| Berlin          | Berlin      |
```
