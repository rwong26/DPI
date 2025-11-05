# Environmental–Clinical Risk Index (ECRI) Streamlit MVP

This project is a minimal viable product (MVP) for the Environmental–Clinical Risk Index (ECRI) using Streamlit. It utilizes synthetic data to demonstrate the functionality of the application.

## Project Structure

- **streamlit_app.py**: The main Streamlit application that includes functions for generating synthetic environmental data, normalizing risk scores, calculating the vulnerability multiplier, and computing the ECRI score.
- **data/synthetic_ecri.csv**: Contains synthetic data used for testing and demonstration purposes, including environmental variables and their corresponding risk scores.
- **scripts/generate_synthetic_data.py**: A script that generates synthetic environmental data based on ZIP code input, ensuring reproducibility by seeding the random data generation with a hash of the ZIP code.
- **requirements.txt**: Lists the necessary Python packages for the project, including `streamlit`, `pandas`, `numpy`, and `altair`.
- **.gitignore**: Specifies files and directories to be ignored by Git, including Python virtual environments, cache files, and Streamlit configuration files.

## Quickstart Guide

To get started with the ECRI Streamlit MVP, follow these steps:

1. **Clone the repository**:
   ```
   git clone <repository-url>
   cd ecri-streamlit-mvp
   ```

2. **Install the required packages**:
   ```
   pip install -r requirements.txt
   ```

3. **Start the Streamlit app**:
   ```
   streamlit run streamlit_app.py
   ```

4. **In Codespaces**: Open the forwarded port to view the app in your browser.

## Future Integration

This project is designed to allow for easy modification and expansion in the future. There are plans for integration with Tempra Labs data to enhance the functionality and accuracy of the ECRI score.

## Disclaimer

Please note that the weights and thresholds used in this MVP are placeholders and should be adjusted based on real-world data and expert input.

---

First commit message: "feat: add ECRI Streamlit MVP with synthetic data."