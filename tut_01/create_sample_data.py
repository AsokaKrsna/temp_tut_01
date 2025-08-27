"""
Sample data generator for testing the Team Formation System
"""

import pandas as pd
import os

def create_sample_data():
    """Create a sample Excel file with student data for testing."""
    
    # Sample student data with different branches
    students_data = [
        # CS Branch Students
        {"Roll": "2511CS01", "Name": "John Doe", "Email": "john.doe@college.edu"},
        {"Roll": "2511CS02", "Name": "Jane Smith", "Email": "jane.smith@college.edu"},
        {"Roll": "2511CS03", "Name": "Mike Johnson", "Email": "mike.johnson@college.edu"},
        {"Roll": "2511CS04", "Name": "Sarah Wilson", "Email": "sarah.wilson@college.edu"},
        {"Roll": "2511CS05", "Name": "David Brown", "Email": "david.brown@college.edu"},
        {"Roll": "2511CS06", "Name": "Lisa Davis", "Email": "lisa.davis@college.edu"},
        {"Roll": "2511CS07", "Name": "Tom Anderson", "Email": "tom.anderson@college.edu"},
        {"Roll": "2511CS08", "Name": "Amy Taylor", "Email": "amy.taylor@college.edu"},
        
        # AI Branch Students  
        {"Roll": "2511AI01", "Name": "Robert Miller", "Email": "robert.miller@college.edu"},
        {"Roll": "2511AI02", "Name": "Emma Garcia", "Email": "emma.garcia@college.edu"},
        {"Roll": "2511AI03", "Name": "James Martinez", "Email": "james.martinez@college.edu"},
        {"Roll": "2511AI04", "Name": "Olivia Lopez", "Email": "olivia.lopez@college.edu"},
        {"Roll": "2511AI05", "Name": "William Gonzalez", "Email": "william.gonzalez@college.edu"},
        {"Roll": "2511AI06", "Name": "Sophia Rodriguez", "Email": "sophia.rodriguez@college.edu"},
        
        # ME Branch Students
        {"Roll": "2511ME01", "Name": "Alexander Lee", "Email": "alexander.lee@college.edu"},
        {"Roll": "2511ME02", "Name": "Isabella Walker", "Email": "isabella.walker@college.edu"},
        {"Roll": "2511ME03", "Name": "Daniel Hall", "Email": "daniel.hall@college.edu"},
        {"Roll": "2511ME04", "Name": "Mia Allen", "Email": "mia.allen@college.edu"},
        {"Roll": "2511ME05", "Name": "Matthew Young", "Email": "matthew.young@college.edu"},
        
        # EE Branch Students
        {"Roll": "2511EE01", "Name": "Charlotte King", "Email": "charlotte.king@college.edu"},
        {"Roll": "2511EE02", "Name": "Joseph Wright", "Email": "joseph.wright@college.edu"},
        {"Roll": "2511EE03", "Name": "Amelia Scott", "Email": "amelia.scott@college.edu"},
        {"Roll": "2511EE04", "Name": "Christopher Green", "Email": "christopher.green@college.edu"},
        
        # CE Branch Students
        {"Roll": "2511CE01", "Name": "Harper Adams", "Email": "harper.adams@college.edu"},
        {"Roll": "2511CE02", "Name": "Andrew Baker", "Email": "andrew.baker@college.edu"},
        {"Roll": "2511CE03", "Name": "Evelyn Nelson", "Email": "evelyn.nelson@college.edu"},
        
        # IT Branch Students
        {"Roll": "2511IT01", "Name": "Joshua Carter", "Email": "joshua.carter@college.edu"},
        {"Roll": "2511IT02", "Name": "Abigail Mitchell", "Email": "abigail.mitchell@college.edu"},
    ]
    
    # Create DataFrame
    df = pd.DataFrame(students_data)
    
    # Save to Excel file
    output_file = "sample_students.xlsx"
    df.to_excel(output_file, index=False, engine='openpyxl')
    
    print(f"Sample data created: {output_file}")
    print(f"Total students: {len(df)}")
    
    # Show branch distribution
    branch_counts = df['Roll'].str[4:6].value_counts()
    print("\nBranch distribution:")
    for branch, count in branch_counts.items():
        print(f"  {branch}: {count} students")
    
    return output_file

if __name__ == "__main__":
    create_sample_data()
