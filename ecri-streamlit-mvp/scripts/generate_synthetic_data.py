import pandas as pd
import numpy as np
import hashlib

def generate_synthetic_data(zip_code, num_samples=100):
    # Seed random number generator for reproducibility
    seed = int(hashlib.sha256(zip_code.encode()).hexdigest(), 16) % (10 ** 8)
    np.random.seed(seed)

    # Generate synthetic environmental data
    data = {
        'ZIP Code': [zip_code] * num_samples,
        'Air Quality Index': np.random.uniform(0, 100, num_samples),
        'Water Quality Score': np.random.uniform(0, 100, num_samples),
        'Soil Contamination Level': np.random.uniform(0, 100, num_samples),
        'Risk Score': np.random.uniform(0, 1, num_samples)
    }

    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    zip_code = input("Enter ZIP code for synthetic data generation: ")
    synthetic_data = generate_synthetic_data(zip_code)
    synthetic_data.to_csv(f'../data/synthetic_ecri.csv', index=False)
    print("Synthetic data generated and saved to data/synthetic_ecri.csv")