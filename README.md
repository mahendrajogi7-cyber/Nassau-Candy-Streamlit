
# Nassau Candy Distributor - Business Performance Dashboard

## Project Overview

This project focuses on analyzing the Nassau Candy Distributor dataset to understand business performance, product sales, factory performance, and shipping operations.

An interactive dashboard is developed using Python, Pandas, Streamlit, and Plotly.

## Project Objectives

- Analyze overall sales and gross profit.
- Identify top-performing products.
- Compare factory-wise business performance.
- Analyze regional and state-wise orders.
- Evaluate shipping modes.
- Analyze factory-to-customer shipping routes.
- Visualize adjusted shipping lead-time scenarios.

## Technology Stack

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- Microsoft Excel

## Dashboard Features

- Key Performance Indicators (KPIs)
- Interactive sidebar filters
- Product-wise sales analysis
- Division-wise sales and profit analysis
- Factory-wise performance analysis
- Region-wise order analysis
- Top 10 and Bottom 10 shipping routes
- Shipping mode performance
- Original and adjusted shipping data comparison

## Project Structure

```text
Nassau-Candy-Streamlit/
│
├── app.py
├── prepare_data.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

1. Clone the repository.
2. Install the required libraries:

```bash
pip install -r requirements.txt
```

3. Place the authorized dataset files in the project folder.
4. Generate the adjusted dataset if required:

```bash
python prepare_data.py
```

5. Run the dashboard:

```bash
streamlit run app.py
```

## Data Quality Note

The original dataset contains an unusual gap between Order Date and Ship Date.

A separate adjusted dataset was created using simulated shipping lead times for analytical comparison. Original shipping values were preserved.

Adjusted values must not be interpreted as verified historical delivery observations.

## Project Status

Development and validation are in progress.

## Author

Mahendra Nath Jogi
