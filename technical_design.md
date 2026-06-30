# Step 1 - Technical Design (One Pager)

## Pipeline Breakdown
The deterministic data processing pipeline follows these sequential, strictly separated modules:
1. **Detect & Extract (Parsers):** Ingest raw data from CSV (structured) and GitHub REST API (unstructured). Returns raw dictionaries without altering source data.
2. **Standardize (Canonical Mapper):** Maps raw source keys into the Canonical Data Model fields, hiding source differences.
3. **Normalize (Normalization Engine):** Applies strict formatting rules independently (E.164 for phones, Title Case for skills, YYYY-MM for dates).
4. **Merge (Merge Engine):** Groups arrays (like skills, links) across sources using set union. Groups scalar fields into potential candidate pools.
5. **Resolve (Conflict Resolution Engine):** Applies deterministic priority rules (Recruiter CSV > GitHub) to select a single scalar winner when sources disagree.
6. **Enrich (Confidence & Provenance):** 
   - *Provenance:* Tags each field with its origin and extraction method.
   - *Confidence:* Computes a score based on source weight and data completeness.
7. **Shape (Projection Engine):** Applies runtime configurations to filter, rename, or drop fields.
8. **Validate (Schema Validator):** Dynamically ensures the final projected payload satisfies required types and nullability rules.

## Canonical Output Schema & Normalization Formats
**Canonical Schema:**
- `candidate_id` (String)
- `full_name` (String, Optional)
- `emails` (List of Strings)
- `phones` (List of Strings)
- `location` (String, Optional)
- `links` (List of Strings)
- `headline` (String, Optional)
- `years_experience` (Integer, Optional)
- `skills` (List of Strings)
- `experience` (List of Objects: company, title, start_date, end_date)
- `education` (List of Objects)

**Normalization Formats:**
- **Phones:** E.164 standard (e.g., `+19876543210`). Invalid/garbage phones are dropped.
- **Dates:** `YYYY-MM` format for experience blocks.
- **Skills:** Title Cased, trimmed, duplicates removed, and aliased (e.g., `js` -> `JavaScript`).
- **Country/Location:** (Descoped under time pressure - mapped directly).

## Merge, Conflict Resolution & Confidence Policy
- **Merge Policy (Arrays):** `emails`, `phones`, `skills`, and `links` are merged across sources using set union. Duplicates are implicitly dropped.
- **Conflict Resolution (Scalars):** When sources disagree on scalar fields (e.g., `full_name`, `headline`), a deterministic priority list is used: `1. Recruiter CSV > 2. GitHub`. The highest priority non-null value wins. 
- **Confidence Assignment:** Each source provides a baseline confidence (`Recruiter CSV: 0.95`, `GitHub: 0.80`, `Merged Array: 0.85`). The overall profile confidence is the mathematical average of the baseline confidence of all populated fields.

## Runtime Custom-Output Config
The `ProjectionEngine` evaluates a `config.json` at runtime which dictates:
- `source_field` -> `output_field` mapping (e.g., mapping `full_name` to `Name`).
- Missing value behaviors: `null` (leave as null), `omit` (remove key entirely), or `error` (raise an exception and abort).
- Toggles to include/exclude metadata (`confidence` and `provenance`).
The `SchemaValidator` dynamically generates a Pydantic model at runtime based on this exact configuration to validate the final output payload before saving.

## Edge Cases Handled & Descoped Items
**Handled Edge Cases:**
1. **Network/API Unavailability:** If GitHub API fails or rate-limits, the parser logs a warning, returns None, and the pipeline continues gracefully with just CSV data.
2. **Garbage Phone Numbers:** Non-numeric characters are stripped. If the result cannot be formed into an E.164 string (e.g. fewer than 10 digits), it is safely dropped.
3. **Missing Critical Data:** Handled by the Projection Engine. If a custom config dictates a field must exist (`missing: error`) and it is not populated after merging, the system throws a deterministic error rather than emitting invalid JSON.
4. **Duplicate Skill Variations:** E.g., `Java Script` and `js` are mapped to the canonical `JavaScript` during normalization before merge, preventing duplicate entities.

**Deliberately Descoped Under Time Pressure:**
- Extensive Country Code Normalization (ISO Alpha-2).
- Fuzzy Matching for Experience Merging (currently, experience blocks are appended).
- Pagination for GitHub API (assuming simple user profiles for demo purposes).
- Advanced logging systems (DataDog/Sentry).
