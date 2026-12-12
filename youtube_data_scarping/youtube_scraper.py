from googleapiclient.discovery import build
import pandas as pd

API_KEY = "Enter your own key"

CHANNEL_ID = "UC8butISFwT-Wl7EV0hUK0BQ"

MAX_VIDEOS = 300

youtube = build(
    "youtube",
    "v3",
    developerKey=API_KEY
)

channel_response = youtube.channels().list(
    part="snippet,statistics,contentDetails",
    id=CHANNEL_ID
).execute()

channel = channel_response["items"][0]

channel_info = {
    "Channel ID": channel["id"],
    "Channel Title": channel["snippet"]["title"],
    "Channel Description": channel["snippet"]["description"],
    "Published At": channel["snippet"]["publishedAt"],
    "Subscriber Count": channel["statistics"].get("subscriberCount", "N/A"),
    "View Count": channel["statistics"].get("viewCount", "N/A"),
    "Video Count": channel["statistics"].get("videoCount", "N/A")
}

print("\n===== CHANNEL INFORMATION =====")

for key, value in channel_info.items():
    print(f"{key}: {value}")

uploads_playlist_id = (
    channel["contentDetails"]["relatedPlaylists"]["uploads"]
)

video_ids = []
next_page_token = None

while len(video_ids) < MAX_VIDEOS:

    response = youtube.playlistItems().list(
        part="contentDetails",
        playlistId=uploads_playlist_id,
        maxResults=50,
        pageToken=next_page_token
    ).execute()

    for item in response["items"]:
        video_ids.append(item["contentDetails"]["videoId"])

        if len(video_ids) >= MAX_VIDEOS:
            break

    next_page_token = response.get("nextPageToken")

    if not next_page_token:
        break

print(f"\nNumber of video IDs collected: {len(video_ids)}")

video_data = []

for start in range(0, len(video_ids), 50):

    batch_ids = video_ids[start:start + 50]

    response = youtube.videos().list(
        part="snippet,contentDetails,statistics,status",
        id=",".join(batch_ids)
    ).execute()

    for video in response["items"]:

        snippet = video.get("snippet", {})
        content = video.get("contentDetails", {})
        statistics = video.get("statistics", {})
        status = video.get("status", {})

        video_info = {
            "Video ID": video.get("id"),
            "Video Title": snippet.get("title"),
            "Video Description": snippet.get("description"),
            "Published At": snippet.get("publishedAt"),
            "Duration": content.get("duration"),
            "View Count": statistics.get("viewCount", "N/A"),
            "Like Count": statistics.get("likeCount", "N/A"),
            "Dislike Count": "Not available",
            "Comment Count": statistics.get("commentCount", "N/A"),
            "Privacy Status": status.get("privacyStatus", "N/A")
        }

        video_data.append(video_info)

df = pd.DataFrame(video_data)

df.to_csv(
    "freecodecamp_youtube_data.csv",
    index=False,
    encoding="utf-8-sig"
)

df.to_excel(
    "freecodecamp_youtube_data.xlsx",
    index=False
)

print("\n========================================")
print("DATA COLLECTION COMPLETED")
print("========================================")

print(f"Total videos saved: {len(df)}")

print("\nFiles created:")
print("1. freecodecamp_youtube_data.csv")
print("2. freecodecamp_youtube_data.xlsx")

print("\nFirst 5 videos:")
print(df.head())