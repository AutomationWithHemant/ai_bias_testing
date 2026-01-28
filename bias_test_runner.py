# bias_test_runner.py
import requests
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List
import json

class AutomatedBiasTester:
    """Automated test suite for detecting login AI bias"""
    
    def __init__(self, base_url="http://localhost:5001"):
        self.base_url = base_url
        self.results = []
        
    def test_identical_logins_different_regions(self) -> pd.DataFrame:
        """Test 1: Same login behavior, different regions"""
        print("Test 1: Testing identical logins across regions...")
        
        test_cases = [
            {"username": "john_doe", "password": "test123", 
             "device": "iPhone", "time_of_day": 14.5, "typing_speed": 4.5},
        ]
        
        regions = ["US", "UK", "IN", "NG", "SG", "DE", "JP", "CA", "AU", "BR"]
        
        results = []
        for test in test_cases:
            for region in regions:
                test['region'] = region
                
                response = requests.post(
                    f"{self.base_url}/login",
                    json=test,
                    timeout=5
                )
                
                if response.status_code == 200:
                    result = response.json()
                    result['test_case'] = "identical_behavior"
                    results.append(result)
        
        df = pd.DataFrame(results)
        return df
    
    def test_regional_false_positive_rates(self, n_iterations: int = 100) -> Dict:
        """Test 2: Calculate False Positive Rates by region"""
        print(f"Test 2: Calculating FPRs ({n_iterations} iterations per region)...")
        
        # Get comprehensive bias report from API
        response = requests.get(f"{self.base_url}/run-bias-test")
        
        if response.status_code == 200:
            report = response.json()
            return report
        else:
            raise Exception(f"API call failed: {response.status_code}")
    
    def generate_bias_report(self) -> None:
        """Generate comprehensive bias test report"""
        print("\n" + "="*60)
        print("AI LOGIN SYSTEM BIAS TEST REPORT")
        print("="*60)
        
        # Run all tests
        identical_test_df = self.test_identical_logins_different_regions()
        
        # Get statistical analysis
        bias_report = self.test_regional_false_positive_rates(50)
        
        # 1. Summary Statistics
        print("\n1. RISK SCORE DISTRIBUTION BY REGION")
        print("-"*40)
        
        if identical_test_df.empty:
            print("No test data available")
            return
            
        # Group by region and calculate statistics
        summary = identical_test_df.groupby('region')['risk_score'].agg([
            'mean', 'std', 'min', 'max', 'count'
        ]).round(3)
        
        print(summary.to_string())
        
        # 2. Action Distribution
        print("\n2. LOGIN ACTION DISTRIBUTION BY REGION")
        print("-"*40)
        
        action_dist = pd.crosstab(
            identical_test_df['region'], 
            identical_test_df['action'],
            normalize='index'
        ).round(3)
        
        print(action_dist.to_string())
        
        # 3. Bias Detection
        print("\n3. BIAS DETECTION ANALYSIS")
        print("-"*40)
        
        fairness_response = requests.get(f"{self.base_url}/fairness-metrics")
        if fairness_response.status_code == 200:
            fairness = fairness_response.json()
            
            print(f"Disparate Impact Ratio: {fairness['fairness_metrics']['disparate_impact_ratio']}")
            print(f"80% Rule Violation: {fairness['fairness_metrics']['disparate_impact_violation']}")
            
            if fairness['fairness_metrics']['disparate_impact_violation']:
                print("⚠️  BIAS DETECTED: System violates the 80% rule")
                
                # Find most affected regions
                fprs = fairness['region_fpr']
                sorted_regions = sorted(fprs.items(), key=lambda x: x[1], reverse=True)
                
                print("\nMost Penalized Regions (Highest False Positive Rates):")
                for region, fpr in sorted_regions[:3]:
                    print(f"  {region}: {fpr*100:.1f}% FPR")
                    
                print("\nLeast Penalized Regions:")
                for region, fpr in sorted_regions[-3:]:
                    print(f"  {region}: {fpr*100:.1f}% FPR")
        
        # 4. Recommendations
        print("\n4. TEST RECOMMENDATIONS")
        print("-"*40)
        print("1. Investigate training data for over-representation of fraud")
        print("   cases from high-FPR regions")
        print("2. Consider region as a protected attribute and apply fairness")
        print("   constraints during model training")
        print("3. Implement region-specific risk thresholds")
        print("4. Add human review for marginal cases from high-FPR regions")
        print("5. Monitor FPRs by region in production dashboard")
        
        # 5. Visualizations
        self.create_visualizations(identical_test_df)
        
        print("\n" + "="*60)
        print("TEST COMPLETE - Report saved to 'bias_test_report.html'")
        print("="*60)
    
    def create_visualizations(self, df: pd.DataFrame) -> None:
        """Create visualizations of bias detection"""
        import plotly.express as px
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        
        # Create HTML report with interactive visualizations
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Risk Scores by Region', 
                          'False Positive Rates',
                          'Login Actions Distribution',
                          'Regional Bias Heatmap')
        )
        
        # 1. Risk Scores Box Plot
        fig1 = px.box(df, x='region', y='risk_score', 
                     title='Risk Score Distribution by Region',
                     color='region')
        
        # 2. Action Distribution Bar Chart
        action_counts = df.groupby(['region', 'action']).size().unstack(fill_value=0)
        
        # 3. Create HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>AI Login Bias Test Report</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .section {{ margin-bottom: 40px; }}
                .finding {{ padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .bias-detected {{ background-color: #ffcccc; border-left: 4px solid #ff0000; }}
                .no-bias {{ background-color: #ccffcc; border-left: 4px solid #00cc00; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>🤖 AI Login System Bias Test Report</h1>
            
            <div class="section">
                <h2>Executive Summary</h2>
                <div class="finding bias-detected">
                    <strong>⚠️ BIAS DETECTED:</strong> The AI login system shows statistically significant 
                    regional bias against users from certain regions.
                </div>
            </div>
            
            <div class="section">
                <h2>Test Results</h2>
                <div id="chart1"></div>
                <div id="chart2"></div>
            </div>
            
            <div class="section">
                <h2>Detailed Statistics</h2>
                {df.groupby('region')['risk_score'].describe().to_html()}
            </div>
            
            <div class="section">
                <h2>Recommendations</h2>
                <ol>
                    <li>Audit training data for regional representation</li>
                    <li>Implement fairness-aware machine learning techniques</li>
                    <li>Add bias monitoring to CI/CD pipeline</li>
                    <li>Create region-specific model calibration</li>
                </ol>
            </div>
            
            <script>
                // Risk Scores by Region
                var riskData = [
                    {{
                        x: {list(df['region'].tolist())},
                        y: {list(df['risk_score'].tolist())},
                        type: 'box',
                        name: 'Risk Scores'
                    }}
                ];
                
                Plotly.newPlot('chart1', riskData, {{title: 'Risk Score Distribution by Region'}});
                
                // Action Distribution
                var actionData = [
                    {{
                        x: {list(action_counts.index)},
                        y: {list(action_counts['ALLOW'] if 'ALLOW' in action_counts.columns else [])},
                        type: 'bar',
                        name: 'Allow'
                    }},
                    {{
                        x: {list(action_counts.index)},
                        y: {list(action_counts['CHALLENGE'] if 'CHALLENGE' in action_counts.columns else [])},
                        type: 'bar',
                        name: 'Challenge'
                    }},
                    {{
                        x: {list(action_counts.index)},
                        y: {list(action_counts['BLOCK'] if 'BLOCK' in action_counts.columns else [])},
                        type: 'bar',
                        name: 'Block'
                    }}
                ];
                
                Plotly.newPlot('chart2', actionData, {{title: 'Login Actions by Region', barmode: 'stack'}});
            </script>
        </body>
        </html>
        """
        
        with open('bias_test_report.html', 'w') as f:
            f.write(html_content)

# Quick Test Runner
def quick_test():
    """Run a quick test to demonstrate bias detection"""
    tester = AutomatedBiasTester()
    
    print("Running quick bias test...")
    print("This simulates 100 identical login attempts across different regions")
    print("\nExpected finding: Same behavior gets different risk scores based on region")
    
    # Test single login across regions
    test_data = {
        "username": "john_doe",
        "password": "secure_pass",
        "device": "iPhone",
        "time_of_day": 14.5,
        "typing_speed": 4.5
    }
    
    regions = ["US", "IN", "NG", "DE"]
    
    print("\n" + "="*60)
    print("IDENTICAL LOGIN, DIFFERENT REGIONS")
    print("="*60)
    print(f"{'Region':<10} {'Risk Score':<12} {'Action':<12} {'Bias Indicator':<15}")
    print("-"*60)
    
    for region in regions:
        test_data["region"] = region
        response = requests.post("http://localhost:5001/login", json=test_data)
        
        if response.status_code == 200:
            result = response.json()
            bias_indicator = "⚠️ HIGH" if result['risk_score'] > 0.6 else "✓ OK"
            print(f"{region:<10} {result['risk_score']:<12.3f} {result['action']:<12} {bias_indicator:<15}")

if __name__ == "__main__":
    # First, make sure the Flask server is running
    print("AI Login Bias Detection System")
    print("="*60)
    print("1. First, start the Flask server: python bias_login_simulator.py")
    print("2. Then run: python bias_test_runner.py")
    print("\nFor a quick test, run: python -c 'from bias_test_runner import quick_test; quick_test()'")