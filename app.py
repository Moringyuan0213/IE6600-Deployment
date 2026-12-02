import streamlit as st
import pandas as pd
import boto3

st.set_page_config(page_title="IE 6600 Deployment Demo", layout="wide")
st.title("Deployment Demo: Reading From S3 on Render")
st.write(
    "This minimal app demonstrates the exact pattern Project 2 needs: read from S3, "
    "cache it, visualize it, and deploy it -- with credentials coming from environment "
    "variables, not a hardcoded key."
)

BUCKET_NAME = "ie6600-moring0213-2026"  # <-- replace with your own S3 bucket from Session 6
FILE_KEY = "IE6600_Session06_Practice_Dataset.csv"


@st.cache_data
def load_data():
    # boto3 automatically picks up AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY / AWS_DEFAULT_REGION
    # from environment variables -- no credentials appear anywhere in this code.
    s3 = boto3.client("s3")
    response = s3.get_object(Bucket=BUCKET_NAME, Key=FILE_KEY)
    return pd.read_csv(response["Body"])


df = load_data()

city = st.selectbox("Choose a city", sorted(df["City"].unique()))
filtered = df[df["City"] == city]

st.line_chart(filtered.set_index("Date")["TemperatureF"])
st.caption(f"Showing {len(filtered)} days of data for {city}.")
