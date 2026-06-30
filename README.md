# Multi-Source Candidate Data Transformer

## Project Overview
This project is a deterministic backend pipeline that accepts candidate information from multiple heterogeneous sources (structured CSV and unstructured GitHub profiles) and converts them into ONE canonical candidate profile.

The system is strictly deterministic. The same input always generates the same output. It explicitly explains where data comes from, how it was extracted, and its confidence score. It is architected for modularity, testability, and explainability.

## Architecture
The application pipeline flows strictly as follows:
Input Sources -> Parsers -> Canonical Mapper -> Normalization Engine -> Merge Engine -> Conflict Resolution Engine -> Confidence Engine -> Provenance Engine -> Projection Engine -> Schema Validator -> Final JSON Output

## Folder Structure
```
candidate-transformer/
├── inputs/             # Raw data and config JSONs
├── outputs/            # Final projected JSON results
├── parsers/            # Raw ingestion logic (CSV, GitHub)
├── transformers/       # Core pipeline engines (Normalization, Merge, etc.)
├── validator/          # Pydantic schema validation
├── models/             # Canonical data models
├── tests/              # (Placeholder for test suites)
├── main.py             # CLI entrypoint
├── requirements.txt    # Dependencies
└── README.md           # Documentation
```

## Installation & Requirements
- Python 3.9+
- `pydantic>=2.0.0`

```bash
pip install -r requirements.txt
```

## How To Run
```bash
python main.py --csv inputs/recruiter.csv --github octocat --config inputs/config.json
```

## Strategies Used
- **Normalization Strategy:** Phone numbers are strictly converted to E.164. Skills are lowercased, converted to title case, and aliased (e.g. JS -> JavaScript) for uniformity.
- **Merge Strategy:** Arrays like `emails`, `phones`, and `skills` are combined via set unions.
- **Conflict Resolution Strategy:** Scalar discrepancies are resolved deterministically based on source priority (CSV > GitHub).
- **Confidence Strategy:** Each source carries a baseline weight. Final confidence is the average score of all populated properties.
- **Projection Engine:** Transforms the rigidly structured internal schema into whatever arbitrary JSON output the client requests via `config.json`, including throwing dynamic validation errors if required fields are missing.

## Edge Cases
- Missing Input Data: Missing CSVs or inaccessible GitHub APIs do not crash the app; they log warnings and proceed gracefully with whatever data is available.
- Network Failures: Handled gracefully, defaulting to null states for missing segments.

## Future Improvements
- Implement persistent caching for API rate-limits.
- Inject dynamic source prioritization rules via config (rather than hardcoded in ConflictResolutionEngine).
- Scale array deduplication using fuzzy matching or embeddings.
