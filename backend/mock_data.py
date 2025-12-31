"""
TrueMass Mock Data Generator
Realistic pharmaceutical degradation study data for demonstration
"""
from database import (
    init_database, create_study, create_sample, 
    save_analysis_result, clear_database
)
from models import InterpretationEngine

def seed_database():
    """Seed the database with realistic mock data"""
    
    # Initialize database
    init_database()
    clear_database()
    
    engine = InterpretationEngine()
    
    # ==================== Study 1: Amlodipine Besylate ====================
    study1_id = create_study(
        name="Amlodipine Forced Degradation Study",
        api_name="Amlodipine Besylate",
        description="Comprehensive forced degradation study for method validation",
        analyst="Dr. Sarah Chen"
    )
    
    # Acid hydrolysis samples
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 85.2,
        'total_degradants_percent': 12.8,
        'theoretical_mass': 100.0,
        'recovered_mass': 98.0
    }
    s1 = create_sample(
        study_id=study1_id,
        stress_condition="Acid Hydrolysis (0.1N HCl)",
        time_point="24 hours",
        initial_api=100.0,
        final_api=85.2,
        degradants=[
            {"name": "Impurity-A", "percent": 5.2, "rrt": 0.85},
            {"name": "Impurity-B", "percent": 4.1, "rrt": 1.12},
            {"name": "Impurity-C", "percent": 2.3, "rrt": 1.45},
            {"name": "Unknown-1", "percent": 1.2, "rrt": 0.72}
        ],
        theoretical_mass=100.0,
        recovered_mass=98.0
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study1_id, s1, result)
    
    # Base hydrolysis samples
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 78.5,
        'total_degradants_percent': 18.2,
        'theoretical_mass': 100.0,
        'recovered_mass': 96.7
    }
    s2 = create_sample(
        study_id=study1_id,
        stress_condition="Base Hydrolysis (0.1N NaOH)",
        time_point="24 hours",
        initial_api=100.0,
        final_api=78.5,
        degradants=[
            {"name": "Impurity-D", "percent": 8.5, "rrt": 0.65},
            {"name": "Impurity-E", "percent": 5.8, "rrt": 0.92},
            {"name": "Impurity-F", "percent": 2.4, "rrt": 1.28},
            {"name": "Unknown-2", "percent": 1.5, "rrt": 1.55}
        ],
        theoretical_mass=100.0,
        recovered_mass=96.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study1_id, s2, result)
    
    # Oxidative degradation
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 72.3,
        'total_degradants_percent': 22.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 94.8
    }
    s3 = create_sample(
        study_id=study1_id,
        stress_condition="Oxidative (3% H2O2)",
        time_point="48 hours",
        initial_api=100.0,
        final_api=72.3,
        degradants=[
            {"name": "N-Oxide", "percent": 12.5, "rrt": 0.78},
            {"name": "Impurity-G", "percent": 6.2, "rrt": 1.05},
            {"name": "Impurity-H", "percent": 2.8, "rrt": 1.35},
            {"name": "Unknown-3", "percent": 1.0, "rrt": 0.55}
        ],
        theoretical_mass=100.0,
        recovered_mass=94.8
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study1_id, s3, result)
    
    # Thermal degradation
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 92.1,
        'total_degradants_percent': 6.8,
        'theoretical_mass': 100.0,
        'recovered_mass': 98.9
    }
    s4 = create_sample(
        study_id=study1_id,
        stress_condition="Thermal (60°C)",
        time_point="7 days",
        initial_api=100.0,
        final_api=92.1,
        degradants=[
            {"name": "Thermal-Deg-1", "percent": 4.2, "rrt": 0.88},
            {"name": "Thermal-Deg-2", "percent": 2.6, "rrt": 1.18}
        ],
        theoretical_mass=100.0,
        recovered_mass=98.9
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study1_id, s4, result)
    
    # Photolytic degradation
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 88.4,
        'total_degradants_percent': 9.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 97.9
    }
    s5 = create_sample(
        study_id=study1_id,
        stress_condition="Photolytic (ICH Q1B)",
        time_point="1.2M lux·hr",
        initial_api=100.0,
        final_api=88.4,
        degradants=[
            {"name": "Photo-Deg-1", "percent": 5.8, "rrt": 0.72},
            {"name": "Photo-Deg-2", "percent": 2.4, "rrt": 0.95},
            {"name": "Photo-Deg-3", "percent": 1.3, "rrt": 1.42}
        ],
        theoretical_mass=100.0,
        recovered_mass=97.9
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study1_id, s5, result)
    
    # ==================== Study 2: Metformin HCl ====================
    study2_id = create_study(
        name="Metformin Extended Release FD Study",
        api_name="Metformin Hydrochloride",
        description="Forced degradation study for extended release formulation",
        analyst="Dr. James Martinez"
    )
    
    # Acid hydrolysis
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 95.2,
        'total_degradants_percent': 3.8,
        'theoretical_mass': 100.0,
        'recovered_mass': 99.0
    }
    s6 = create_sample(
        study_id=study2_id,
        stress_condition="Acid Hydrolysis (1N HCl)",
        time_point="6 hours",
        initial_api=100.0,
        final_api=95.2,
        degradants=[
            {"name": "Melamine", "percent": 2.1, "rrt": 0.45},
            {"name": "Impurity-M1", "percent": 1.7, "rrt": 0.82}
        ],
        theoretical_mass=100.0,
        recovered_mass=99.0
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study2_id, s6, result)
    
    # Base hydrolysis - problematic
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 68.2,
        'total_degradants_percent': 24.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 92.7
    }
    s7 = create_sample(
        study_id=study2_id,
        stress_condition="Base Hydrolysis (1N NaOH)",
        time_point="6 hours",
        initial_api=100.0,
        final_api=68.2,
        degradants=[
            {"name": "Dicyandiamide", "percent": 15.2, "rrt": 0.35},
            {"name": "Impurity-M2", "percent": 5.8, "rrt": 0.68},
            {"name": "Unknown-M1", "percent": 3.5, "rrt": 1.25}
        ],
        theoretical_mass=100.0,
        recovered_mass=92.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study2_id, s7, result)
    
    # Oxidative
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 91.5,
        'total_degradants_percent': 7.2,
        'theoretical_mass': 100.0,
        'recovered_mass': 98.7
    }
    s8 = create_sample(
        study_id=study2_id,
        stress_condition="Oxidative (3% H2O2)",
        time_point="24 hours",
        initial_api=100.0,
        final_api=91.5,
        degradants=[
            {"name": "Impurity-M3", "percent": 4.5, "rrt": 0.92},
            {"name": "Impurity-M4", "percent": 2.7, "rrt": 1.15}
        ],
        theoretical_mass=100.0,
        recovered_mass=98.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study2_id, s8, result)
    
    # ==================== Study 3: Atorvastatin Calcium ====================
    study3_id = create_study(
        name="Atorvastatin Stability Indicating Method",
        api_name="Atorvastatin Calcium",
        description="Stability indicating method development and validation",
        analyst="Dr. Emily Watson"
    )
    
    # Acid - Good mass balance
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 89.5,
        'total_degradants_percent': 9.8,
        'theoretical_mass': 100.0,
        'recovered_mass': 99.3
    }
    s9 = create_sample(
        study_id=study3_id,
        stress_condition="Acid Hydrolysis (0.5N HCl)",
        time_point="4 hours",
        initial_api=100.0,
        final_api=89.5,
        degradants=[
            {"name": "Lactone", "percent": 6.2, "rrt": 1.35},
            {"name": "Impurity-A1", "percent": 2.4, "rrt": 0.75},
            {"name": "Impurity-A2", "percent": 1.2, "rrt": 0.88}
        ],
        theoretical_mass=100.0,
        recovered_mass=99.3
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study3_id, s9, result)
    
    # Base
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 82.1,
        'total_degradants_percent': 16.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 98.6
    }
    s10 = create_sample(
        study_id=study3_id,
        stress_condition="Base Hydrolysis (0.5N NaOH)",
        time_point="4 hours",
        initial_api=100.0,
        final_api=82.1,
        degradants=[
            {"name": "Open Acid", "percent": 9.8, "rrt": 0.65},
            {"name": "Impurity-A3", "percent": 4.2, "rrt": 0.92},
            {"name": "Impurity-A4", "percent": 2.5, "rrt": 1.18}
        ],
        theoretical_mass=100.0,
        recovered_mass=98.6
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study3_id, s10, result)
    
    # Oxidative - problematic
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 65.2,
        'total_degradants_percent': 28.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 93.7
    }
    s11 = create_sample(
        study_id=study3_id,
        stress_condition="Oxidative (3% H2O2)",
        time_point="24 hours",
        initial_api=100.0,
        final_api=65.2,
        degradants=[
            {"name": "Epoxide", "percent": 15.2, "rrt": 0.82},
            {"name": "N-Oxide", "percent": 8.5, "rrt": 0.95},
            {"name": "Unknown-A1", "percent": 4.8, "rrt": 1.28}
        ],
        theoretical_mass=100.0,
        recovered_mass=93.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study3_id, s11, result)
    
    # Thermal
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 94.8,
        'total_degradants_percent': 4.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 99.3
    }
    s12 = create_sample(
        study_id=study3_id,
        stress_condition="Thermal (80°C)",
        time_point="5 days",
        initial_api=100.0,
        final_api=94.8,
        degradants=[
            {"name": "Lactone", "percent": 3.2, "rrt": 1.35},
            {"name": "Impurity-A5", "percent": 1.3, "rrt": 0.72}
        ],
        theoretical_mass=100.0,
        recovered_mass=99.3
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study3_id, s12, result)
    
    # Photolytic
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 91.2,
        'total_degradants_percent': 7.8,
        'theoretical_mass': 100.0,
        'recovered_mass': 99.0
    }
    s13 = create_sample(
        study_id=study3_id,
        stress_condition="Photolytic (ICH Q1B)",
        time_point="1.2M lux·hr",
        initial_api=100.0,
        final_api=91.2,
        degradants=[
            {"name": "Photo-A1", "percent": 4.5, "rrt": 0.68},
            {"name": "Photo-A2", "percent": 2.2, "rrt": 0.85},
            {"name": "Photo-A3", "percent": 1.1, "rrt": 1.42}
        ],
        theoretical_mass=100.0,
        recovered_mass=99.0
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study3_id, s13, result)
    
    # ==================== Study 4: Omeprazole ====================
    study4_id = create_study(
        name="Omeprazole DR Capsule FD Study",
        api_name="Omeprazole",
        description="Delayed release capsule forced degradation evaluation",
        analyst="Dr. Michael Brown"
    )
    
    # Very acid sensitive
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 45.2,
        'total_degradants_percent': 48.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 93.7
    }
    s14 = create_sample(
        study_id=study4_id,
        stress_condition="Acid Hydrolysis (0.1N HCl)",
        time_point="30 min",
        initial_api=100.0,
        final_api=45.2,
        degradants=[
            {"name": "Sulfide", "percent": 25.2, "rrt": 0.55},
            {"name": "Sulfone", "percent": 12.8, "rrt": 0.72},
            {"name": "Impurity-O1", "percent": 6.5, "rrt": 0.88},
            {"name": "Unknown-O1", "percent": 4.0, "rrt": 1.15}
        ],
        theoretical_mass=100.0,
        recovered_mass=93.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study4_id, s14, result)
    
    # Base - stable
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 96.5,
        'total_degradants_percent': 2.8,
        'theoretical_mass': 100.0,
        'recovered_mass': 99.3
    }
    s15 = create_sample(
        study_id=study4_id,
        stress_condition="Base Hydrolysis (0.1N NaOH)",
        time_point="4 hours",
        initial_api=100.0,
        final_api=96.5,
        degradants=[
            {"name": "Impurity-O2", "percent": 1.8, "rrt": 0.92},
            {"name": "Impurity-O3", "percent": 1.0, "rrt": 1.28}
        ],
        theoretical_mass=100.0,
        recovered_mass=99.3
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study4_id, s15, result)
    
    # Oxidative - sensitive
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 58.5,
        'total_degradants_percent': 35.2,
        'theoretical_mass': 100.0,
        'recovered_mass': 93.7
    }
    s16 = create_sample(
        study_id=study4_id,
        stress_condition="Oxidative (3% H2O2)",
        time_point="1 hour",
        initial_api=100.0,
        final_api=58.5,
        degradants=[
            {"name": "Sulfone", "percent": 22.5, "rrt": 0.72},
            {"name": "N-Oxide", "percent": 8.2, "rrt": 0.85},
            {"name": "Unknown-O2", "percent": 4.5, "rrt": 1.05}
        ],
        theoretical_mass=100.0,
        recovered_mass=93.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study4_id, s16, result)
    
    # ==================== Study 5: Lisinopril ====================
    study5_id = create_study(
        name="Lisinopril Tablet Stability Study",
        api_name="Lisinopril Dihydrate",
        description="Stability indicating assay method validation study",
        analyst="Dr. Rachel Kim"
    )
    
    # All conditions with good mass balance
    conditions = [
        ("Acid Hydrolysis (0.5N HCl)", "4 hours", 88.5, 10.2, 98.7),
        ("Base Hydrolysis (0.5N NaOH)", "4 hours", 85.2, 13.5, 98.7),
        ("Oxidative (3% H2O2)", "24 hours", 90.2, 8.5, 98.7),
        ("Thermal (60°C)", "7 days", 95.5, 3.8, 99.3),
        ("Photolytic (ICH Q1B)", "1.2M lux·hr", 93.2, 5.8, 99.0),
        ("Humidity (75% RH)", "7 days", 97.2, 2.2, 99.4)
    ]
    
    for condition, time, final_api, total_deg, recovered in conditions:
        sample_data = {
            'initial_api_percent': 100.0,
            'final_api_percent': final_api,
            'total_degradants_percent': total_deg,
            'theoretical_mass': 100.0,
            'recovered_mass': recovered
        }
        s = create_sample(
            study_id=study5_id,
            stress_condition=condition,
            time_point=time,
            initial_api=100.0,
            final_api=final_api,
            degradants=[
                {"name": f"Deg-{condition[:4]}-1", "percent": total_deg * 0.6, "rrt": 0.75},
                {"name": f"Deg-{condition[:4]}-2", "percent": total_deg * 0.4, "rrt": 1.15}
            ],
            theoretical_mass=100.0,
            recovered_mass=recovered
        )
        result = engine.analyze_sample(sample_data)
        save_analysis_result(study5_id, s, result)
    
    # ==================== Study 6: Problematic Study ====================
    study6_id = create_study(
        name="Compound-X Development Study",
        api_name="Experimental Compound X",
        description="Early development forced degradation screening with known issues",
        analyst="Dr. Alex Turner"
    )
    
    # Sample with poor mass balance
    sample_data = {
        'initial_api_percent': 100.0,
        'final_api_percent': 55.2,
        'total_degradants_percent': 32.5,
        'theoretical_mass': 100.0,
        'recovered_mass': 87.7
    }
    s_bad = create_sample(
        study_id=study6_id,
        stress_condition="Acid Hydrolysis (1N HCl)",
        time_point="2 hours",
        initial_api=100.0,
        final_api=55.2,
        degradants=[
            {"name": "Major-Deg-1", "percent": 18.5, "rrt": 0.65},
            {"name": "Major-Deg-2", "percent": 8.2, "rrt": 0.88},
            {"name": "Minor-Deg-1", "percent": 3.5, "rrt": 1.12},
            {"name": "Unknown-X1", "percent": 2.3, "rrt": 1.45}
        ],
        theoretical_mass=100.0,
        recovered_mass=87.7
    )
    result = engine.analyze_sample(sample_data)
    save_analysis_result(study6_id, s_bad, result)
    
    print("✅ Database seeded successfully with 6 studies and multiple samples!")
    return {
        'studies_created': 6,
        'samples_created': 22,
        'analyses_created': 22
    }


if __name__ == "__main__":
    seed_database()
