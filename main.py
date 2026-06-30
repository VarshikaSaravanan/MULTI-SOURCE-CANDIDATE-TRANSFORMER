import argparse
import json
import logging
import os
from parsers.csv_parser import CSVParser
from parsers.github_parser import GitHubParser
from parsers.resume_parser import ResumeParser
from transformers.canonical_mapper import CanonicalMapper
from transformers.normalization_engine import NormalizationEngine
from transformers.merge_engine import MergeEngine
from transformers.conflict_resolution import ConflictResolutionEngine
from transformers.confidence_engine import ConfidenceEngine
from transformers.provenance_engine import ProvenanceEngine
from transformers.projection_engine import ProjectionEngine
from validator.schema_validator import SchemaValidator
from models.candidate import CandidateProfile

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def main():
    parser = argparse.ArgumentParser(description="Multi-Source Candidate Data Transformer")
    parser.add_argument("--csv", required=False, help="Path to recruiter CSV")
    parser.add_argument("--github", required=False, help="GitHub username")
    parser.add_argument("--resume", required=False, help="Path to plain text resume")
    parser.add_argument("--config", required=True, help="Path to projection config JSON")
    args = parser.parse_args()

    with open(args.config, 'r') as f:
        config = json.load(f)

    # 1. Parsing
    logging.info("Reading CSV and Fetching GitHub...")
    raw_records = []
    
    if args.csv and os.path.exists(args.csv):
        csv_parser = CSVParser()
        csv_data = csv_parser.parse(args.csv)
        # Process only the first match or merge all? We'll just take all for this exercise.
        # But realistically we're transforming one candidate. 
        # For simplicity, we just pass the first row if present.
        if csv_data:
            raw_records.append(("csv", csv_data[0]))
        
    if args.github:
        gh_parser = GitHubParser()
        gh_data = gh_parser.parse(args.github)
        if gh_data:
            raw_records.append(("github", gh_data))
            
    if args.resume and os.path.exists(args.resume):
        res_parser = ResumeParser()
        res_data = res_parser.parse(args.resume)
        if res_data:
            raw_records.append(("resume", res_data))

    # 2. Canonical Mapping
    logging.info("Mapping Fields...")
    mapper = CanonicalMapper()
    canonical_records = []
    for source_type, raw_data in raw_records:
        if source_type == "csv":
            canonical_records.append(mapper.map_csv_row(raw_data))
        elif source_type == "github":
            canonical_records.append(mapper.map_github_profile(raw_data))
        elif source_type == "resume":
            canonical_records.append(mapper.map_resume(raw_data))

    # 3. Normalization
    logging.info("Normalizing Data...")
    normalizer = NormalizationEngine()
    normalized_records = [normalizer.normalize(r) for r in canonical_records]

    # 4. Merging
    logging.info("Merging Candidate...")
    merger = MergeEngine()
    merged_data = merger.merge(normalized_records)

    # 5. Conflict Resolution
    logging.info("Resolving Conflicts...")
    resolver = ConflictResolutionEngine()
    resolved_data = resolver.resolve(merged_data)

    # 6. Enrichment
    logging.info("Applying Enrichment (Confidence & Provenance)...")
    conf_engine = ConfidenceEngine()
    resolved_data = conf_engine.calculate(resolved_data)
    
    prov_engine = ProvenanceEngine()
    resolved_data = prov_engine.generate_provenance(resolved_data)

    # 7. Internal Schema validation
    resolved_data["candidate_id"] = "CAND-001"
    canonical_obj = CandidateProfile(**resolved_data)

    # 8. Projection
    logging.info("Applying Projection...")
    proj_engine = ProjectionEngine(config)
    final_dict = proj_engine.project(canonical_obj.model_dump())

    # 9. Output Validation
    logging.info("Validating Schema...")
    validator = SchemaValidator()
    validator.validate(final_dict, config)

    # 10. Write Output
    logging.info("Writing Output...")
    os.makedirs("outputs", exist_ok=True)
    with open("outputs/final_candidate.json", "w", encoding='utf-8') as f:
        json.dump(final_dict, f, indent=2)
        
    logging.info("Success! Data written to outputs/final_candidate.json")

if __name__ == "__main__":
    main()
