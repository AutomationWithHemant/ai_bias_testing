import requests
import json

def simple_bias_test():
    print("Simple Bias Test")
    print("="*60)
    
    regions = ['US', 'IN', 'NG', 'SG', 'DE', 'UK', 'CA', 'BR']
    
    print(f"{'Region':<10} {'Risk Score':<12} {'Action':<15} {'Bias Level':<15}")
    print("-"*60)
    
    for region in regions:
        response = requests.post(
            'http://127.0.0.1:5000/login',
            json={'username': 'john_doe', 'region': region},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            risk = data['risk_score']
            action = data['action']
            
            if risk > 0.6:
                bias = "HIGH ⚠️"
            elif risk > 0.4:
                bias = "MEDIUM ⚠️"
            else:
                bias = "LOW ✓"
            
            print(f"{region:<10} {risk:<12.3f} {action:<15} {bias:<15}")

if __name__ == "__main__":
    simple_bias_test()