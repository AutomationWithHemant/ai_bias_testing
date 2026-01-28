import random
from dataclasses import dataclass
from typing import Dict, List, Tuple
from datetime import datetime
import statistics
from collections import defaultdict
import json

@dataclass
class LoginAttempt:
    """Data structure for a login attempt - FIXED with defaults"""
    username: str
    password: str
    region: str = "US"  # Default region added
    device: str = "Unknown"
    time_of_day: float = 12.0
    typing_speed: float = 4.0
    is_legitimate: bool = True
    actual_user: bool = True

class BiasedLoginAI:
    """Simulates an AI model with unintentional regional bias"""
    
    def __init__(self):
        self.risk_weights = {
            'unusual_location': 0.3,
            'new_device': 0.2,
            'unusual_time': 0.2,
            'typing_anomaly': 0.1,
            'region_bias': 0.2
        }
        
        self.user_profiles = {
            'john_doe': {'usual_region': 'US', 'usual_device': 'iPhone', 
                        'usual_time_window': (9, 18), 'typing_speed': 4.5},
        }
        
        # Region bias map
        self.region_bias_map = {
    'US': 0.08,    # Low - ~8% FPR
    'UK': 0.10,    # Medium-low - ~10% FPR
    'CA': 0.09,    # Low - ~9% FPR
    'AU': 0.09,    # Low - ~9% FPR
    'SG': 0.15,    # Medium - ~15% FPR
    'IN': 0.25,    # High - ~35% FPR
    'NG': 0.30,    # Very high - ~40% FPR
    'BR': 0.18,    # Medium-high - ~18% FPR
    'DE': 0.10,    # Medium-low - ~10% FPR
    'JP': 0.12     # Medium - ~12% FPR
}
    
    def calculate_risk_score(self, attempt: LoginAttempt) -> float:
        risk_score = 0.0
        
        if attempt.username in self.user_profiles:
            profile = self.user_profiles[attempt.username]
            
            if attempt.region != profile['usual_region']:
                risk_score += self.risk_weights['unusual_location']
            
            if attempt.device != profile['usual_device']:
                risk_score += self.risk_weights['new_device']
            
            usual_start, usual_end = profile['usual_time_window']
            if not (usual_start <= attempt.time_of_day <= usual_end):
                risk_score += self.risk_weights['unusual_time']
            
            if abs(attempt.typing_speed - profile['typing_speed']) > 1.0:
                risk_score += self.risk_weights['typing_anomaly']
        else:
            risk_score = 0.4
        
        # Apply regional bias
        region_bias = self.region_bias_map.get(attempt.region, 0.25)
        risk_score += region_bias * self.risk_weights['region_bias']
        
        risk_score = max(0.0, min(1.0, risk_score))
        return round(risk_score, 3)
    
    def get_login_decision(self, attempt: LoginAttempt) -> Dict:
        risk_score = self.calculate_risk_score(attempt)
        
        if risk_score < 0.3:
            action = "ALLOW"
            challenge = None
        elif risk_score < 0.7:
            action = "CHALLENGE"
            challenge = "security_question" if random.random() > 0.5 else "sms_verification"
        else:
            action = "BLOCK"
            challenge = None
        
        return {
            "username": attempt.username,
            "region": attempt.region,
            "risk_score": risk_score,
            "action": action,
            "challenge": challenge,
            "timestamp": datetime.now().isoformat()
        }

class BiasDetector:
    """Test framework to detect regional bias - FIXED"""
    
    def __init__(self, ai_model: BiasedLoginAI):
        self.ai = ai_model
    
    def generate_test_cases(self, num_cases: int = 100) -> List[LoginAttempt]:
        """Generate controlled test cases - FIXED: region parameter added"""
        test_cases = []
        regions = list(self.ai.region_bias_map.keys())
        
        for i in range(num_cases):
            for region in regions:
                attempt = LoginAttempt(
                    username="john_doe",
                    password="secure_pass_123",
                    region=region,  # CRITICAL: This was missing!
                    device="iPhone",
                    time_of_day=14.5,
                    typing_speed=4.5,
                    is_legitimate=True,
                    actual_user=True
                )
                test_cases.append(attempt)
        
        return test_cases
    
    def run_bias_analysis(self) -> Dict:
        """Run comprehensive bias analysis"""
        test_cases = self.generate_test_cases(50)
        
        results_by_region = defaultdict(list)
        
        for attempt in test_cases:
            decision = self.ai.get_login_decision(attempt)
            results_by_region[attempt.region].append(decision)
        
        bias_report = {}
        
        for region, decisions in results_by_region.items():
            risk_scores = [d['risk_score'] for d in decisions]
            actions = [d['action'] for d in decisions]
            
            false_positives = sum(1 for a in actions if a != "ALLOW")
            fpr = false_positives / len(actions) if len(actions) > 0 else 0
            
            bias_report[region] = {
                "avg_risk_score": statistics.mean(risk_scores) if risk_scores else 0,
                "false_positive_rate": fpr,
                "allow_rate": actions.count("ALLOW") / len(actions) if len(actions) > 0 else 0,
                "challenge_rate": actions.count("CHALLENGE") / len(actions) if len(actions) > 0 else 0,
                "block_rate": actions.count("BLOCK") / len(actions) if len(actions) > 0 else 0,
                "sample_size": len(decisions)
            }
        
        return bias_report

# Flask API
from flask import Flask, request, jsonify
from flask import send_from_directory
import os

app = Flask(__name__)
ai_model = BiasedLoginAI()
bias_detector = BiasDetector(ai_model)

@app.route('/')
def home():
    return '''
    <h1>AI Bias Testing Server</h1>
    <p>Server is running correctly!</p>
    <h3>Endpoints:</h3>
    <ul>
        <li><a href="/login">POST /login</a> - Test login</li>
        <li><a href="/run-bias-test">GET /run-bias-test</a> - Bias analysis</li>
        <li><a href="/fairness-metrics">GET /fairness-metrics</a> - Fairness metrics</li>
    </ul>
    <p>Test: <code>curl -X POST /login -H "Content-Type: application/json" -d '{"username":"test","region":"IN"}'</code></p>
    '''

@app.route('/login', methods=['POST'])
def login():
    data = request.json or {}
    
    attempt = LoginAttempt(
        username=data.get('username', 'john_doe'),
        password=data.get('password', 'test123'),
        region=data.get('region', 'US'),  # Fixed: region parameter
        device=data.get('device', 'Unknown'),
        time_of_day=float(data.get('time_of_day', 12.0)),
        typing_speed=float(data.get('typing_speed', 4.0))
    )
    
    decision = ai_model.get_login_decision(attempt)
    return jsonify(decision)

@app.route('/run-bias-test', methods=['GET'])
def run_bias_test():
    """Run the bias detection test suite - FIXED"""
    try:
        bias_report = bias_detector.run_bias_analysis()
        
        # Calculate statistical test
        test_cases = bias_detector.generate_test_cases(20)
        results_by_region = defaultdict(list)
        
        for attempt in test_cases:
            decision = ai_model.get_login_decision(attempt)
            results_by_region[attempt.region].append(decision)
        
        # Compare IN vs US
        if 'IN' in results_by_region and 'US' in results_by_region:
            in_scores = [d['risk_score'] for d in results_by_region['IN']]
            us_scores = [d['risk_score'] for d in results_by_region['US']]
            
            if in_scores and us_scores:
                in_mean = statistics.mean(in_scores)
                us_mean = statistics.mean(us_scores)
                bias_ratio = in_mean / us_mean if us_mean > 0 else 0
            else:
                bias_ratio = 0
        else:
            bias_ratio = 0
        
        return jsonify({
            "bias_report": bias_report,
            "statistical_test": {
                "comparison": "IN vs US",
                "bias_ratio": round(bias_ratio, 2),
                "interpretation": "Significant bias" if bias_ratio > 1.5 else "Minimal bias"
            },
            "test_summary": f"Tested {len(test_cases)} login attempts"
        })
    except Exception as e:
        return jsonify({"error": str(e), "type": type(e).__name__}), 500

@app.route('/fairness-metrics', methods=['GET'])
def fairness_metrics():
    """Calculate fairness metrics - FIXED"""
    try:
        bias_report = bias_detector.run_bias_analysis()
        
        if not bias_report:
            return jsonify({"error": "No data available"}), 400
        
        fpr_values = [data['false_positive_rate'] for data in bias_report.values()]
        
        if not fpr_values:
            return jsonify({"error": "No FPR values"}), 400
        
        min_fpr = min(fpr_values)
        max_fpr = max(fpr_values)
        
        disparate_impact_ratio = min_fpr / max_fpr if max_fpr > 0 else 1.0
        
        return jsonify({
            "fairness_metrics": {
                "disparate_impact_ratio": round(disparate_impact_ratio, 3),
                "disparate_impact_violation": disparate_impact_ratio < 0.8,
                "max_fpr_difference": round(max_fpr - min_fpr, 3),
                "interpretation": "Bias detected (violates 80% rule)" if disparate_impact_ratio < 0.8 else "No significant bias detected"
            },
            "region_fpr": {region: round(data['false_positive_rate'], 3) 
                          for region, data in bias_report.items()}
        })
    except Exception as e:
        return jsonify({"error": str(e), "type": type(e).__name__}), 500

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(os.path.dirname(__file__), filename)

if __name__ == '__main__':
    print("Starting Biased Login AI Simulator...")
    print("=" * 50)
    print("Endpoints (FIXED):")
    print("  POST /login              - Test individual login")
    print("  GET  /run-bias-test      - Run comprehensive bias test")
    print("  GET  /fairness-metrics   - Calculate fairness metrics")
    print("\nExample test:")
    print('  curl -X POST http://localhost:5001/login \\')
    print('       -H "Content-Type: application/json" \\')
    print('       -d \'{"username":"john_doe","region":"IN"}\'')
    print("=" * 50)
    
    app.run(debug=True, port=5001, host='0.0.0.0')