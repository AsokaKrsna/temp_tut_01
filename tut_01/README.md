# Team Formation System

A Python application to create teams from student data based on different strategies - uniform distribution across branches or branch-wise team formation.

## Features

- **Uniform Teams**: Creates teams with students from all branches distributed evenly
- **Branch-wise Teams**: Creates teams within each branch separately
- **Branch Data Export**: Exports student data organized by branches
- **Excel Integration**: Reads from and writes to Excel files with multiple sheets
- **Interactive Mode**: User-friendly command-line interface
- **Command Line Support**: Can be run with arguments for automation

## Installation

1. Clone or download this repository
2. Install required dependencies:
  ```powershell
  pip install -r requirements.txt
  ```

## Quick Start

### Setup (One-time)

1. Test the system to ensure everything works:
   ```powershell
   python test_system.py
   ```

2. Generate sample data to try the system:
   ```powershell
   python create_sample_data.py
   ```

### Basic Usage Examples

#### Interactive Mode  (NO UI)
```powershell
python tut_01.py
```
Then follow the menu prompts for a user-friendly experience.

#### Command Line Mode

```powershell
# Create uniform teams of size 4
python tut_01.py --file students.xlsx --mode uniform --size 4

# Create branch-wise teams of size 3  
python tut_01.py --file students.xlsx --mode branch --size 3

# Create both types + export branch data
python tut_01.py --file students.xlsx --mode all --size 5

# Export branch data only
python tut_01.py --file students.xlsx --export-branches
```

### UI Mode
After checking you are meeting the requirements you can run the project in UI mode uisng streamlit
```
streamlit run streamlit_wrapper.py
```


### Expected Input Format

Your Excel file (.xlsx) should contain these columns:
- **Roll**: Student roll number (e.g., 2511CS25, 2511AI25)
- **Name**: Student name  
- **Email**: Student email address

**Note**: Branch is automatically extracted from positions 5-6 of the roll number (e.g., "CS" from "2511CS25"). Unknown/malformed roll numbers are labeled under branch `UN`.

## Input File Format

The Excel file should contain the following columns:
- **Roll**: Student roll number (format: 2511CS25, 2511AI25, etc.)
- **Name**: Student name
- **Email**: Student email

The roll number format is important as characters 5-6 (0-indexed 4-5) determine the branch:
- `2511CS25` → Branch: `CS`
- `2511AI25` → Branch: `AI`

### Sample Input Data
```
Roll        Name         Email
2511CS01    John Doe     john@example.com
2511CS02    Jane Smith   jane@example.com
2511AI01    Bob Wilson   bob@example.com
2511ME01    Alice Brown  alice@example.com
```

## Project Structure

```
DAA_TUT/
├── tut_01.py      # Main application
├── requirements.txt       # Dependencies  
├── README.md             # This documentation
├── approach.md           # Technical details & algorithms
├── test_system.py        # Automated test script
├── create_sample_data.py # Sample data generator
└── output/              # Generated output files
    ├── uniform_teams.xlsx
    ├── branch_wise_teams.xlsx
    └── branch_wise_students.xlsx
```

## Usage

### Interactive Mode

Run the script without arguments to enter interactive mode:

```bash
python tut_01.py
```

You'll be presented with a menu to choose from:
1. Create uniform teams (mixed branches)
2. Create branch-wise teams
3. Export branch-wise student data
4. Create all types of teams
5. Exit

### Command Line Mode

You can also run the script with command-line arguments:

```bash
# Create uniform teams
python tut_01.py --file students.xlsx --mode uniform --size 4

# Create branch-wise teams
python tut_01.py --file students.xlsx --mode branch --size 3

# Create all team types
python tut_01.py --file students.xlsx --mode all --size 5

# Export branch data only
python tut_01.py --file students.xlsx --export-branches
```

### Command Line Arguments

- `--file` or `-f`: Path to the Excel file containing student data
- `--mode` or `-m`: Team formation mode (`uniform`, `branch`, or `all`)
- `--size` or `-s`: Target team size (number of students per team)
- `--export-branches`: Export branch-wise student data to Excel

## Output Files

The application creates an `output` directory with the following files:

### Team Files
- **uniform_teams.xlsx**: Contains uniform teams with mixed branches
  - **"All Teams" sheet** (First sheet): Comprehensive statistics and all student data
    - Team formation summary (type, totals, averages)
    - Branch distribution with percentages
    - Team size distribution
    - Complete student listing with team assignments
  - Individual team sheets: "Uniform Team 1", "Uniform Team 2", etc.

- **branch_wise_teams.xlsx**: Contains teams organized by branch
  - **"All Teams" sheet** (First sheet): Comprehensive statistics and all student data
    - Team formation summary with branch-specific metrics
    - Branch distribution and teams per branch
    - Team size distribution analysis
    - Complete student listing with team assignments
  - Individual team sheets: "CS Team 1", "AI Team 1", etc.

### Branch Data File
- **branch_wise_students.xlsx**: Students organized by branch
  - Separate sheet for each branch: "Branch CS", "Branch AI", etc.

## Team Formation Algorithms

### Uniform Teams
- Distributes students from all branches evenly across teams
- Uses round-robin distribution to ensure branch diversity
- Balances team sizes when total students don't divide evenly
 - team_size is used to estimate the number of teams; individual team sizes may vary slightly to maximize diversity

### Branch-wise Teams
- Creates teams within each branch separately
- Balances team sizes within each branch
- If a branch has fewer students than team size, creates smaller teams
- Distributes remainder students evenly across the last few teams

## Example

Given an Excel file with students from CS, AI, and ME branches:

### Input
```
Roll        Name         Email
2511CS01    John Doe     john@example.com
2511CS02    Jane Smith   jane@example.com
2511AI01    Bob Wilson   bob@example.com
2511ME01    Alice Brown  alice@example.com
```

### Uniform Teams (size 2)
- Team 1: CS student + AI student
- Team 2: ME student + CS student

### Branch-wise Teams (size 2)
- CS Team 1: 2 CS students
- AI Team 1: 1 AI student
- ME Team 1: 1 ME student

## Error Handling

The application handles various error conditions:
- Missing or invalid Excel files
- Missing required columns (Roll, Name, Email)
- Invalid roll number formats
- Empty datasets
- File I/O errors

## Requirements

- Python 3.8+
- pandas 2.0.0+
- openpyxl 3.1.0+
- streamlit 1.49.0+ (To use browser based UI unless not required.)

## Additional Resources

- **Technical Details**: See `approach.md` for detailed algorithms and implementation notes
- **Testing**: Run `python test_system.py` to validate the system with sample data
- **Sample Data**: Use `python create_sample_data.py` to generate test data

## Troubleshooting

### Common Issues

1. **File not found**: Ensure the Excel file path is correct and the file exists
2. **Missing columns**: Verify your Excel file has 'Roll', 'Name', and 'Email' columns
3. **Invalid roll format**: Check that roll numbers follow the pattern (e.g., 2511CS25)
4. **Permission errors**: Ensure you have write permissions in the output directory

### Getting Help

- Check the console output for detailed error messages
- Use the test system to verify your setup: `python test_system.py`
- Review the sample data format in `sample_students.xlsx`

## UI-UX enhancement
The project now use a streamlit wrapper which wraps the code of tut_01.py and provide and browser based user interface for better and easy experience.
Update: The UI is now in dark mode better for eyes. Also there is a statistic tab which represent the statistic from the excel sheet generated on real time (you need to download the excel sheet to get stats available - this is done to use less cache and ram memory). Enjoy the colors! 

## Major update in team formation mode 
Now there is an mode to form N number of teams. No need to count number of student just enter how many teams you need. We determine the number of studnets per team and generate the teams for you. 
This mode basically calculate required team members per team to form N number of teams and rest of the implementation remains same thats why nothing is explicitly discussed about the mode.

## License

This project is currently closed sourced as part of academic requirement. 
