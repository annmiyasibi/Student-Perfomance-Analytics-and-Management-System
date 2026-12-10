
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="Student Performance Analytics", layout="wide")

APP_DIR = Path(__file__).resolve().parent
df = pd.read_csv(APP_DIR / "StudentPerformanceFactors - StudentPerformanceFactors.csv")
df.fillna(df.median(numeric_only=True), inplace=True)
df["Student_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)
df["Performance_Category"] = np.where(df["Exam_Score"] >= 80, "Excellent",np.where(df["Exam_Score"] >= 60, "Good", "Needs Improvement"))

st.title("Student Performance Analytics")
tab1, tab2, tab3 = st.tabs(["Pandas and NumPy", "Data Visualization", "Database"])

with tab1:

    st.header("Pandas and NumPy")
    st.subheader("First 10 Records")
    st.dataframe(df.head(10))
    st.subheader("Dataset Information")

    st.write("Number of rows and columns:", df.shape)
    st.write("Column names:", df.columns.tolist())
    st.write("Dataset information:")

    st.write("Number of records:", len(df))
    st.write("Number of columns:", len(df.columns))
    st.write("Data types:")
    st.write(df.dtypes)

    st.subheader("Missing Values")
    st.write("Missing values before handling:")
    st.write(df.isnull().sum())
    st.write("Missing values after handling:")
    st.write(df.isnull().sum())

    st.subheader("NumPy Calculations")
    st.write("Mean of Exam Score:", np.mean(df["Exam_Score"]))
    st.write("Median of Hours Studied:", np.median(df["Hours_Studied"]))
    st.write("Standard Deviation of Exam Score:", np.std(df["Exam_Score"]))
    st.write("Minimum Hours Studied:", np.min(df["Hours_Studied"]))
    st.write("Maximum Hours Studied:", np.max(df["Hours_Studied"]))

    st.write("Number of students scoring above 80:",(df["Exam_Score"] > 80).sum())

    st.subheader("New Columns")
    st.dataframe(df[["Exam_Score","Hours_Studied","Student_Efficiency","Performance_Category"]])


with tab2:

    st.header("Data Exploration and Visualization")
    st.subheader("Overall Statistics")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Average Exam Score", round(df["Exam_Score"].mean(), 2))
    with col2:
        st.metric("Average Study Hours", round(df["Hours_Studied"].mean(), 2))
    with col3:
        st.metric("Average Attendance", round(df["Attendance"].mean(), 2))

    st.subheader("Interactive Filters")
    gender = st.selectbox("Select Gender", ["All"] + sorted(df["Gender"].dropna().unique().tolist()))
    parental = st.selectbox("Parental Involvement", ["All"] + sorted(df["Parental_Involvement"].dropna().unique().tolist()))
    resources = st.selectbox("Access to Resources", ["All"] + sorted(df["Access_to_Resources"].dropna().unique().tolist()))
    motivation = st.selectbox("Motivation Level", ["All"] + sorted(df["Motivation_Level"].dropna().unique().tolist()))

    filtered_df = df.copy()
    if gender != "All":
        filtered_df = filtered_df[filtered_df["Gender"] == gender]
    if parental != "All":
        filtered_df = filtered_df[filtered_df["Parental_Involvement"] == parental]
    if resources != "All":
        filtered_df = filtered_df[filtered_df["Access_to_Resources"] == resources]
    if motivation != "All":
        filtered_df = filtered_df[filtered_df["Motivation_Level"] == motivation]

    st.write("Filtered Student Records")
    st.dataframe(filtered_df)
    st.subheader("1. Relationship Between Study Hours and Exam Scores")
    fig, ax = plt.subplots()
    ax.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"])
    ax.set_xlabel("Hours Studied")
    ax.set_ylabel("Exam Score")
    ax.set_title("Study Hours vs Exam Scores")
    st.pyplot(fig)

    st.subheader("2. Average Exam Score Based on Gender")
    gender_scores = filtered_df.groupby("Gender")["Exam_Score"].mean()
    fig, ax = plt.subplots()
    ax.bar(gender_scores.index, gender_scores.values, width=0.6)
    ax.set_xlabel("Gender")
    ax.set_ylabel("Average Exam Score")
    ax.set_title("Average Exam Score by Gender")
    st.pyplot(fig)

    st.subheader("3. Performance Category Distribution")
    category_counts = filtered_df["Performance_Category"].value_counts()
    fig, ax = plt.subplots()
    ax.pie(category_counts.values, labels=category_counts.index, autopct="%1.1f%%")
    ax.set_title("Student Performance Categories")
    st.pyplot(fig)

    st.subheader("4. Distribution of Exam Scores")
    fig, ax = plt.subplots()
    ax.hist(filtered_df["Exam_Score"], bins=10, edgecolor="black")
    ax.set_xlabel("Exam Score")
    ax.set_ylabel("Number of Students")
    ax.set_title("Distribution of Exam Scores")
    st.pyplot(fig)

    st.subheader("5. Average Exam Score Based on Parental Involvement")
    parental_scores = filtered_df.groupby("Parental_Involvement")["Exam_Score"].mean()
    st.dataframe(parental_scores.reset_index())
    st.subheader("Download Filtered Student Records")

    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(label="Download CSV", data=csv,file_name="filtered_student_records.csv", mime="text/csv")




with tab3:

    import sqlite3
    st.header("Student Performance Database")

    conn = sqlite3.connect("student_performance.db")
    cursor = conn.cursor()

    cursor.execute("""CREATE TABLE IF NOT EXISTS student (student_id INTEGER PRIMARY KEY AUTOINCREMENT,gender TEXT,age INTEGER,hours_studied REAL,attendance REAL,exam_score REAL)""")

    conn.commit()
    cursor.execute("SELECT COUNT(*) FROM student")
    count = cursor.fetchone()[0]

    if count == 0:
        for index, row in df.iterrows():
            cursor.execute("""CREATE TABLE IF NOT EXISTS student (gender TEXT,hours_studied INTEGER,attendance INTEGER,exam_score INTEGER)""")

        conn.commit()
        st.success("CSV records inserted into database successfully!")

    st.subheader("View Student Records")

    students = pd.read_sql_query("SELECT * FROM student", conn)
    st.dataframe(students)

    st.write("Total Students:", len(students))
    st.divider()

    st.subheader("1. Add New Student")
    with st.form("add_student"):
        gender = st.selectbox("Gender", ["Male", "Female"])
        age = st.number_input("Age")
        hours = st.number_input("Hours Studied")
        attendance = st.number_input("Attendance")
        score = st.number_input("Exam Score")
        add_button = st.form_submit_button("Add Student")

        if add_button:
            cursor.execute("""INSERT INTO student(gender, age, hours_studied, attendance, exam_score) VALUES (?, ?, ?, ?, ?)""", (gender, age, hours, attendance, score))
            conn.commit()
            st.success("Student added successfully!")
            st.rerun()

    st.divider()
    st.subheader("2. Update Student Details")
    students = pd.read_sql_query("SELECT * FROM student", conn)

    if not students.empty:
        student_id = st.number_input(
            "Enter Student ID to Update",min_value=1,step=1,key="update_id")

        if st.button("Load Student Details"):
            result = cursor.execute("SELECT * FROM student WHERE student_id = ?",(student_id,)).fetchone()

            if result:
                st.session_state.update_student = result
            else:
                st.error("Student ID not found!")

        if "update_student" in st.session_state:
            result = st.session_state.update_student

            with st.form("update_form"):
                new_gender = st.selectbox("Gender",["Male", "Female"],index=["Male", "Female"].index(result[1]), key="update_gender")
                new_age = st.number_input("Age", value=int(result[2]), key="update_age")
                new_hours = st.number_input("Hours Studied", value=float(result[3]), key="update_hours")
                new_attendance = st.number_input("Attendance",value=float(result[4]), key="update_attendance")
                new_score = st.number_input("Exam Score",value=float(result[5]), key="update_score")

                update_button = st.form_submit_button("Update Student")

                if update_button:

                    cursor.execute(""" UPDATE studentSET gender = ?, age = ?, hours_studied = ?, attendance = ?, exam_score = ? WHERE student_id = ?""", ( new_gender, new_age, new_hours,new_attendance, new_score, student_id  ))

                    conn.commit()
                    del st.session_state.update_student
                    st.success("Student details updated successfully!")
                    st.rerun()

    st.divider()

    st.subheader("3. Delete Student")
    delete_id = st.number_input("Enter Student ID to Delete",key="delete_id")

    if st.button("Delete Student"):
        cursor.execute("DELETE FROM student WHERE student_id = ?",(delete_id,) )
        conn.commit()

        if cursor.rowcount > 0:
            st.success("Student deleted successfully!")
            st.rerun()
        else:
            st.error("Student ID not found!")

    st.divider()


    conn.close()





















