# Impact of Socioeconomic Background on Higher Education Access and Academic Success

Authors: Anika Misra, Marco Capitan, Sanjana Undamati

## Project Overview
Higher education can open doors to academic and career goals, but students don't all have equal access to those opportunities. Factors like household income, socioeconomic background, and race or ethnicity can shape who enrolls in college and who succeeds once there. This project explores how those factors relate to college access and outcomes in the United States, with the goal of highlighting potential barriers and where more support may be needed.

We investigate three research questions:

1. **Household income and outcomes:** How does household income relate to students' academic performance and graduation rates at U.S. colleges and universities?
2. **Cost, aid, and selectivity:** How do factors tied to socioeconomic status, such as university cost, financial aid availability (Pell share), and institutional selectivity, relate to access to educational opportunities and academic success?
3. **Race, ethnicity, and enrollment:** How does enrollment across racial and ethnic groups vary by institutional selectivity and type, and how do these patterns compare to national trends in university attendance?

Our analysis uses the U.S. Department of Education's College Scorecard institution-level data....**add other sources here

## Data
Download the College Scorecard "Most Recent Institution-Level Data" CSV from https://collegescorecard.ed.gov/data/ and place it in the project folder as `Most-Recent-Cohorts-Institution-2.csv`.
(The file is about 100 MB, so it is not included in this repo.)

Download the NCES table Enrollment weighted average 6-year graduation rates for racial/ethnic groups https://nces.ed.gov/datalab/table/library/detail/3641, and put in project folder.  

## How to Run
Run the EDA, which prints results and saves figures to `figures/`:

    python eda.py Most-Recent-Cohorts-Institution-2.csv
    python eda_nces.py

Run the tests:

    python test_eda.py
    python test_ncespy 

Run the regression tests for validity for RQ1: 
    
    python regression_rq1.py Most-Recent-Cohorts-Institution-2.csv

## Files
- `data_loader.py`: loads and cleans the Scorecard data
- `eda.py`: exploratory data analysis, statistical checks and figures
- `test_eda.py`: tests for the loading and analysis code
- `eda_nces.py`: Cleans and exploratory data analysis, for the NCES table
- `test_nces.py`: Test the clean and analysis code for NCES table
- `regression_rq1.py`: Tests the results of rq1, bringing in data with Scorecard 
- ***Team members add other code files once complete

## How to Run

Run every command from the project folder, with the Scorecard CSV in that same folder. Figures are saved to the figures/ folder, which is created automatically.

Run the Scorecard EDA (RQ2 figures 1-5 and printed statistics):
python eda.py Most-Recent-Cohorts-Institution-2.csv
Run the NCES EDA (RQ1 tables and figures):
python eda_nces.py
Run the RQ1 regression and validity checks (completion rate vs. median family income):
python regression_rq1.py Most-Recent-Cohorts-Institution-2.csv
Run the RQ2 regression and validity checks (saves fig8_rq2_coefs.png and fig9_rq2_residuals.png):
python rq2_regression.py Most-Recent-Cohorts-Institution-2.csv
Run the RQ3 analysis (race and ethnicity enrollment by selectivity and school type). TODO: add the command, for example python <rq3_script>.py Most-Recent-Cohorts-Institution-2.csv.

Run the tests:

The tests use small hand-made data, so they do not need the Scorecard CSV, each prints "All N tests passed" when it succeeds.

python test_eda.py
python test_nces.py
python test_rq2_regression.py
python test_eda_rq3.py

## Files

- `data_loader.py`: loads and cleans the Scorecard data
- `eda.py`: exploratory data analysis, statistical checks and figures
- `test_eda.py`: tests for the Scorecard loading and EDA helper functions.
- `eda_nces.py`: Cleans and exploratory data analysis, for the NCES table
- `test_nces.py`: Test the clean and analysis code for NCES table
- `regression_rq1.py`: Tests the results of rq1, bringing in data with Scorecard 
- `rq2_regression.py`: RQ2 multiple regression and validity checks, with figures 8-9.
- `test_rq2_regression.py`: tests for the RQ2 regression code using simulated data with known coefficients.
TODO: add the RQ3 analysis script and test_eda_rq3.py with one-line descriptions.

## Notes
The regression scripts print their results to the terminal, so the numbers in the report can be checked against the output.
Figures are numbered by file name, so their report numbers may differ.
