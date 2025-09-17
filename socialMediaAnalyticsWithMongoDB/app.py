from datetime import datetime
import json

with open("fake_posts.json", "r") as f:
    raw_data=json.load(f)

#step 2 transform/clean
cleaned_data=[]
for post in raw_data:
    if post.get("post") and isinstance(post.get("likes"),int):
        post["timestamp"]=datetime.fromisoformat(post["timestamp"]) #convert to datetime format
        cleaned_data.append(post)
print(f" Cleaned {len(cleaned_data)} posts ready for MongoDB.")

#step 3 storing
from pymongo import MongoClient

#connect to local MongoDB
client=MongoClient("mongodb://localhost:27017/")
db=client["socialMedia"]
collection=db["posts"]
#Optional: Clear existing data      
collection.delete_many({})
#insert cleaned data
collection.insert_many(cleaned_data)
print("data loaded into MongoDB successfully")

# #visualization
# import matplotlib.pyplot as plt
# import pandas as pd
# #load mongoDB
# data=list(collection.find())
# df=pd.DataFrame(data)
# #Bar chart of top 5 most active users
# top_users=df["user"].value_counts().head(5)
# top_users.plot(kind='bar', title="top 5 active users")
# plt.xlabel("user")
# plt.ylabel("Number of posts")
# plt.tight_layout()
# plt.show()


#visualization through streamlit
# Total Posts 
# • Total Likes 
# • Average Likes per Post 
# • Most Active User (by number of posts) 


#load mongoDB
import streamlit as st
import pandas as pd
data=list(collection.find())
df=pd.DataFrame(data)

# Filter posts that have valid likes
valid_posts = [doc for doc in data if "likes" in doc and isinstance(doc["likes"], int)]
# Sidebar filters
st.sidebar.header("🔍 Filter Posts")
start_date = st.sidebar.date_input("Start Date", value=df["timestamp"].min().date())
end_date = st.sidebar.date_input("End Date", value=df["timestamp"].max().date())
min_likes = st.sidebar.slider("Minimum Likes", min_value=0, max_value=int(df["likes"].max()), value=0)
user_list = df["user"].unique().tolist()
selected_user = st.sidebar.selectbox("Select User", ["All"] + sorted(user_list))

# Apply filters
filtered_df = df.copy()
filtered_df = filtered_df[
    (filtered_df["timestamp"].dt.date >= start_date) &
    (filtered_df["timestamp"].dt.date <= end_date) &
    (filtered_df["likes"] >= min_likes)
]
if selected_user != "All":
    filtered_df = filtered_df[filtered_df["user"] == selected_user]

# Summary Stats
valid_posts = filtered_df[filtered_df["likes"].apply(lambda x: isinstance(x, int))]
total_posts = len(valid_posts)
total_likes = valid_posts["likes"].sum()
average_likes = total_likes / total_posts if total_posts else 0
most_active_user = valid_posts["user"].value_counts().idxmax() if not valid_posts.empty else "N/A"
most_active_user_count = valid_posts["user"].value_counts().max() if not valid_posts.empty else 0

# Display Metrics
st.title("📈 Social Media Analytics")
from datetime import datetime

# Show last updated timestamp
now = datetime.now().strftime("Last Updated: %B %d, %Y, %I:%M %p")
st.caption(now)

st.metric("Total Posts", total_posts)
st.metric("Total Likes ❤️", total_likes)
st.metric("Average Likes per Post 🤍", f"{average_likes:.2f}")
st.metric("Most Active User 👤", f"{most_active_user} ({most_active_user_count} posts)")

# Line Chart (Weekly)
if not filtered_df.empty:
    weekly_freq = filtered_df.resample("W", on="timestamp").size()
    st.write("### 📅 Post Frequency Over Time")
    st.line_chart(weekly_freq)

# Bar Chart (Top 10 Users)
top_users = filtered_df["user"].value_counts().head(10)
st.write("### 👥 Top 10 Active Users")
st.bar_chart(top_users)

# Pie Chart (Likes Distribution)
import plotly.express as px
bins = [0, 100, 200, 300, 400, 500, float("inf")]
labels = ["0-100", "101-200", "201-300", "301-400", "401-500", "500+"]
filtered_df["likes_range"] = pd.cut(filtered_df["likes"], bins=bins, labels=labels, right=False)
likes_dist = filtered_df["likes_range"].value_counts().sort_index()

fig = px.pie(names=likes_dist.index, values=likes_dist.values, title="📊 Likes Distribution")
st.plotly_chart(fig)

#Filtered Table
st.write("### 📋 Filtered Posts Table")
st.dataframe(filtered_df[["user", "post", "likes", "timestamp"]])
