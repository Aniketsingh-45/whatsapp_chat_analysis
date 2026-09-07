import re
from collections import Counter
import pandas as pd

# Common Stopwords (English + Hindi/Hinglish chat words + WhatsApp system words)
STOP_WORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've",
    "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his',
    'himself', 'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself',
    'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom',
    'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be',
    'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a',
    'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at',
    'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during',
    'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on',
    'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when',
    'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other',
    'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too',
    'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should', "should've",
    'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn',
    "couldn't", 'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't",
    'haven', "haven't", 'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't",
    'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't",
    'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't",
    'hai', 'ye', 'bhi', 'kya', 'nahi', 'to', 'tha', 'thi', 'the', 'ko', 'ki', 'ka',
    'se', 'me', 'aur', 'par', 'ho', 'gaya', 'kar', 'raha', 'rahi', 'ok', 'okay', 'h',
    'bhai', 'ha', 'haa', 'ab', 'hum', 'aap', 'mera', 'meri', 'mere', 'media', 'omitted',
    'message', 'deleted', 'this', 'was', 'pm', 'am', 'http', 'https', 'www', 'com',
    'call', 'missed', 'voice', 'video', 'image', 'sticker', 'audio', 'contact', 'card',
    'null', 'nan', 'attached', 'view', 'once', 'doc', 'pdf', 'apk'
}


def fetch_stats(selected_user, df):
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    # 1. Total Messages
    num_messages = df.shape[0]

    # 2. Total Words
    words = []
    for message in df['message']:
        words.extend(message.split())

    # 3. Number of Media messages
    media_pattern = r'<Media omitted>|image omitted|video omitted|audio omitted|sticker omitted|Contact card omitted'
    num_media_messages = df[df['message'].str.contains(media_pattern, case=False, na=False)].shape[0]

    # 4. Number of Links shared
    url_pattern = r'https?://\S+|www\.\S+'
    links = []
    for message in df['message']:
        links.extend(re.findall(url_pattern, message))

    return num_messages, len(words), num_media_messages, len(links)


def fun_word_stats(selected_user, df):
    """Counts sorry, thanks, laugh, love, and question marks with user breakdowns."""
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    clean_df = df[df['user'] != 'group_notification'].copy()
    msg_lower = clean_df['message'].str.lower()

    # Regex patterns
    sorry_pattern = r'\b(sorry|sry|soory|maaf|apologize|apologies|shama)\b'
    thanks_pattern = r'\b(thank|thanks|thx|thnx|shukriya|dhanyawad|ty)\b'
    laugh_pattern = r'\b(haha|hahaha|hahahaha|lol|lmao|rofl|hehe|hehehe|xd)\b'
    love_pattern = r'\b(love|pyar|pyaar|miss you|ily)\b'

    sorry_matches = msg_lower.str.count(sorry_pattern).sum()
    thanks_matches = msg_lower.str.count(thanks_pattern).sum()
    laugh_matches = msg_lower.str.count(laugh_pattern).sum()
    love_matches = msg_lower.str.count(love_pattern).sum()
    question_matches = clean_df['message'].str.count(r'\?').sum()

    stats = {
        'sorry': int(sorry_matches),
        'thanks': int(thanks_matches),
        'laugh': int(laugh_matches),
        'love': int(love_matches),
        'questions': int(question_matches)
    }

    # User sorry breakdown
    user_sorry_df = pd.DataFrame()
    if clean_df['user'].nunique() > 1:
        clean_df['sorry_count'] = msg_lower.str.count(sorry_pattern)
        grouped = clean_df.groupby('user')['sorry_count'].sum().reset_index()
        user_sorry_df = grouped[grouped['sorry_count'] > 0].sort_values(by='sorry_count', ascending=False)
        user_sorry_df.columns = ['User', 'Sorry Count']

    return stats, user_sorry_df


def most_common_words(selected_user, df):
    """Filters out noise/stopwords and returns top 25 most frequent vocabulary words."""
    if selected_user != 'Overall' and selected_user != 'All':
        clean_df = df[df['user'] == selected_user].copy()
    else:
        clean_df = df[df['user'] != 'group_notification'].copy()

    media_pattern = r'<Media omitted>|image omitted|video omitted|audio omitted|sticker omitted|Contact card omitted|This message was deleted'
    clean_df = clean_df[~clean_df['message'].str.contains(media_pattern, case=False, na=False)]

    words = []
    for message in clean_df['message']:
        # Remove URLs before splitting words
        msg_no_urls = re.sub(r'https?://\S+|www\.\S+', '', message)
        for word in msg_no_urls.lower().split():
            clean_word = re.sub(r'[^\w\s]', '', word).strip()
            if clean_word and clean_word not in STOP_WORDS and len(clean_word) > 1 and not clean_word.isdigit():
                words.append(clean_word)

    most_common_df = pd.DataFrame(Counter(words).most_common(25), columns=['Word', 'Count'])
    return most_common_df


def generate_text_summary(selected_user, df):
    """Generates detailed, plain-English text bullet points highlighting key insights."""
    if selected_user != 'Overall' and selected_user != 'All':
        clean_target = df[df['user'] == selected_user].copy()
    else:
        clean_target = df[df['user'] != 'group_notification'].copy()

    if clean_target.empty:
        return ["No messages found for the selected user/scope."]

    total_msgs = clean_target.shape[0]
    total_words = sum(len(msg.split()) for msg in clean_target['message'])
    avg_words = round(total_words / total_msgs, 1) if total_msgs > 0 else 0

    min_date = clean_target['date'].min()
    max_date = clean_target['date'].max()
    duration_days = max(1, (max_date.date() - min_date.date()).days + 1)
    msgs_per_day = round(total_msgs / duration_days, 1)

    # Media & Links
    media_pattern = r'<Media omitted>|image omitted|video omitted|audio omitted|sticker omitted|Contact card omitted'
    media_count = clean_target[clean_target['message'].str.contains(media_pattern, case=False, na=False)].shape[0]
    links_count = sum(len(re.findall(r'https?://\S+|www\.\S+', msg)) for msg in clean_target['message'])

    # Hourly & Peak
    hourly = clean_target['date'].dt.hour.value_counts()
    peak_hour_num = hourly.idxmax() if not hourly.empty else 12
    peak_hour_str = pd.to_datetime(f"{peak_hour_num}:00", format="%H:%M").strftime("%I %p").lstrip('0')
    peak_hour_msgs = hourly.max() if not hourly.empty else 0

    if 22 <= peak_hour_num or peak_hour_num <= 4:
        vibe_habit = "🦉 **Night Owl Pattern**: Chatting activity peaks late at night."
    elif 5 <= peak_hour_num <= 11:
        vibe_habit = "🌅 **Early Bird Pattern**: Most conversations occur in the morning."
    elif 12 <= peak_hour_num <= 17:
        vibe_habit = "☀️ **Afternoon Active**: Chatting activity peaks in the afternoon."
    else:
        vibe_habit = "🌆 **Evening Chatter**: Activity concentrates during evening hours."

    day_counts = clean_target['date'].dt.day_name().value_counts()
    busiest_day = day_counts.idxmax() if not day_counts.empty else "N/A"

    # Fun words
    msg_lower = clean_target['message'].str.lower()
    sorry_pattern = r'\b(sorry|sry|soory|maaf|apologize|apologies|shama)\b'
    thanks_pattern = r'\b(thank|thanks|thx|thnx|shukriya|dhanyawad|ty)\b'
    laugh_pattern = r'\b(haha|hahaha|hahahaha|lol|lmao|rofl|hehe|hehehe|xd)\b'

    sorry_count = int(msg_lower.str.count(sorry_pattern).sum())
    thanks_count = int(msg_lower.str.count(thanks_pattern).sum())
    laugh_count = int(msg_lower.str.count(laugh_pattern).sum())
    question_count = int(clean_target['message'].str.count(r'\?').sum())

    sorted_df = clean_target.sort_values('date')
    first_msg_time = sorted_df.iloc[0]['date'].strftime('%A, %d %B %Y at %I:%M:%S %p')
    first_msg_user = sorted_df.iloc[0]['user']
    last_msg_time = sorted_df.iloc[-1]['date'].strftime('%A, %d %B %Y at %I:%M:%S %p')
    last_msg_user = sorted_df.iloc[-1]['user']

    time_diff = sorted_df.iloc[-1]['date'] - sorted_df.iloc[0]['date']
    diff_days = time_diff.days
    diff_hours = (time_diff.seconds) // 3600
    diff_minutes = (time_diff.seconds % 3600) // 60

    # Top word
    words_df = most_common_words(selected_user, clean_target)
    top_word_text = ""
    if not words_df.empty:
        top_w = words_df.iloc[0]['Word']
        top_w_cnt = words_df.iloc[0]['Count']
        top_word_text = f"🔤 **#1 Most Common Word**: The most spoken word in this chat is '**{top_w}**' (repeated **{top_w_cnt:,} times**)."

    bullets = [
        f"📅 **Conversation Start (Date & Time)**: **{first_msg_time}** (First message sent by **{first_msg_user}**).",
        f"📅 **Conversation End (Date & Time)**: **{last_msg_time}** (Latest message sent by **{last_msg_user}**).",
        f"⏳ **Active Timespan**: Spanning **{diff_days} days, {diff_hours} hours, and {diff_minutes} minutes** ({duration_days:,} calendar days), with an average of **{msgs_per_day:,} messages/day**.",
        f"💬 **Message Volume**: A total of **{total_msgs:,} messages** and **{total_words:,} words** were recorded."
    ]

    if top_word_text:
        bullets.append(top_word_text)

    if selected_user == "Overall":
        user_counts = clean_target['user'].value_counts()
        if not user_counts.empty:
            top_user = user_counts.index[0]
            top_user_msgs = user_counts.iloc[0]
            top_user_pct = round((top_user_msgs / total_msgs) * 100, 1)
            bullets.append(f"👑 **Most Active Member**: **{top_user}** leads the chat with **{top_user_msgs:,} messages** (**{top_user_pct}%** of all messages).")

        clean_target['word_count'] = clean_target['message'].apply(lambda x: len(x.split()))
        user_avg_words = clean_target.groupby('user')['word_count'].mean().round(1)
        if not user_avg_words.empty:
            storyteller = user_avg_words.idxmax()
            storyteller_words = user_avg_words.max()
            bullets.append(f"✍️ **The Storyteller**: **{storyteller}** writes the longest messages on average (**{storyteller_words} words/message**). Group average is **{avg_words} words/message**.")

        clean_target['sorry_cnt'] = msg_lower.str.count(sorry_pattern)
        sorry_by_user = clean_target.groupby('user')['sorry_cnt'].sum()
        if not sorry_by_user.empty and sorry_by_user.max() > 0:
            sorry_champ = sorry_by_user.idxmax()
            sorry_champ_count = int(sorry_by_user.max())
            bullets.append(f"🙏 **Apology Leader**: **{sorry_champ}** said 'sorry' the most (**{sorry_champ_count:,} times** out of {sorry_count:,} total apologies).")
    else:
        bullets.append(f"✍️ **Message Style**: **{selected_user}** writes an average of **{avg_words} words per message**.")
        bullets.append(f"🙏 **Apologies**: **{selected_user}** apologized **{sorry_count:,} times**.")

    bullets.append(f"🕒 **Peak Hour & Busiest Day**: Peak chatter occurs around **{peak_hour_str}** ({peak_hour_msgs:,} messages). The busiest day is **{busiest_day}**.")
    bullets.append(vibe_habit)
    bullets.append(f"📷 **Media & Links**: Exchanged **{media_count:,} media files** (photos/videos/stickers) and **{links_count:,} links**.")
    bullets.append(f"🎭 **Chat Mood**: Recorded **{laugh_count:,} laughs** (lol/haha), **{thanks_count:,} thank-yous**, and **{question_count:,} questions**.")

    return bullets


def get_chat_history(selected_user, df, search_term=""):
    """Returns chronologically sorted chat history between the dates with optional search."""
    if selected_user != 'Overall' and selected_user != 'All':
        clean_target = df[df['user'] == selected_user].copy()
    else:
        clean_target = df[df['user'] != 'group_notification'].copy()

    clean_target = clean_target.sort_values('date')

    if search_term and search_term.strip():
        clean_target = clean_target[clean_target['message'].str.contains(re.escape(search_term.strip()), case=False, na=False)]

    history_df = clean_target[['date', 'user', 'message']].copy()
    history_df['Date & Time'] = history_df['date'].dt.strftime('%d %b %Y, %I:%M:%S %p')
    history_df.rename(columns={'user': 'Sender', 'message': 'Message'}, inplace=True)

    return history_df[['Date & Time', 'Sender', 'Message']]


def user_comparison_stats(df):
    """Provides comparative metrics across all chat participants."""
    clean_df = df[df['user'] != 'group_notification'].copy()
    if clean_df.empty:
        return pd.DataFrame()

    msg_lower = clean_df['message'].str.lower()
    clean_df['word_count'] = clean_df['message'].apply(lambda x: len(x.split()))
    clean_df['sorry_count'] = msg_lower.str.count(r'\b(sorry|sry|soory|maaf|apologize)\b')
    media_pattern = r'<Media omitted>|image omitted|video omitted|audio omitted|sticker omitted|Contact card omitted'
    clean_df['is_media'] = clean_df['message'].str.contains(media_pattern, case=False, na=False).astype(int)
    clean_df['questions'] = clean_df['message'].str.count(r'\?')

    summary = clean_df.groupby('user').agg(
        Total_Messages=('message', 'count'),
        Total_Words=('word_count', 'sum'),
        Media_Shared=('is_media', 'sum'),
        Sorry_Count=('sorry_count', 'sum'),
        Questions=('questions', 'sum')
    ).reset_index()

    summary['Avg_Words_per_Msg'] = (summary['Total_Words'] / summary['Total_Messages']).round(1)
    summary.sort_values(by='Total_Messages', ascending=False, inplace=True)
    summary.columns = ['User', 'Messages', 'Words', 'Media', 'Sorrys', 'Questions (?)', 'Avg Words/Msg']
    return summary


def hourly_activity(selected_user, df):
    """Returns message counts by hour of the day (00:00 to 23:00)."""
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    hour_counts = df['date'].dt.hour.value_counts().reindex(range(24)).fillna(0).astype(int)
    labels = [pd.to_datetime(f"{h}:00", format="%H:%M").strftime("%I %p").lstrip('0') for h in range(24)]
    hour_counts.index = labels
    hour_counts.name = "Messages"
    return hour_counts


def most_busy_users(df):
    clean_df = df[df['user'] != 'group_notification']
    user_counts = clean_df['user'].value_counts().head(10)
    user_counts.name = "Messages"
    total_messages = clean_df.shape[0] if clean_df.shape[0] > 0 else 1
    user_percent = round((clean_df['user'].value_counts() / total_messages) * 100, 2).reset_index()
    user_percent.columns = ['User', 'Percentage (%)']
    return user_counts, user_percent


def monthly_timeline(selected_user, df):
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    temp_df = df.copy()
    temp_df['month_num'] = temp_df['date'].dt.month
    timeline = temp_df.groupby(['year', 'month_num', 'month'])['message'].count().reset_index()

    timeline.sort_values(by=['year', 'month_num'], inplace=True)
    timeline['time'] = timeline['month'] + " " + timeline['year'].astype(str)

    chart_data = timeline.set_index('time')['message']
    chart_data.name = "Messages"
    return chart_data


def daily_timeline(selected_user, df):
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    temp_df = df.copy()
    temp_df['only_date'] = temp_df['date'].dt.date
    daily = temp_df.groupby('only_date')['message'].count().reset_index()
    daily.sort_values(by='only_date', inplace=True)

    chart_data = daily.set_index('only_date')['message']
    chart_data.name = "Messages"
    return chart_data


def week_activity_map(selected_user, df):
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    day_counts = df['date'].dt.day_name().value_counts().reindex(order).fillna(0)
    day_counts.name = "Messages"
    return day_counts


def month_activity_map(selected_user, df):
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    months_order = ['January', 'February', 'March', 'April', 'May', 'June',
                    'July', 'August', 'September', 'October', 'November', 'December']
    month_counts = df['month'].value_counts().reindex(months_order).fillna(0)
    month_counts.name = "Messages"
    return month_counts


def search_keyword(keyword, selected_user, df):
    """Searches for any specific keyword and returns counts, user distribution, and preview."""
    if not keyword or not keyword.strip():
        return 0, pd.DataFrame(), pd.DataFrame()

    keyword = keyword.strip()
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    clean_df = df[df['user'] != 'group_notification'].copy()
    matches = clean_df[clean_df['message'].str.contains(re.escape(keyword), case=False, na=False)]

    total_count = matches.shape[0]
    user_counts = matches['user'].value_counts().reset_index()
    user_counts.columns = ['User', f"Count of '{keyword}'"]

    preview = matches[['date', 'user', 'message']].head(50).copy()
    preview['date'] = preview['date'].dt.strftime('%d %b %Y, %I:%M %p')
    preview.columns = ['Date & Time', 'User', 'Message']

    return total_count, user_counts, preview


def emoji_helper(selected_user, df):
    if selected_user != 'Overall' and selected_user != 'All':
        df = df[df['user'] == selected_user]

    emojis = []
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map
        "\U0001F1E0-\U0001F1FF"  # flags (iOS)
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\U0001F900-\U0001F9FF"  # supplemental symbols
        "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended-a
        "]+",
        flags=re.UNICODE
    )

    for message in df['message']:
        for char in message:
            if emoji_pattern.match(char):
                emojis.append(char)

    emoji_df = pd.DataFrame(Counter(emojis).most_common(15), columns=['Emoji', 'Count'])
    return emoji_df


def extract_all_links(selected_user, df):
    """Extracts all shared links with sender, timestamp, domain, and full URL."""
    if selected_user != 'Overall' and selected_user != 'All':
        clean_target = df[df['user'] == selected_user].copy()
    else:
        clean_target = df[df['user'] != 'group_notification'].copy()

    url_pattern = r'(https?://[^\s]+|www\.[^\s]+)'
    rows = []
    for _, row in clean_target.iterrows():
        matches = re.findall(url_pattern, row['message'])
        for url in matches:
            clean_url = url.rstrip('.,);!?]"\'')
            if not clean_url.startswith('http://') and not clean_url.startswith('https://'):
                full_url = 'https://' + clean_url
            else:
                full_url = clean_url

            domain_match = re.search(r'(?:https?://)?(?:www\.)?([^/]+)', clean_url)
            domain = domain_match.group(1).lower() if domain_match else "other"

            rows.append({
                'Date & Time': row['date'].strftime('%d %b %Y, %I:%M %p'),
                'User': row['user'],
                'Domain': domain,
                'URL': full_url
            })

    if rows:
        links_df = pd.DataFrame(rows)
        domain_counts = links_df['Domain'].value_counts().head(10)
        domain_counts.name = "Links Count"
        user_link_counts = links_df['User'].value_counts().reset_index()
        user_link_counts.columns = ['User', 'Links Shared']
    else:
        links_df = pd.DataFrame(columns=['Date & Time', 'User', 'Domain', 'URL'])
        domain_counts = pd.Series(dtype=int)
        user_link_counts = pd.DataFrame(columns=['User', 'Links Shared'])

    return links_df, domain_counts, user_link_counts
