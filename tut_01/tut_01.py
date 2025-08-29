import pandas as pd
import os
import math
from typing import Dict, List, Tuple
import argparse
from collections import defaultdict


class TeamFormation:
    def __init__(self, excel_file_path: str):
        """
        Initialize the team formation system with student data.
        
        Args:
            excel_file_path (str): Path to the Excel file containing student data
        """
        self.excel_file_path = excel_file_path
        self.students_df = None
        self.branch_data = {}
        self.load_student_data()
    
    def load_student_data(self):
        """Load and process student data from Excel file."""
        try:
            self.students_df = pd.read_excel(self.excel_file_path)
            print(f"Loaded {len(self.students_df)} students from {self.excel_file_path}")
            
            # Validate required columns
            required_columns = ['Roll', 'Name', 'Email']
            missing_columns = [col for col in required_columns if col not in self.students_df.columns]
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Extract branch information from roll numbers
            # Normalize roll and guard against malformed/short values: label as 'UN'
            self.students_df['Roll'] = self.students_df['Roll'].astype(str).str.strip()
            branch = self.students_df['Roll'].str.slice(4, 6)
            branch = branch.mask(branch.str.len() != 2, 'UN').fillna('UN')
            self.students_df['Branch'] = branch
            
            # Group students by branch
            self.branch_data = {}
            for branch in self.students_df['Branch'].unique():
                branch_students = self.students_df[self.students_df['Branch'] == branch].copy()
                self.branch_data[branch] = branch_students.reset_index(drop=True)
            
            print(f"Found branches: {list(self.branch_data.keys())}")
            for branch, students in self.branch_data.items():
                print(f"  {branch}: {len(students)} students")
                
        except Exception as e:
            print(f"Error loading student data: {e}")
            raise
    
    def create_branch_wise_teams(self, team_size: int = None, num_teams: int = None) -> Dict[str, List[pd.DataFrame]]:
        """
        Create teams within each branch.
        
        Args:
            team_size (int, optional): Target size for each team
            num_teams (int, optional): Total number of teams to create across all branches
            
        Returns:
            Dict[str, List[pd.DataFrame]]: Teams organized by branch
        """
        branch_teams = {}
        
        if team_size is None and num_teams is None:
            raise ValueError("Either team_size or num_teams must be provided")
        
        # Count non-empty branches for validation
        active_branches = sum(1 for branch, students in self.branch_data.items() if len(students) > 0)
        
        # If using number of teams, validate it's not less than number of branches
        if num_teams is not None and num_teams < active_branches:
            raise ValueError(f"Number of teams ({num_teams}) cannot be less than number of branches ({active_branches})")
        
        # When using num_teams, we need to allocate teams to branches proportionally
        if num_teams is not None:
            # Calculate total students across all branches
            total_students_all_branches = sum(len(students) for students in self.branch_data.values())
            print(f"\nCreating a total of {num_teams} teams across all branches:")
            
            # Calculate how many teams should go to each branch based on proportion of students
            branch_team_allocation = {}
            remaining_teams = num_teams
            
            for branch, students in self.branch_data.items():
                if len(students) == 0:
                    branch_team_allocation[branch] = 0
                    continue
                    
                # Ensure each non-empty branch gets at least one team
                branch_team_allocation[branch] = 1
                remaining_teams -= 1
            
            # Allocate remaining teams proportionally
            if remaining_teams > 0 and total_students_all_branches > 0:
                for branch, students in sorted(self.branch_data.items(), 
                                            key=lambda x: len(x[1]), reverse=True):
                    if len(students) == 0:
                        continue
                        
                    # Calculate proportional allocation (rounded)
                    prop_teams = round(remaining_teams * (len(students) / total_students_all_branches))
                    # Ensure we don't allocate more than remaining teams
                    prop_teams = min(prop_teams, remaining_teams)
                    # Update allocation and remaining count
                    branch_team_allocation[branch] += prop_teams
                    remaining_teams -= prop_teams
                    
                    if remaining_teams <= 0:
                        break
                        
            # If we still have teams left, assign them to branches with most students
            if remaining_teams > 0:
                for branch, students in sorted(self.branch_data.items(), 
                                            key=lambda x: len(x[1]), reverse=True):
                    if len(students) == 0:
                        continue
                        
                    branch_team_allocation[branch] += 1
                    remaining_teams -= 1
                    
                    if remaining_teams <= 0:
                        break
            
            # Now create teams based on allocation
            for branch, students in self.branch_data.items():
                print(f"\nCreating teams for branch {branch} ({len(students)} students):")
                
                if len(students) == 0:
                    print(f"  No students in branch {branch}")
                    branch_teams[branch] = []
                    continue
                
                teams_needed = branch_team_allocation[branch]
                total_students = len(students)
                
                # Calculate team sizes for this branch
                base_team_size = total_students // teams_needed if teams_needed > 0 else 0
                extra_students = total_students % teams_needed if teams_needed > 0 else 0
                
                print(f"  Allocated {teams_needed} teams with ~{base_team_size}-{base_team_size+1} students each")
                
                teams = []
                
                # Create teams for this branch
                if teams_needed > 0:
                    start_idx = 0
                    for i in range(teams_needed):
                        # Some teams get one extra student to distribute remainder
                        current_team_size = base_team_size + (1 if i < extra_students else 0)
                        end_idx = start_idx + current_team_size
                        
                        team = students.iloc[start_idx:end_idx].copy()
                        team['Team'] = f"{branch}_Team_{i+1}"
                        teams.append(team)
                        
                        print(f"  Team {i+1}: {len(team)} students")
                        start_idx = end_idx
                
                branch_teams[branch] = teams
                
        else:
            # Original logic when using team_size
            for branch, students in self.branch_data.items():
                print(f"\nCreating teams for branch {branch} ({len(students)} students):")
                
                if len(students) == 0:
                    print(f"  No students in branch {branch}")
                    branch_teams[branch] = []
                    continue
                    
                # Calculate number of teams needed based on team size
                total_students = len(students)
                teams_needed = math.ceil(total_students / team_size)
                base_team_size = total_students // teams_needed
                extra_students = total_students % teams_needed
                
                print(f"  Target: {teams_needed} teams with ~{team_size} students each")
                
                teams = []
                
                # If we have enough students for multiple teams, balance the last few teams
                if teams_needed > 1:
                    start_idx = 0
                    for i in range(teams_needed):
                        # Some teams get one extra student to distribute remainder
                        current_team_size = base_team_size + (1 if i < extra_students else 0)
                        end_idx = start_idx + current_team_size
                        
                        team = students.iloc[start_idx:end_idx].copy()
                        team['Team'] = f"{branch}_Team_{i+1}"
                        teams.append(team)
                        
                        print(f"  Team {i+1}: {len(team)} students")
                        start_idx = end_idx
                else:
                    # Only one team for this branch
                    team = students.copy()
                    team['Team'] = f"{branch}_Team_1"
                    teams.append(team)
                    print(f"  Team 1: {len(team)} students")
                
                branch_teams[branch] = teams
        
        # Print summary of teams
        total_teams_created = sum(len(teams) for teams in branch_teams.values())
        print(f"\nTotal teams created: {total_teams_created}")
        
        return branch_teams
    
    def create_uniform_teams(self, team_size: int = None, num_teams: int = None) -> List[pd.DataFrame]:
        """
        Create teams with students from all branches uniformly distributed.
        
        Args:
            team_size (int, optional): Target size for each team
            num_teams (int, optional): Number of teams to create
            
        Returns:
            List[pd.DataFrame]: List of teams with mixed branch students
        """
        if team_size is None and num_teams is None:
            raise ValueError("Either team_size or num_teams must be provided")
            
        # Get all students
        all_students = self.students_df.copy()
        total_students = len(all_students)
        
        # Calculate team size or number of teams based on inputs
        if num_teams is not None:
            num_teams = min(num_teams, total_students)  # Can't have more teams than students
            team_size = math.ceil(total_students / num_teams)
            print(f"\nCreating {num_teams} uniform teams with ~{team_size} students each:")
        else:
            num_teams = math.ceil(total_students / team_size)
            print(f"\nCreating uniform teams with target size {team_size}:")
            
        print(f"Total students: {total_students}")
        print(f"Number of teams: {num_teams}")
        
        # Create branch iterators for round-robin distribution
        branch_students = {}
        branch_iterators = {}
        
        for branch in self.branch_data.keys():
            branch_students[branch] = self.branch_data[branch].copy().to_dict('records')
            branch_iterators[branch] = 0
        
        teams = [[] for _ in range(num_teams)]
        
        # Distribute students in round-robin fashion across teams and branches
        students_assigned = 0
        
        while students_assigned < total_students:
            for team_idx in range(num_teams):
                if students_assigned >= total_students:
                    break
                
                # Try to add one student from each branch to this team
                for branch in self.branch_data.keys():
                    if (students_assigned >= total_students or 
                        branch_iterators[branch] >= len(branch_students[branch])):
                        continue
                    
                    # Add student from current branch to current team
                    student = branch_students[branch][branch_iterators[branch]]
                    teams[team_idx].append(student)
                    branch_iterators[branch] += 1
                    students_assigned += 1
                    
                    if students_assigned >= total_students:
                        break
        
        # Convert teams to DataFrames
        team_dfs = []
        for i, team in enumerate(teams):
            if team:  # Only create team if it has students
                team_df = pd.DataFrame(team)
                team_df['Team'] = f"Uniform_Team_{i+1}"
                team_dfs.append(team_df)
                
                # Show branch distribution in this team
                branch_counts = team_df['Branch'].value_counts()
                branch_info = ", ".join([f"{branch}: {count}" for branch, count in branch_counts.items()])
                print(f"  Team {i+1}: {len(team_df)} students ({branch_info})")
        
        return team_dfs
    
    def save_branch_data_to_excel(self, output_dir: str = "output"):
        """
        Save branch-wise student data to separate Excel sheets.
        
        Args:
            output_dir (str): Directory to save the output file
        """
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "branch_wise_students.xlsx")
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            for branch, students in self.branch_data.items():
                students_output = students[['Roll', 'Name', 'Email']].copy()
                students_output.to_excel(writer, sheet_name=f"Branch_{branch}", index=False)
        
        print(f"Branch-wise student data saved to: {output_file}")
        return output_file
    
    def save_teams_to_excel(self, teams_data, filename: str, output_dir: str = "output"):
        """
        Save teams data to Excel with separate sheets for each team.
        
        Args:
            teams_data: Teams data (either list of teams or dict of branch teams)
            filename (str): Output filename
            output_dir (str): Directory to save the output file
        """
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, filename)
        # For safe summary printing after writing
        total_students = None
        total_teams = None
        branches = None

        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            all_teams = []
            team_type = ""

            if isinstance(teams_data, dict):  # Branch-wise teams
                team_type = "Branch-wise"
                for branch, branch_teams in teams_data.items():
                    for team in branch_teams:
                        all_teams.append(team)
            else:  # Uniform teams
                team_type = "Uniform"
                for team in teams_data:
                    all_teams.append(team)

            # Create main summary sheet with statistics (FIRST SHEET)
            if all_teams:
                all_teams_df = pd.concat(all_teams, ignore_index=True)

                # Calculate statistics
                total_students = len(all_teams_df)
                total_teams = len(all_teams)
                branches = all_teams_df['Branch'].unique()
                branch_counts = all_teams_df['Branch'].value_counts().sort_index()

                # Create statistics summary
                stats_data = []
                stats_data.append(["TEAM FORMATION SUMMARY", ""])
                stats_data.append(["", ""])
                stats_data.append(["Formation Type:", team_type])
                stats_data.append(["Total Students:", total_students])
                stats_data.append(["Total Teams:", total_teams])
                stats_data.append(["Total Branches:", len(branches)])
                stats_data.append(["Average Team Size:", f"{total_students/total_teams:.1f}"])
                stats_data.append(["", ""])

                # Branch distribution
                stats_data.append(["BRANCH DISTRIBUTION", ""])
                for branch in sorted(branches):
                    count = branch_counts[branch]
                    percentage = (count/total_students)*100
                    stats_data.append([f"Branch {branch}:", f"{count} students ({percentage:.1f}%)"])
                stats_data.append(["", ""])

                # Team size distribution
                stats_data.append(["TEAM SIZE DISTRIBUTION", ""])
                team_sizes = all_teams_df.groupby('Team').size()
                size_distribution = team_sizes.value_counts().sort_index()
                for size, count in size_distribution.items():
                    stats_data.append([f"Teams with {size} students:", count])
                stats_data.append(["", ""])

                # Additional stats for branch-wise teams
                if isinstance(teams_data, dict):
                    stats_data.append(["TEAMS BY BRANCH", ""])
                    for branch in sorted(teams_data.keys()):
                        branch_team_count = len(teams_data[branch])
                        stats_data.append([f"Branch {branch}:", f"{branch_team_count} teams"])
                    stats_data.append(["", ""])
                
                # Create branch distribution by team table
                stats_data.append(["BRANCH DISTRIBUTION BY TEAM", ""])
                
                # Create a cross-tabulation of teams and branches
                team_branch_cross = pd.crosstab(all_teams_df['Team'], all_teams_df['Branch'])
                
                # Convert to list format for stats_data
                branch_columns = sorted(all_teams_df['Branch'].unique())
                
                # Create the table header
                header = ["Team"] + [f"Branch {b}" for b in branch_columns]
                stats_data.append(header)
                
                # Add data rows
                for team in sorted(all_teams_df['Team'].unique()):
                    row = [team]
                    for branch in branch_columns:
                        count = team_branch_cross.loc[team, branch] if branch in team_branch_cross.columns and team in team_branch_cross.index else 0
                        row.append(count)
                    stats_data.append(row)
                stats_data.append(["", ""])

                # Convert stats to DataFrame
                stats_df = pd.DataFrame(stats_data)

                # Write statistics first
                stats_df.to_excel(writer, sheet_name="All Teams", index=False, startrow=0)

                # Write student data below stats (with some spacing)
                student_data_start_row = len(stats_df) + 3

                # Add section header for student data
                section_header = pd.DataFrame([["ALL STUDENTS DATA", "", "", ""]], 
                                            columns=["Roll", "Name", "Email", "Team"])
                section_header.to_excel(writer, sheet_name="All Teams", 
                                      index=False, startrow=student_data_start_row, header=False)

                # Write actual student data
                main_output = all_teams_df[['Roll', 'Name', 'Email', 'Team']].copy()
                main_output.to_excel(writer, sheet_name="All Teams", 
                                   index=False, startrow=student_data_start_row + 2)

                # Now save individual team sheets
                if isinstance(teams_data, dict):  # Branch-wise teams
                    for branch, branch_teams in teams_data.items():
                        for team in branch_teams:
                            team_output = team[['Roll', 'Name', 'Email', 'Team']].copy()
                            sheet_name = team['Team'].iloc[0].replace('_', ' ')[:31]  # Excel sheet name limit
                            team_output.to_excel(writer, sheet_name=sheet_name, index=False)
                else:  # Uniform teams
                    for team in teams_data:
                        team_output = team[['Roll', 'Name', 'Email', 'Team']].copy()
                        sheet_name = team['Team'].iloc[0].replace('_', ' ')[:31]  # Excel sheet name limit
                        team_output.to_excel(writer, sheet_name=sheet_name, index=False)

        print(f"Teams data saved to: {output_file}")
        if total_students is not None and total_teams is not None and branches is not None:
            print(f"Summary: {total_students} students in {total_teams} teams across {len(branches)} branches")
        else:
            print("Summary: No teams to summarize.")
        return output_file
    
    def run_interactive_mode(self):
        """Run the application in interactive mode."""
        print("=" * 60)
        print("TEAM FORMATION SYSTEM")
        print("=" * 60)
        
        while True:
            print("\nAvailable options:")
            print("1. Create uniform teams (mixed branches)")
            print("2. Create branch-wise teams")
            print("3. Export branch-wise student data")
            print("4. Create all types of teams")
            print("5. Exit")
            
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == '5':
                print("Goodbye!")
                break
            
            if choice in ['1', '2', '4']:
                team_method = input("Would you like to specify (1) team size or (2) number of teams? Enter 1 or 2: ").strip()
                
                if team_method == '1':
                    try:
                        team_size = int(input("Enter team size: "))
                        if team_size <= 0:
                            print("Team size must be positive!")
                            continue
                        num_teams = None
                    except ValueError:
                        print("Please enter a valid number!")
                        continue
                elif team_method == '2':
                    try:
                        num_teams = int(input("Enter number of teams: "))
                        if num_teams <= 0:
                            print("Number of teams must be positive!")
                            continue
                        team_size = None
                    except ValueError:
                        print("Please enter a valid number!")
                        continue
                else:
                    print("Invalid choice! Please try again.")
                    continue
            
            if choice == '1':
                teams = self.create_uniform_teams(team_size=team_size, num_teams=num_teams)
                self.save_teams_to_excel(teams, "uniform_teams.xlsx")
            
            elif choice == '2':
                teams = self.create_branch_wise_teams(team_size=team_size, num_teams=num_teams)
                self.save_teams_to_excel(teams, "branch_wise_teams.xlsx")
            
            elif choice == '3':
                self.save_branch_data_to_excel()
            
            elif choice == '4':
                # Create all types
                uniform_teams = self.create_uniform_teams(team_size=team_size, num_teams=num_teams)
                branch_teams = self.create_branch_wise_teams(team_size=team_size, num_teams=num_teams)
                
                self.save_teams_to_excel(uniform_teams, "uniform_teams.xlsx")
                self.save_teams_to_excel(branch_teams, "branch_wise_teams.xlsx")
                self.save_branch_data_to_excel()
                
                print("\nAll team formations completed!")
            
            else:
                print("Invalid choice! Please try again.")


def main():
    """Main function to run the team formation system."""
    parser = argparse.ArgumentParser(description='Team Formation System')
    parser.add_argument('--file', '-f', type=str, help='Path to Excel file with student data')
    parser.add_argument('--mode', '-m', type=str, choices=['uniform', 'branch', 'all'], 
                        help='Team formation mode')
    parser.add_argument('--size', '-s', type=int, help='Team size')
    parser.add_argument('--num-teams', '-n', type=int, help='Number of teams to create')
    parser.add_argument('--export-branches', action='store_true', 
                        help='Export branch-wise student data')
    
    args = parser.parse_args()
    
    # Get file path
    if args.file:
        file_path = args.file
    else:
        file_path = input("Enter path to Excel file with student data: ").strip()
    
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found!")
        return
    
    # Ensure size and num_teams aren't both specified
    if args.size and args.num_teams:
        print("Error: Cannot specify both team size and number of teams!")
        return
        
    try:
        # Initialize team formation system
        tf = TeamFormation(file_path)
        
        # If command line arguments provided, use them
        if args.mode and (args.size or args.num_teams):
            if args.mode == 'uniform':
                teams = tf.create_uniform_teams(team_size=args.size, num_teams=args.num_teams)
                tf.save_teams_to_excel(teams, "uniform_teams.xlsx")
            elif args.mode == 'branch':
                teams = tf.create_branch_wise_teams(team_size=args.size, num_teams=args.num_teams)
                tf.save_teams_to_excel(teams, "branch_wise_teams.xlsx")
            elif args.mode == 'all':
                uniform_teams = tf.create_uniform_teams(team_size=args.size, num_teams=args.num_teams)
                branch_teams = tf.create_branch_wise_teams(team_size=args.size, num_teams=args.num_teams)
                tf.save_teams_to_excel(uniform_teams, "uniform_teams.xlsx")
                tf.save_teams_to_excel(branch_teams, "branch_wise_teams.xlsx")
        
        if args.export_branches:
            tf.save_branch_data_to_excel()
        
        # If no command line arguments or incomplete, run interactive mode
        if not (args.mode and (args.size or args.num_teams)):
            tf.run_interactive_mode()
            
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
