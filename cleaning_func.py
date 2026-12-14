import pandas as pd
import numpy as np



def data_summarization(df):
    '''
    Print a summary of a DataFrame.
    Returns : None
    Results are printed to the console.

    '''
    print('------ Data Summarization ------')
    print(f'Dataset Shape: {df.shape[0]} rows, {df.shape[1]} columns\n')

    print('------ Data Types and Non-Null Counts  ------')
    df.info()
    print('\n')

    print('------ Descriptive Statistics ------')
    print(df.describe(include='all'))
    print('\n')
    

    print('------ Missing Values per Column ------')
    missing_values = df.isnull().sum()
    missing_pct = ((missing_values / len(df)) * 100).round(3)
    missing_df = pd.concat([missing_values, missing_pct], axis=1, keys=['total', 'pct'])
    print(f'{missing_df}\n')
    print("\n" + 'Finished Summary'.center(30, '=') + "\n")

def ask_column_list(question):
    """
    Ask a yes/no question and return a list of column names if the answer is yes.
    Yes/no question shown to the user.
    Returns: Column names entered by the user, or None if the answer is not "Yes".
    """
    answer = str(input(f'{question} ("Yes"/"No"): ')).strip().lower()
    if answer != 'yes':
        return None

    raw = input('Enter column names separated by "," (e.g. col1,col2): ')
    columns = [col.strip() for col in raw.split(',') if col.strip()]
    return columns or None


def memory_optimization(
    df, date_col=ask_column_list('Is there any date column?'), categorical_col=ask_column_list('Do you want to force any other columns to category?'), threshold=7):
    '''
    Reduce the memory use of a DataFrame.
    Returns : pandas.DataFrame (optimised copy)
    '''
    before = df.memory_usage(deep=True).sum() / 1024**2
    print('------ Memory Optimization ------')
    print(f'Memory before optimization: {before:.2f} MiB')

    # 1. Dates first, so they are not turned into categories later
    for col in date_col or []:
        try:
            df[col] = pd.to_datetime(df[col], errors='coerce', format='mixed')
        except (ValueError, TypeError) as e:
            print(f'Could not convert "{col}" to datetime: {e}')

    # 2. Integer columns: cast to int32 only if every value fits
    numerical_col = df.select_dtypes(include= np.integer).columns.tolist()
    # 2. Explicit user choices
    for col in numerical_col or []:
        df[col] = df[col].astype('Int32')

    # 3. Explicit user choices
    for col in categorical_col or []:
        try:
            df[col] = df[col].astype('category')
        except (ValueError, TypeError) as e:
            print(f'Could not convert "{col}" to category: {e}')

    # 4. Cardinality-based conversion for text columns
    for col in df.select_dtypes(include=['object', 'string']).columns:
        if df[col].nunique() < threshold:
            df[col] = df[col].astype('category')

    after = df.memory_usage(deep=True).sum() / 1024**2
    print(f'Memory after optimization: {after:.2f} MiB\n')
    if before > 0:
        print(f'Total change: {(before - after) * 100 / before:.2f}%\n')
        df.info()

    return df


def cleaning_data(df):
    '''
    Cleans the data by handling empty strings/errors, removing duplicates,
    and dynamically filling missing values.
    '''
    # 1. Handle 'Empty Errors' (Common strings used instead of NaN)
    empty_placeholders = ['n/a', 'na', 'null', 'NaN', ' ', '', 'None', '?', 'missing']
    df = df.replace(empty_placeholders, np.nan)

    # 2. Remove Duplicate Rows
    initial_count = len(df)
    df = df.drop_duplicates()
    print('Removing Duplicates\n')
    print(f"Removed {initial_count - len(df)} duplicate rows.\n")

    # 3. Dynamic Missing Value Handling
    print('Filling Categorical Values with Median...\n')
    for col in df.select_dtypes(include='number').columns:
        try:
            df[col] = df[col].fillna(df[col].median())
        except (ValueError, TypeError) as e:
            print(f'Could not fill "{col}": {e}\n')

    print('Filling Categorical Values with Mode...\n')
    for col in df.select_dtypes(include=['category', 'object', 'string']).columns:
        try:
            mode_vals = df[col].mode()
            if not mode_vals.empty:
                df[col] = df[col].fillna(mode_vals[0])
        except (ValueError, TypeError) as e:
            print(f'Could not fill "{col}": {e}')

    return df

def run_eda_pipeline(csv_path):
    """
    Orchestrates the loading, summarization, and cleaning process.
    """
    try:
        # Load data
        data = pd.read_csv(csv_path)
        df = data.copy()
        print(f"Successfully loaded {csv_path}\n")
        # print(f'Copying Dataset and Performing EDA on it, so original dataset')
        # Step 1: Initial Summary
        print("Performing initial summarization...")
        data_summarization(df)

        # Step 2: Cleaning
        print("Cleaning data...")
        clean_df = cleaning_data(df)
        
        #Step 3: Memory Optimization
        df_final = memory_optimization(clean_df,)

        # Step 4: Final Summary to verify cleaning
        print("\nPerforming final summarization after cleaning...")
        data_summarization(df_final)

        return df_final

    except FileNotFoundError:
        print("Error: The file path provided was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    import sys

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "your_data.csv"
    run_eda_pipeline(path)

