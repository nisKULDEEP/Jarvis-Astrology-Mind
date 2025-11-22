#!/usr/bin/env python3
"""
Jyotish Dataset Quality Auditor (Grade-S)
Comprehensive audit of Vedic astrology dataset
"""

import json
import os
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set, Any

# Expected structure
EXPECTED_GRAHAS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
EXPECTED_RASHIS = ["mesha", "vrishabha", "mithuna", "karkata", "simha", "kanya", 
                   "tula", "vrischika", "dhanu", "makara", "kumbha", "meena"]
EXPECTED_HOUSES = list(range(1, 13))
EXPECTED_NAKSHATRAS = 27

# Schema required fields
REQUIRED_FIELDS = ["id", "source", "chapter", "verse_start", "verse_end", 
                   "sanskrit", "iast", "translation_en", "translation_hi",
                   "commentary_en", "effects", "do", "avoid", "tags", 
                   "keywords", "notes"]

class DatasetAuditor:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.errors = []
        self.warnings = []
        self.missing_files = []
        self.incomplete_sections = []
        self.missing_sanskrit = []
        self.stats = defaultdict(int)
        
    def audit_json_file(self, filepath: Path) -> Dict[str, Any]:
        """Audit a single JSON file"""
        result = {
            "file": str(filepath.relative_to(self.base_path)),
            "valid": True,
            "record_count": 0,
            "issues": []
        }
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                result["valid"] = False
                result["issues"].append("Root element is not an array")
                return result
            
            result["record_count"] = len(data)
            
            for idx, record in enumerate(data):
                # Check required fields
                missing_fields = [f for f in REQUIRED_FIELDS if f not in record]
                if missing_fields:
                    result["issues"].append(f"Record {idx}: Missing fields: {missing_fields}")
                
                # Check for missing Sanskrit
                if record.get("sanskrit") is None:
                    self.missing_sanskrit.append({
                        "file": result["file"],
                        "record_id": record.get("id", f"index_{idx}")
                    })
                
                # Check notes structure
                if "notes" in record:
                    notes = record["notes"]
                    if not isinstance(notes, dict):
                        result["issues"].append(f"Record {idx}: notes is not a dictionary")
                    elif "need_source" not in notes:
                        result["issues"].append(f"Record {idx}: notes missing 'need_source' field")
                
        except json.JSONDecodeError as e:
            result["valid"] = False
            result["issues"].append(f"JSON parse error: {e}")
        except Exception as e:
            result["valid"] = False
            result["issues"].append(f"Error reading file: {e}")
        
        return result
    
    def check_text_completeness(self, text_name: str, text_path: Path):
        """Check completeness of a specific text"""
        print(f"\n{'='*80}")
        print(f"Auditing: {text_name}")
        print(f"{'='*80}")
        
        if not text_path.exists():
            self.missing_files.append(f"{text_name}/ [ENTIRE DIRECTORY MISSING]")
            print(f"❌ Directory not found: {text_path}")
            return
        
        # Check graha directory
        graha_dir = text_path / "graha"
        if graha_dir.exists():
            files = list(graha_dir.glob("*.json"))
            print(f"\n📂 graha/ - Found {len(files)} files")
            for f in files:
                result = self.audit_json_file(f)
                print(f"  ✓ {f.name} ({result['record_count']} records)")
                if result['issues']:
                    print(f"    ⚠️  Issues: {result['issues']}")
        else:
            print(f"❌ Missing: graha/")
            self.missing_files.append(f"{text_name}/graha/")
        
        # Check rashi directory
        rashi_dir = text_path / "rashi"
        if rashi_dir.exists():
            files = list(rashi_dir.glob("*.json"))
            print(f"\n📂 rashi/ - Found {len(files)} files")
            for f in files:
                result = self.audit_json_file(f)
                print(f"  ✓ {f.name} ({result['record_count']} records)")
        else:
            print(f"❌ Missing: rashi/")
            self.missing_files.append(f"{text_name}/rashi/")
        
        # Check bhava directory
        bhava_dir = text_path / "bhava"
        if bhava_dir.exists():
            files = list(bhava_dir.glob("*.json"))
            print(f"\n📂 bhava/ - Found {len(files)} files")
            for f in files:
                result = self.audit_json_file(f)
                print(f"  ✓ {f.name} ({result['record_count']} records)")
        else:
            print(f"❌ Missing: bhava/")
            self.missing_files.append(f"{text_name}/bhava/")
        
        # Check yogas directory
        yogas_dir = text_path / "yogas"
        if yogas_dir.exists():
            files = list(yogas_dir.glob("*.json"))
            print(f"\n📂 yogas/ - Found {len(files)} files")
            for f in files:
                result = self.audit_json_file(f)
                print(f"  ✓ {f.name} ({result['record_count']} records)")
        else:
            print(f"❌ Missing: yogas/")
            self.missing_files.append(f"{text_name}/yogas/")
    
    def run_full_audit(self):
        """Run complete audit"""
        print("🔍 JYOTISH DATASET QUALITY AUDIT (Grade-S)")
        print("="*80)
        
        # Check main texts
        texts = {
            "Phaladeepika": "phaladeepika",
            "BPHS": "bphs",
            "Saravali": "saravali",
            "Kalaprakasika": "kalaprakasika",
            "Laghu Parashari": "laghu_parashari",
            "Uttara Kalamrita": "uttara_kalamrita"
        }
        
        for name, dirname in texts.items():
            self.check_text_completeness(name, self.base_path / dirname)
        
        # Generate report
        self.generate_report()
    
    def generate_report(self):
        """Generate final audit report"""
        print(f"\n\n{'='*80}")
        print("📊 AUDIT SUMMARY")
        print(f"{'='*80}\n")
        
        print(f"❌ Missing Directories/Files ({len(self.missing_files)}):")
        for item in self.missing_files:
            print(f"  - {item}")
        
        print(f"\n⚠️  Missing Sanskrit Verses ({len(self.missing_sanskrit)}):")
        if len(self.missing_sanskrit) > 10:
            print(f"  [Showing first 10 of {len(self.missing_sanskrit)}]")
            for item in self.missing_sanskrit[:10]:
                print(f"  - {item['file']}: {item['record_id']}")
        else:
            for item in self.missing_sanskrit:
                print(f"  - {item['file']}: {item['record_id']}")
        
        print(f"\n{'='*80}")
        print("RECOMMENDATIONS:")
        print(f"{'='*80}")
        self.generate_recommendations()
    
    def generate_recommendations(self):
        """Generate specific recommendations"""
        recs = []
        
        # Missing texts
        if any("kalaprakasika" in m.lower() for m in self.missing_files):
            recs.append({
                "priority": "HIGH",
                "item": "Kalaprakasika",
                "action": "Extract muhurta principles, panchang rules, and activity results",
                "directory": "rag/data/v2/vedas/kalaprakasika/",
                "files_needed": ["muhurtas.json", "panchang_rules.json", "activity_results.json"]
            })
        
        if any("laghu_parashari" in m.lower() for m in self.missing_files):
            recs.append({
                "priority": "HIGH",
                "item": "Laghu Parashari",
                "action": "Extract complete dasha system with antardasha matrix",
                "directory": "rag/data/v2/vedas/laghu_parashari/",
                "files_needed": ["mahadasha.json", "antardasha_matrix.json"]
            })
        
        if any("uttara_kalamrita" in m.lower() for m in self.missing_files):
            recs.append({
                "priority": "HIGH",
                "item": "Uttara Kalamrita",
                "action": "Extract advanced yogas and miscellaneous principles",
                "directory": "rag/data/v2/vedas/uttara_kalamrita/",
                "files_needed": ["graha.json", "bhava.json", "yogas.json", "miscellaneous.json"]
            })
        
        # Incomplete sections
        if any("phaladeepika/rashi" in m for m in self.missing_files):
            recs.append({
                "priority": "MEDIUM",
                "item": "Phaladeepika Rashi",
                "action": "Extract all 12 rashi characteristics",
                "directory": "rag/data/v2/vedas/phaladeepika/rashi/",
                "files_needed": ["mesha.json", "vrishabha.json", "...(all 12)"]
            })
        
        for idx, rec in enumerate(recs, 1):
            print(f"\n[{rec['priority']}] Recommendation #{idx}:")
            print(f"  Item: {rec['item']}")
            print(f"  Action: {rec['action']}")
            print(f"  Directory: {rec['directory']}")
            print(f"  Files: {', '.join(rec['files_needed'])}")

if __name__ == "__main__":
    auditor = DatasetAuditor("/Users/niskuldeep/bhaktisathi/jarvis/rag/data/v2/vedas")
    auditor.run_full_audit()
