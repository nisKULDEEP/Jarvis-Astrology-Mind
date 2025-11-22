#!/usr/bin/env python3
"""
Enhanced Jyotish Dataset Auditor - Detailed Gap Analysis
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Set

BASE_PATH = Path("/Users/niskuldeep/bhaktisathi/jarvis/rag/data/v2/vedas")

EXPECTED_9_GRAHAS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
EXPECTED_12_RASHIS = ["mesha", "vrishabha", "mithuna", "karkata", "simha", "kanya", 
                       "tula", "vrischika", "dhanu", "makara", "kumbha", "meena"]
EXPECTED_12_HOUSES = list(range(1, 13))
EXPECTED_27_NAKSHATRAS = list(range(1, 28))

def check_phaladeepika_gaps():
    """Check Phaladeepika specific gaps"""
    print("\n" + "="*80)
    print("📖 PHALADEEPIKA - Detailed Gap Analysis")
    print("="*80)
    
    pd_path = BASE_PATH / "phaladeepika"
    
    # Check graha_in_bhava (expected: 9 files for 9 planets × 12 houses each)
    graha_in_bhava = pd_path / "graha_in_bhava"
    if not graha_in_bhava.exists():
        print("\n❌ MISSING: graha_in_bhava/ directory")
        print("   Expected files:")
        for graha in EXPECTED_9_GRAHAS:
            print(f"     - {graha}_1_to_12.json")
    
    # Check rashi (expected: 12 files)
    rashi_dir = pd_path / "rashi"
    if rashi_dir.exists():
        existing = [f.stem for f in rashi_dir.glob("*.json")]
        missing = [r for r in EXPECTED_12_RASHIS if r not in existing]
        if missing:
            print(f"\n❌ MISSING Rashi files ({len(missing)}/12):")
            for r in missing:
                print(f"     - {r}.json")
    else:
        print("\n❌ MISSING: rashi/ directory (need all 12 rashis)")
    
    # Check transit
    transit_dir = pd_path / "gochara"
    if transit_dir.exists():
        files = list(transit_dir.glob("*.json"))
        print(f"\n✓ Transit/Gochara: {len(files)} files found")
        print("   ⚠️  Expected: gochara_108.json (9 planets × 12 houses)")
        print("   ⚠️  Expected: gochara_with_vedha.json")
    
    # Check yogas
    yogas_dir = pd_path / "yogas"
    if yogas_dir.exists():
        files = list(yogas_dir.glob("*.json"))
        print(f"\n✓ Yogas: {len(files)} files")
        print("   Expected files:")
        print("     - rajayoga.json")
        print("     - arishta.json")
        print("     - dhana_yogas.json")
        print("     - viparita.json")
        print("     - all_yogas.json")

def check_bphs_gaps():
    """Check BPHS specific gaps"""
    print("\n" + "="*80)
    print("📖 BPHS - Detailed Gap Analysis")
    print("="*80)
    
    bphs_path = BASE_PATH / "bphs"
    
    # Check house_lords
    house_lords = bphs_path / "house_lords"
    if not house_lords.exists():
        print("\n❌ MISSING: house_lords/ directory")
        print("   This is CRITICAL for lordship analysis")
    
    # Check graha_in_bhava
    gib = bphs_path / "graha_in_bhava"
    if gib.exists():
        files = list(gib.glob("*.json"))
        print(f"\n⚠️  graha_in_bhava: {len(files)} files")
        print(f"   Expected: 9 files (one per planet covering all 12 houses)")
        if len(files) < 9:
            print(f"   MISSING: {9 - len(files)} planet files")
    
    # Check strengths
    strengths_dir = bphs_path / "strengths"
    if not strengths_dir.exists():
        print("\n❌ MISSING: strengths/ directory")
        print("   Expected files:")
        print("     - shadbala.json")
        print("     - ashtakavarga.json")
        print("     - bhava_bala.json")
    
    # Check rashi completeness
    rashi_dir = bphs_path / "rashi"
    if rashi_dir.exists():
        with open(rashi_dir / "characteristics.json") as f:
            data = json.load(f)
            print(f"\n✓ Rashi characteristics: {len(data)} records")
            if len(data) < 12:
                print(f"   ⚠️  Only {len(data)}/12 rashis covered")
    
    # Check nakshatra
    nakshatra_dir = bphs_path / "nakshatra"
    if nakshatra_dir.exists():
        files = list(nakshatra_dir.glob("*.json"))
        print(f"\n⚠️  Nakshatra: {len(files)} files")
        print("   Expected: Detailed coverage of all 27 nakshatras")

def check_saravali_gaps():
    """Check Saravali specific gaps"""
    print("\n" + "="*80)
    print("📖 SARAVALI - Detailed Gap Analysis")
    print("="*80)
    
    saravali_path = BASE_PATH / "saravali"
    
    # Check bhava (graha in bhava)
    bhava_dir = saravali_path / "bhava"
    if bhava_dir.exists():
        files = list(bhava_dir.glob("*.json"))
        print(f"\n⚠️  Bhava/Planet-in-House: {len(files)} files")
        
        # Check which planets are complete
        planet_files = [f.stem for f in files if "in_houses" in f.stem]
        print(f"   Completed planets: {planet_files}")
        
        remaining = []
        for graha in EXPECTED_9_GRAHAS:
            if f"{graha}_in_houses" not in planet_files:
                remaining.append(graha)
        
        if remaining:
            print(f"\n   ❌ MISSING planet files ({len(remaining)}/9):")
            for p in remaining:
                print(f"      - {p}_in_houses.json")
    
    # Check nakshatra (CRITICAL for Saravali)
    nakshatra_dir = saravali_path / "nakshatra"
    if not nakshatra_dir.exists() or not list(nakshatra_dir.glob("*.json")):
        print("\n❌ CRITICAL MISSING: nakshatra/ directory")
        print("   Saravali has extensive nakshatra coverage!")
        print("   Expected: all_nakshatras.json with 27 nakshatras")
        print("   Each nakshatra should include:")
        print("     - Gana (Deva/Manushya/Rakshasa)")
        print("     - Guna (Sattva/Rajas/Tamas)")
        print("     - Gender (Male/Female)")
        print("     - Lord (ruling planet)")
        print("     - Symbol")
        print("     - Psychological characteristics")
    
    # Check female_horoscopy
    female_dir = saravali_path / "female_horoscopy"
    if not female_dir.exists() or not list(female_dir.glob("*.json")):
        print("\n❌ MISSING: female_horoscopy/ directory")
        print("   Saravali has dedicated chapters on female horoscopy")
    
    # Check rashi
    rashi_dir = saravali_path / "rashi"
    if not rashi_dir.exists():
        print("\n❌ MISSING: rashi/ directory")
        print("   Expected: all 12 rashi characteristics from Saravali")

def check_missing_texts():
    """Check completely missing texts"""
    print("\n" + "="*80)
    print("📖 COMPLETELY MISSING TEXTS")
    print("="*80)
    
    missing_texts = [
        {
            "name": "Kalaprakasika",
            "dir": "kalaprakasika",
            "description": "Muhurta (electional astrology) text",
            "files": [
                "muhurtas.json - All auspicious timings",
                "panchang_rules.json - Tithi, Vara, Nakshatra rules",
                "activity_results.json - Results of activities by timing"
            ]
        },
        {
            "name": "Laghu Parashari",
            "dir": "laghu_parashari",
            "description": "Condensed version of BPHS, strong on dashas",
            "files": [
                "mahadasha.json - 9 mahadasha periods",
                "antardasha_matrix.json - 81 antardasha combinations (9×9)"
            ]
        },
        {
            "name": "Uttara Kalamrita",
            "dir": "uttara_kalamrita",
            "description": "Advanced text on yogas and predictions",
            "files": [
                "graha.json - Advanced planetary principles",
                "bhava.json - Advanced house analysis",
                "yogas.json - Rare and powerful yogas",
                "miscellaneous.json - Various special topics"
            ]
        }
    ]
    
    for text in missing_texts:
        print(f"\n❌ {text['name']} ({text['dir']}/)")
        print(f"   Description: {text['description']}")
        print(f"   Expected files:")
        for f in text['files']:
            print(f"      - {f}")
        print(f"   📁 Create at: /Users/niskuldeep/bhaktisathi/jarvis/rag/data/v2/vedas/{text['dir']}/")

def generate_extraction_priority():
    """Generate prioritized extraction list"""
    print("\n" + "="*80)
    print("🎯 EXTRACTION PRIORITY RECOMMENDATIONS")
    print("="*80)
    
    priorities = [
        {
            "rank": 1,
            "item": "Saravali - Remaining Planets in Houses",
            "reason": "Foundation for planet-house predictions",
            "files": "mercury_in_houses.json, venus_in_houses.json, saturn_in_houses.json, rahu_in_houses.json, ketu_in_houses.json",
            "records": "7 planets × 12 houses = 84 records (excluding Sun & Moon already done)"
        },
        {
            "rank": 2,
            "item": "Saravali - 27 Nakshatras",
            "reason": "CRITICAL - Nakshatra analysis is foundation of Vedic astrology",
            "files": "all_nakshatras.json",
            "records": "27 nakshatras with complete characteristics"
        },
        {
            "rank": 3,
            "item": "BPHS - House Lords Analysis",
            "reason": "Essential for understanding lordship effects",
            "files": "house_lords/ directory with lordship rules",
            "records": "12 houses × various sign lords"
        },
        {
            "rank": 4,
            "item": "Phaladeepika - 12 Rashis",
            "reason": "Sign characteristics from authoritative source",
            "files": "mesha.json through meena.json (12 files)",
            "records": "12 complete rashi descriptions"
        },
        {
            "rank": 5,
            "item": "Phaladeepika - Graha in Bhava",
            "reason": "Another authoritative source for planet-house combinations",
            "files": "9 files (sun_1_to_12.json, etc.)",
            "records": "9 planets × 12 houses = 108 records"
        },
        {
            "rank": 6,
            "item": "BPHS - Strengths (Shadbala, Ashtakavarga)",
            "reason": "Mathematical strength calculations",
            "files": "shadbala.json, ashtakavarga.json",
            "records": "Rules and formulas for planetary strengths"
        },
        {
            "rank": 7,
            "item": "Phaladeepika - 108 Transits",
            "reason": "Complete gochara system with vedha",
            "files": "gochara_108.json, gochara_with_vedha.json",
            "records": "9 planets × 12 houses = 108 transit results"
        },
        {
            "rank": 8,
            "item": "Laghu Parashari - Complete",
            "reason": "Authoritative dasha system",
            "files": "mahadasha.json, antardasha_matrix.json",
            "records": "9 mahadashas + 81 antardashas"
        },
        {
            "rank": 9,
            "item": "Kalaprakasika - Complete",
            "reason": "Muhurta principles for timing",
            "files": "muhurtas.json, panchang_rules.json, activity_results.json",
            "records": "Electional astrology rules"
        },
        {
            "rank": 10,
            "item": "Uttara Kalamrita - Complete",
            "reason": "Advanced yogas and rare combinations",
            "files": "graha.json, bhava.json, yogas.json, miscellaneous.json",
            "records": "Advanced principles and rare yogas"
        }
    ]
    
    for p in priorities:
        print(f"\n#{p['rank']} - {p['item']}")
        print(f"    Reason: {p['reason']}")
        print(f"    Files: {p['files']}")
        print(f"    Scope: {p['records']}")

if __name__ == "__main__":
    print("="*80)
    print("🔍 JYOTISH DATASET QUALITY AUDIT - DETAILED GAP ANALYSIS")
    print("="*80)
    
    check_phaladeepika_gaps()
    check_bphs_gaps()
    check_saravali_gaps()
    check_missing_texts()
    generate_extraction_priority()
    
    print("\n" + "="*80)
    print("✅ AUDIT COMPLETE")
    print("="*80)
