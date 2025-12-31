"""
TrueMass Mass Balance Models
Core calculation engine for all mass balance evaluations
"""
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from enum import Enum

class ValidationStatus(Enum):
    PASS = "pass"
    WARNING = "warning"
    FAIL = "fail"

@dataclass
class MassBalanceThresholds:
    """Configurable thresholds for mass balance validation"""
    smb_pass: float = 98.0
    smb_warning: float = 95.0
    amb_pass: float = 98.0
    amb_warning: float = 95.0
    ambd_pass: float = 2.0
    ambd_warning: float = 5.0
    rmb_pass: float = 98.0
    rmb_warning: float = 95.0
    rmbd_pass: float = 2.0
    rmbd_warning: float = 5.0

DEFAULT_THRESHOLDS = MassBalanceThresholds()

class MassBalanceCalculator:
    """
    Core mass balance calculation engine implementing all 5 models:
    - SMB: Simple Mass Balance
    - AMB: Absolute Mass Balance
    - AMBD: Absolute Mass Balance Deficiency
    - RMB: Relative Mass Balance
    - RMBD: Relative Mass Balance Deficiency
    """
    
    def __init__(self, thresholds: MassBalanceThresholds = None):
        self.thresholds = thresholds or DEFAULT_THRESHOLDS
    
    def calculate_smb(self, final_api_percent: float, total_degradants_percent: float) -> float:
        """
        Simple Mass Balance (SMB)
        Formula: SMB = Final API% + Total Degradants%
        Represents the sum of all detected species
        """
        return round(final_api_percent + total_degradants_percent, 2)
    
    def calculate_amb(self, recovered_mass: float, theoretical_mass: float = 100.0) -> float:
        """
        Absolute Mass Balance (AMB)
        Formula: AMB = (Recovered Mass / Theoretical Mass) × 100
        Represents actual recovery percentage
        """
        if theoretical_mass == 0:
            return 0.0
        return round((recovered_mass / theoretical_mass) * 100, 2)
    
    def calculate_ambd(self, amb_value: float) -> float:
        """
        Absolute Mass Balance Deficiency (AMBD)
        Formula: AMBD = 100% - AMB%
        Represents missing mass quantification
        """
        return round(100.0 - amb_value, 2)
    
    def calculate_rmb(self, final_api_percent: float, initial_api_percent: float) -> float:
        """
        Relative Mass Balance (RMB)
        Formula: RMB = (Final API / Initial API) × 100
        Represents relative stability of API
        """
        if initial_api_percent == 0:
            return 0.0
        return round((final_api_percent / initial_api_percent) * 100, 2)
    
    def calculate_rmbd(self, rmb_value: float) -> float:
        """
        Relative Mass Balance Deficiency (RMBD)
        Formula: RMBD = 100% - RMB%
        Represents relative API loss
        """
        return round(100.0 - rmb_value, 2)
    
    def validate_value(self, value: float, pass_threshold: float, 
                       warning_threshold: float, is_deficiency: bool = False) -> ValidationStatus:
        """Validate a mass balance value against thresholds"""
        if is_deficiency:
            # For deficiency values, lower is better
            if value <= pass_threshold:
                return ValidationStatus.PASS
            elif value <= warning_threshold:
                return ValidationStatus.WARNING
            else:
                return ValidationStatus.FAIL
        else:
            # For recovery values, higher is better
            if value >= pass_threshold:
                return ValidationStatus.PASS
            elif value >= warning_threshold:
                return ValidationStatus.WARNING
            else:
                return ValidationStatus.FAIL
    
    def calculate_all(self, sample_data: Dict) -> Dict:
        """
        Calculate all mass balance models for a sample
        
        Args:
            sample_data: Dict containing:
                - initial_api_percent: Initial API percentage (default 100)
                - final_api_percent: Final API percentage after stress
                - total_degradants_percent: Sum of all detected degradants
                - theoretical_mass: Theoretical sample mass (default 100)
                - recovered_mass: Actual recovered mass
        
        Returns:
            Dict with all calculated values and validations
        """
        initial_api = sample_data.get('initial_api_percent', 100.0)
        final_api = sample_data.get('final_api_percent', 0.0)
        total_degradants = sample_data.get('total_degradants_percent', 0.0)
        theoretical_mass = sample_data.get('theoretical_mass', 100.0)
        recovered_mass = sample_data.get('recovered_mass', final_api + total_degradants)
        
        # Calculate all models
        smb = self.calculate_smb(final_api, total_degradants)
        amb = self.calculate_amb(recovered_mass, theoretical_mass)
        ambd = self.calculate_ambd(amb)
        rmb = self.calculate_rmb(final_api, initial_api)
        rmbd = self.calculate_rmbd(rmb)
        
        # Validate each model
        validations = {
            'smb': self.validate_value(smb, self.thresholds.smb_pass, self.thresholds.smb_warning).value,
            'amb': self.validate_value(amb, self.thresholds.amb_pass, self.thresholds.amb_warning).value,
            'ambd': self.validate_value(ambd, self.thresholds.ambd_pass, self.thresholds.ambd_warning, True).value,
            'rmb': self.validate_value(rmb, self.thresholds.rmb_pass, self.thresholds.rmb_warning).value,
            'rmbd': self.validate_value(rmbd, self.thresholds.rmbd_pass, self.thresholds.rmbd_warning, True).value,
        }
        
        return {
            'smb': smb,
            'amb': amb,
            'ambd': ambd,
            'rmb': rmb,
            'rmbd': rmbd,
            'validation': validations,
            'input_data': {
                'initial_api_percent': initial_api,
                'final_api_percent': final_api,
                'total_degradants_percent': total_degradants,
                'theoretical_mass': theoretical_mass,
                'recovered_mass': recovered_mass
            }
        }


class InterpretationEngine:
    """
    Rule-based interpretation engine for mass balance results
    Generates insights, scores, and actionable recommendations
    """
    
    def __init__(self, calculator: MassBalanceCalculator = None):
        self.calculator = calculator or MassBalanceCalculator()
    
    def calculate_overall_score(self, results: Dict) -> float:
        """
        Calculate an overall method performance score (0-100)
        Weighted combination of all mass balance models
        """
        weights = {
            'smb': 0.25,
            'amb': 0.25,
            'ambd': 0.15,
            'rmb': 0.20,
            'rmbd': 0.15
        }
        
        # Normalize values to 0-100 scale
        scores = {
            'smb': min(results['smb'], 100),
            'amb': min(results['amb'], 100),
            'ambd': max(0, 100 - results['ambd'] * 10),  # Convert deficiency to score
            'rmb': min(results['rmb'], 100),
            'rmbd': max(0, 100 - results['rmbd'] * 10)   # Convert deficiency to score
        }
        
        total_score = sum(scores[k] * weights[k] for k in weights)
        return round(total_score, 1)
    
    def determine_status(self, validations: Dict) -> str:
        """Determine overall status from individual validations"""
        statuses = list(validations.values())
        if 'fail' in statuses:
            return 'fail'
        elif 'warning' in statuses:
            return 'warning'
        else:
            return 'pass'
    
    def generate_recommendations(self, results: Dict, sample_data: Dict = None) -> List[Dict]:
        """
        Generate actionable recommendations based on analysis results
        """
        recommendations = []
        validations = results.get('validation', {})
        
        # SMB-based recommendations
        if results['smb'] < 95:
            recommendations.append({
                'priority': 'high',
                'category': 'Method Sensitivity',
                'issue': f'Low Simple Mass Balance ({results["smb"]}%)',
                'recommendation': 'Review detection limits and consider lowering LOQ for degradant peaks.',
                'impact': 'Undetected degradants may be present'
            })
        
        # AMB-based recommendations
        if validations.get('amb') == 'fail':
            recommendations.append({
                'priority': 'critical',
                'category': 'Recovery Issue',
                'issue': f'Poor Absolute Mass Balance ({results["amb"]}%)',
                'recommendation': 'Investigate sample preparation losses, extraction efficiency, or volatile degradants.',
                'impact': 'Significant mass not accounted for'
            })
        elif validations.get('amb') == 'warning':
            recommendations.append({
                'priority': 'medium',
                'category': 'Recovery Concern',
                'issue': f'Suboptimal Absolute Mass Balance ({results["amb"]}%)',
                'recommendation': 'Validate extraction procedures and check for non-eluting species.',
                'impact': 'Minor mass loss detected'
            })
        
        # AMBD-based recommendations
        if results['ambd'] > 5:
            recommendations.append({
                'priority': 'high',
                'category': 'Mass Deficiency',
                'issue': f'High Absolute Mass Balance Deficiency ({results["ambd"]}%)',
                'recommendation': 'Consider LC-MS analysis to detect non-UV active degradants or use orthogonal detection.',
                'impact': 'Hidden degradation pathways possible'
            })
        
        # RMB-based recommendations
        if results['rmb'] < 80:
            recommendations.append({
                'priority': 'high',
                'category': 'API Degradation',
                'issue': f'Significant API Loss ({100 - results["rmb"]:.1f}%)',
                'recommendation': 'Confirm degradation pathway and ensure all major degradants are being detected.',
                'impact': 'High degradation rate observed'
            })
        
        # RMBD-based recommendations
        if validations.get('rmbd') == 'fail' and validations.get('smb') == 'pass':
            recommendations.append({
                'priority': 'medium',
                'category': 'Detection Gap',
                'issue': 'Discrepancy between API loss and detected degradants',
                'recommendation': 'The API loss is not fully accounted for by detected degradants. Investigate secondary degradation or matrix effects.',
                'impact': 'Potential method specificity issue'
            })
        
        # Comparative insight
        if results['smb'] > 100:
            recommendations.append({
                'priority': 'low',
                'category': 'Method Accuracy',
                'issue': f'SMB exceeds 100% ({results["smb"]}%)',
                'recommendation': 'Review calibration and check for co-elution or matrix interference.',
                'impact': 'Accuracy verification needed'
            })
        
        # Positive feedback
        if not recommendations:
            recommendations.append({
                'priority': 'info',
                'category': 'Method Performance',
                'issue': 'All mass balance criteria met',
                'recommendation': 'Method demonstrates good mass balance characteristics. Proceed with validation.',
                'impact': 'Positive indicator for regulatory submission'
            })
        
        return recommendations
    
    def analyze_sample(self, sample_data: Dict) -> Dict:
        """
        Perform complete analysis on a sample
        Returns all calculations, validations, score, and recommendations
        """
        # Calculate all mass balance values
        results = self.calculator.calculate_all(sample_data)
        
        # Calculate overall score
        overall_score = self.calculate_overall_score(results)
        
        # Determine status
        status = self.determine_status(results['validation'])
        
        # Generate recommendations
        recommendations = self.generate_recommendations(results, sample_data)
        
        return {
            **results,
            'overall_score': overall_score,
            'status': status,
            'recommendations': recommendations
        }
    
    def analyze_study(self, samples: List[Dict]) -> Dict:
        """
        Analyze all samples in a study and provide aggregated insights
        """
        if not samples:
            return {'error': 'No samples provided'}
        
        sample_results = []
        for sample in samples:
            result = self.analyze_sample(sample)
            result['stress_condition'] = sample.get('stress_condition', 'Unknown')
            result['time_point'] = sample.get('time_point', 'N/A')
            sample_results.append(result)
        
        # Aggregate statistics
        scores = [r['overall_score'] for r in sample_results]
        statuses = [r['status'] for r in sample_results]
        
        aggregated = {
            'total_samples': len(samples),
            'average_score': round(sum(scores) / len(scores), 1),
            'min_score': min(scores),
            'max_score': max(scores),
            'pass_count': statuses.count('pass'),
            'warning_count': statuses.count('warning'),
            'fail_count': statuses.count('fail'),
            'overall_status': 'fail' if 'fail' in statuses else ('warning' if 'warning' in statuses else 'pass'),
            'sample_results': sample_results
        }
        
        # Add study-level recommendations
        if aggregated['fail_count'] > 0:
            aggregated['study_recommendation'] = 'Method requires improvement. Address critical issues before proceeding with validation.'
        elif aggregated['warning_count'] > len(samples) / 2:
            aggregated['study_recommendation'] = 'Method shows inconsistent performance. Consider optimization before regulatory submission.'
        elif aggregated['average_score'] >= 90:
            aggregated['study_recommendation'] = 'Method demonstrates excellent mass balance characteristics. Suitable for regulatory submission.'
        else:
            aggregated['study_recommendation'] = 'Method performance is acceptable but could benefit from optimization.'
        
        return aggregated


class ComparativeAnalyzer:
    """
    Comparative analysis across different stress conditions
    """
    
    @staticmethod
    def compare_conditions(results_by_condition: Dict[str, Dict]) -> Dict:
        """
        Compare mass balance results across different stress conditions
        """
        comparison = {
            'conditions': [],
            'best_performing': None,
            'worst_performing': None,
            'areas_of_concern': []
        }
        
        for condition, result in results_by_condition.items():
            comparison['conditions'].append({
                'name': condition,
                'score': result['overall_score'],
                'status': result['status'],
                'smb': result['smb'],
                'amb': result['amb']
            })
        
        if comparison['conditions']:
            sorted_by_score = sorted(comparison['conditions'], key=lambda x: x['score'], reverse=True)
            comparison['best_performing'] = sorted_by_score[0]['name']
            comparison['worst_performing'] = sorted_by_score[-1]['name']
            
            # Identify areas of concern
            for cond in comparison['conditions']:
                if cond['status'] == 'fail':
                    comparison['areas_of_concern'].append({
                        'condition': cond['name'],
                        'reason': f'Failed mass balance criteria (Score: {cond["score"]})'
                    })
        
        return comparison
