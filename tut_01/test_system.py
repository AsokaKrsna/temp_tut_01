"""
Test script for the Team Formation System
"""

import os
import sys
from tut_01 import TeamFormation
from create_sample_data import create_sample_data

def test_team_formation():
    """Test the team formation system with sample data."""
    
    print("=" * 60)
    print("TESTING TEAM FORMATION SYSTEM")
    print("=" * 60)
    
    # Create sample data
    print("1. Creating sample data...")
    sample_file = create_sample_data()
    
    if not os.path.exists(sample_file):
        print(f"Error: Sample file {sample_file} was not created!")
        return False
    
    try:
        # Initialize team formation system
        print(f"\n2. Loading student data from {sample_file}...")
        tf = TeamFormation(sample_file)
        
        # Test uniform teams
        print("\n3. Testing uniform team formation...")
        team_size = 4
        uniform_teams = tf.create_uniform_teams(team_size)
        
        if uniform_teams:
            print(f"✓ Created {len(uniform_teams)} uniform teams")
            tf.save_teams_to_excel(uniform_teams, "test_uniform_teams.xlsx", "test_output")
            print("✓ Saved uniform teams to Excel")
        else:
            print("✗ Failed to create uniform teams")
            return False
        
        # Test branch-wise teams
        print("\n4. Testing branch-wise team formation...")
        branch_teams = tf.create_branch_wise_teams(team_size)
        
        if branch_teams:
            total_branch_teams = sum(len(teams) for teams in branch_teams.values())
            print(f"✓ Created {total_branch_teams} branch-wise teams across {len(branch_teams)} branches")
            tf.save_teams_to_excel(branch_teams, "test_branch_wise_teams.xlsx", "test_output")
            print("✓ Saved branch-wise teams to Excel")
        else:
            print("✗ Failed to create branch-wise teams")
            return False
        
        # Test branch data export
        print("\n5. Testing branch data export...")
        tf.save_branch_data_to_excel("test_output")
        print("✓ Exported branch-wise student data")
        
        # Validate output files
        print("\n6. Validating output files...")
        expected_files = [
            "test_output/test_uniform_teams.xlsx",
            "test_output/test_branch_wise_teams.xlsx", 
            "test_output/branch_wise_students.xlsx"
        ]
        
        for file_path in expected_files:
            if os.path.exists(file_path):
                print(f"✓ {file_path} created successfully")
            else:
                print(f"✗ {file_path} not found")
                return False
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED! ✓")
        print("=" * 60)
        
        # Show results summary
        print(f"\nSummary:")
        print(f"- Input file: {sample_file}")
        print(f"- Total students: {len(tf.students_df)}")
        print(f"- Branches: {len(tf.branch_data)}")
        print(f"- Uniform teams: {len(uniform_teams)}")
        print(f"- Branch-wise teams: {total_branch_teams}")
        print(f"- Output directory: test_output/")
        print(f"- Enhanced Excel files with statistics and proper sheet ordering")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def cleanup_test_files():
    """Clean up test files."""
    files_to_remove = [
        "sample_students.xlsx",
    ]
    
    dirs_to_remove = [
        "test_output",
        "output"
    ]
    
    for file_path in files_to_remove:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Removed {file_path}")
    
    for dir_path in dirs_to_remove:
        if os.path.exists(dir_path):
            import shutil
            shutil.rmtree(dir_path)
            print(f"Removed directory {dir_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cleanup":
        cleanup_test_files()
        print("Test files cleaned up.")
    else:
        success = test_team_formation()
        if success:
            print("\nTo clean up test files, run: python test_system.py --cleanup")
        else:
            sys.exit(1)
            