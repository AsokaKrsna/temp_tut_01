import streamlit as st
import tempfile
import os
from tut_01 import TeamFormation
import shutil

st.set_page_config(page_title="Team Formation System", layout="centered")

st.title("👥 Team Formation System")

# Initialize session state for downloads
if "download_files" not in st.session_state:
    st.session_state.download_files = None
if "temp_dir" not in st.session_state:
    st.session_state.temp_dir = None

# File uploader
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

    st.success("✅ File loaded successfully!")

    # Team formation mode
    mode = st.radio("Select team formation mode:", ["Uniform", "Branch-wise", "All"])

    # Team size input
    team_size = st.number_input("Enter team size:", min_value=1, value=4, step=1)

    # Export branch data checkbox
    export_branch_data = st.checkbox("Export branch-wise student data")

    # Run button
    if st.button("Generate Teams"):
        with st.spinner("Creating teams..."):
            output_dir = os.path.join(temp_dir, "output")
            os.makedirs(output_dir, exist_ok=True)

            download_files = []

            if mode in ["Uniform", "All"]:
                uniform_teams = tf.create_uniform_teams(team_size)
                uniform_file = tf.save_teams_to_excel(uniform_teams, "uniform_teams.xlsx", output_dir)
                download_files.append(uniform_file)

            if mode in ["Branch-wise", "All"]:
                branch_teams = tf.create_branch_wise_teams(team_size)
                branch_file = tf.save_teams_to_excel(branch_teams, "branch_wise_teams.xlsx", output_dir)
                download_files.append(branch_file)

            if export_branch_data or mode == "All":
                branch_data_file = tf.save_branch_data_to_excel(output_dir)
                download_files.append(branch_data_file)

            # Save download files in session state
            st.session_state.download_files = download_files

        st.success("✅ Team formation completed!")

    # Provide download links if available
    if st.session_state.download_files:
        for file in st.session_state.download_files:
            filename = os.path.basename(file)
            with open(file, "rb") as f:
                st.download_button(
                    label=f"📥 Download {filename}",
                    data=f.read(),  # read here instead of passing the file object
                    file_name=filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

else:
    st.info("📤 Please upload an Excel file to begin.")
