import streamlit as st
import tempfile
import os
import pandas as pd
import numpy as np
from tut_01 import TeamFormation
import shutil
import plotly.express as px
import plotly.graph_objects as go
import re

st.set_page_config(page_title="Team Formation System", layout="wide")

st.title("👥 Team Formation System")

# Initialize session state for downloads and other data
if "download_files" not in st.session_state:
    st.session_state.download_files = None
if "temp_dir" not in st.session_state:
    st.session_state.temp_dir = None
if "team_stats" not in st.session_state:
    st.session_state.team_stats = None
if "branch_distribution" not in st.session_state:
    st.session_state.branch_distribution = None
if "teams_data" not in st.session_state:
    st.session_state.teams_data = None

# Function to extract stats from Excel
def extract_stats_from_excel(file_path):
    try:
        # Use pandas to read the Excel file
        xl = pd.ExcelFile(file_path)
        stats_df = pd.read_excel(xl, sheet_name="All Teams", header=None)
        
        # Extract branch distribution by team
        branch_section_start = None
        for i, row in stats_df.iterrows():
            if row[0] == "BRANCH DISTRIBUTION BY TEAM":
                branch_section_start = i
                break
                
        if branch_section_start:
            # Find the header row (next row after the section title)
            header_row = stats_df.iloc[branch_section_start+1].tolist()
            header_row = [col for col in header_row if not pd.isna(col)]
            
            # Extract data rows until empty row
            data_rows = []
            i = branch_section_start + 2
            while i < len(stats_df) and not pd.isna(stats_df.iloc[i][0]):
                row_data = stats_df.iloc[i].tolist()
                row_data = [col for col in row_data if not pd.isna(col)]
                if row_data:
                    data_rows.append(row_data)
                i += 1
                
            # Convert to DataFrame
            branch_distribution = pd.DataFrame(data_rows, columns=header_row)
            
            # Convert team name column to index
            if 'Team' in branch_distribution.columns:
                branch_distribution.set_index('Team', inplace=True)
                branch_distribution = branch_distribution.astype(int)
                
            return branch_distribution
        return None
    except Exception as e:
        st.error(f"Error extracting stats: {e}")
        return None

# File uploader in sidebar
with st.sidebar:
    st.header("Upload Data")
    uploaded_file = st.file_uploader("Upload Excel file with student data", type=["xlsx"])

if uploaded_file:
    # Save uploaded file to a temporary location
    if st.session_state.temp_dir is None:
        temp_dir = tempfile.mkdtemp()
        st.session_state.temp_dir = temp_dir
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.read())

        # Initialize the TeamFormation object
        try:
            tf = TeamFormation(file_path)
            st.session_state.tf = tf
        except Exception as e:
            st.error(f"Failed to load student data: {e}")
            shutil.rmtree(temp_dir)
            st.session_state.temp_dir = None
            st.stop()

    else:
        temp_dir = st.session_state.temp_dir
        tf = st.session_state.tf

    st.sidebar.success("✅ File loaded successfully!")

    # Create tabs for different sections - make them more prominent
    st.markdown("### Choose an action:")
    tab1, tab2 = st.tabs(["📊 Create Teams", "📈 View Stats"])
    
    with tab1:
        # Team formation mode
        st.subheader("Team Formation Settings")
        mode = st.radio("Select team formation mode:", ["Uniform", "Branch-wise", "All"])
        
        # Approach selection: team size or number of teams
        team_approach = st.radio("Specify by:", ["Team Size", "Number of Teams"])
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Team size input
            team_size = None
            num_teams = None
            
            if team_approach == "Team Size":
                team_size = st.number_input("Enter team size:", min_value=1, value=4, step=1)
            else:
                num_teams = st.number_input("Enter number of teams:", min_value=1, value=5, step=1)

        with col2:
            # Export branch data checkbox
            export_branch_data = st.checkbox("Export branch-wise student data")
        
        # Run button
        if st.button("Generate Teams"):
            with st.spinner("Creating teams..."):
                output_dir = os.path.join(temp_dir, "output")
                os.makedirs(output_dir, exist_ok=True)

                download_files = []
                teams_data = {}

                if mode in ["Uniform", "All"]:
                    uniform_teams = tf.create_uniform_teams(team_size=team_size, num_teams=num_teams)
                    uniform_file = tf.save_teams_to_excel(uniform_teams, "uniform_teams.xlsx", output_dir)
                    download_files.append(uniform_file)
                    teams_data["uniform"] = extract_stats_from_excel(uniform_file)

                if mode in ["Branch-wise", "All"]:
                    branch_teams = tf.create_branch_wise_teams(team_size=team_size, num_teams=num_teams)
                    branch_file = tf.save_teams_to_excel(branch_teams, "branch_wise_teams.xlsx", output_dir)
                    download_files.append(branch_file)
                    teams_data["branch"] = extract_stats_from_excel(branch_file)

                if export_branch_data or mode == "All":
                    branch_data_file = tf.save_branch_data_to_excel(output_dir)
                    download_files.append(branch_data_file)

                # Save data in session state
                st.session_state.download_files = download_files
                st.session_state.teams_data = teams_data

            st.success("✅ Team formation completed!")

        # Provide download links if available
        if st.session_state.download_files:
            st.subheader("Download Files")
            cols = st.columns(len(st.session_state.download_files))
            
            for i, file in enumerate(st.session_state.download_files):
                filename = os.path.basename(file)
                with cols[i]:
                    with open(file, "rb") as f:
                        st.download_button(
                            label=f"📥 Download {filename}",
                            data=f.read(),
                            file_name=filename,
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
    
    with tab2:
        st.subheader("Team Statistics")
        
        # Check if we have team data in session state
        if st.session_state.teams_data:
            available_teams = list(st.session_state.teams_data.keys())
        # Or check if output files exist
        elif st.session_state.temp_dir:
            output_dir = os.path.join(st.session_state.temp_dir, "output")
            available_teams = []
            teams_data = {}
            
            # Check if uniform teams file exists
            uniform_file = os.path.join(output_dir, "uniform_teams.xlsx")
            if os.path.exists(uniform_file):
                teams_data["uniform"] = extract_stats_from_excel(uniform_file)
                if teams_data["uniform"] is not None:
                    available_teams.append("uniform")
            
            # Check if branch teams file exists
            branch_file = os.path.join(output_dir, "branch_wise_teams.xlsx")
            if os.path.exists(branch_file):
                teams_data["branch"] = extract_stats_from_excel(branch_file)
                if teams_data["branch"] is not None:
                    available_teams.append("branch")
                    
            # Save to session state if we found any
            if teams_data:
                st.session_state.teams_data = teams_data
        else:
            available_teams = []
            
        if available_teams:
            # Show available team datasets
            team_type = st.selectbox("Select team type to view:", 
                                   options=available_teams,
                                   format_func=lambda x: "Uniform Teams" if x == "uniform" else "Branch-wise Teams")
            
            branch_distribution = st.session_state.teams_data[team_type]
            
            if branch_distribution is not None:
                st.subheader("Branch Distribution by Team")
                
                # Display as table
                st.dataframe(branch_distribution, use_container_width=True)
                
                # Visualization options
                viz_type = st.radio("Select visualization:", ["Bar Chart", "Heatmap"], horizontal=True)
                
                if viz_type == "Bar Chart":
                    # Prepare data for bar chart
                    df_melted = branch_distribution.reset_index().melt(id_vars=["Team"], var_name="Branch", value_name="Students")
                    
                    # Extract branch code from column name
                    df_melted['Branch'] = df_melted['Branch'].str.extract(r'Branch\s+(\w+)')
                    
                    fig = px.bar(df_melted, x="Team", y="Students", color="Branch", 
                                 title="Branch Distribution by Team",
                                 barmode="stack")
                    
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    # Create heatmap for branch distribution
                    fig = px.imshow(branch_distribution,
                                   labels=dict(x="Branch", y="Team", color="Students"),
                                   title="Branch Distribution Heatmap",
                                   color_continuous_scale="YlGnBu")
                    
                    st.plotly_chart(fig, use_container_width=True)
                
                # Team size summary
                team_sizes = branch_distribution.sum(axis=1)
                
                st.subheader("Team Size Summary")
                
                # Create two columns for summary statistics and visualization
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Average Team Size", f"{team_sizes.mean():.1f}")
                    st.metric("Min Team Size", team_sizes.min())
                    st.metric("Max Team Size", team_sizes.max())
                    st.metric("Total Number of Students", team_sizes.sum())
                
                with col2:
                    # Team size distribution
                    fig = px.bar(x=team_sizes.index, y=team_sizes.values,
                                labels={"x": "Team", "y": "Number of Students"},
                                title="Team Size Distribution")
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No team statistics available. Please generate teams first.")
        else:
            st.info("No team data available. Please generate teams first.")
else:
    st.info("📤 Please upload an Excel file to begin.")
