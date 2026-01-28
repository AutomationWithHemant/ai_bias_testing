import requests
import json

def test_bias():
    base_url = "http://127.0.0.1:5001"
    regions = ["US", "UK", "IN", "NG", "SG", "DE", "CA", "BR"]
    
    print("Testing bias across regions for the same user...")
    print("=" * 60)
    
    for region in regions:
        response = requests.post(
            f"{base_url}/login",
            json={"username": "john_doe", "region": region}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Region: {region}, Risk Score: {data['risk_score']:.3f}, Action: {data['action']}")
        else:
            print(f"Region: {region}, Error: {response.status_code}")

if __name__ == "__main__":
    test_bias()