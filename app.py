import streamlit as st
import altair as alt
import importlib
import preprocessor
import helper
import pandas as pd

# Ensure latest module code is always loaded
importlib.reload(preprocessor)
importlib.reload(helper)

st.set_page_config(
    page_title="ChatScape | WhatsApp Analyzer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="auto"
)

st.sidebar.title("CHATSCAPE")
st.sidebar.caption("Conversation intelligence")
st.sidebar.badge("LOCAL & PRIVATE", icon=":material/lock:", color="green")

uploaded_file = st.sidebar.file_uploader("Upload WhatsApp Chat (.txt)", type=["txt"])

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    
    df = preprocessor.preprocess(data)

    # Clean user list
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Select User / Scope", user_list)

    # Interactive Date Range Filter
    min_date = df['date'].min().date()
    max_date = df['date'].max().date()
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("📅 Date Range Filter")
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_date, end_date = date_range
        mask = (df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)
        filtered_df = df.loc[mask]
    else:
        filtered_df = df

    btn_clicked = st.sidebar.button(
        "Analyze conversation",
        type="primary",
        icon=":material/auto_awesome:",
        width="stretch"
    )

    if btn_clicked:
        st.session_state["analyzed"] = True

    if st.session_state.get("analyzed", False):
        if filtered_df.empty:
            st.info("No messages match these filters. Choose a wider date range or another participant.")
            st.stop()

        first_dt = filtered_df['date'].min()
        last_dt = filtered_df['date'].max()
        duration = last_dt - first_dt
        d_days = duration.days
        d_hours = duration.seconds // 3600
        d_mins = (duration.seconds % 3600) // 60

        with st.container(border=True):
            st.badge("CONVERSATION SNAPSHOT", icon=":material/insights:", color="blue")
            st.title(f"{selected_user}: your chat, decoded", icon=":material/forum:")
            st.caption("A private, at-a-glance view of the people, patterns, and moments in your conversation.")
            with st.container(horizontal=True, wrap=True):
                st.metric(
                    "First message",
                    first_dt.strftime("%d %b %Y"),
                    first_dt.strftime("%I:%M %p"),
                    border=True
                )
                st.metric(
                    "Latest message",
                    last_dt.strftime("%d %b %Y"),
                    last_dt.strftime("%I:%M %p"),
                    border=True
                )
                st.metric(
                    "Conversation span",
                    f"{d_days}d {d_hours}h",
                    f"{d_mins}m",
                    border=True
                )
                st.metric("Messages in view", f"{filtered_df.shape[0]:,}", border=True)

        summary_bullets = helper.generate_text_summary(selected_user, filtered_df)

        common_words_df = helper.most_common_words(selected_user, filtered_df)
        top_word_display = common_words_df.iloc[0]['Word'] if not common_words_df.empty else "N/A"
        top_word_count = common_words_df.iloc[0]['Count'] if not common_words_df.empty else 0

        dashboard_sections = [
            ":material/dashboard: Overview",
            ":material/chat: History",
            ":material/timeline: Activity",
            ":material/groups: People",
            ":material/emoji_objects: Words & emoji",
            ":material/link: Links",
            ":material/search: Keywords"
        ]
        selected_section = st.segmented_control(
            "Dashboard sections",
            options=dashboard_sections,
            default=dashboard_sections[0],
            label_visibility="collapsed",
            wrap=True,
            key="dashboard_section"
        )

        # -------------------------------------------------------------
        # OVERVIEW: CHAT VOLUME & VIBE
        # -------------------------------------------------------------
        if selected_section == dashboard_sections[0]:
            st.header("Your conversation at a glance", icon=":material/space_dashboard:")
            with st.container(border=True):
                st.subheader("The story so far", icon=":material/auto_awesome:")
                for bullet in summary_bullets:
                    st.markdown(f"- {bullet}")

            st.subheader("Conversation pulse", icon=":material/query_stats:")
            st.caption("Here are the core numbers describing the size, volume, and top vocabulary of your chat:")
            num_messages, words, num_media, num_links = helper.fetch_stats(selected_user, filtered_df)

            with st.container(horizontal=True, wrap=True):
                st.metric("Messages", f"{num_messages:,}", help="Total text messages in this conversation", border=True)
                st.metric("Words", f"{words:,}", help="Total words across all text messages", border=True)
                st.metric("Media shared", f"{num_media:,}", help="Photos, videos, stickers, and voice notes", border=True)
                st.metric("Links shared", f"{num_links:,}", help="Total website URLs shared", border=True)
                st.metric("Top word", f"'{top_word_display}'", f"{top_word_count:,} times", border=True)

            avg_w = round(words / num_messages, 1) if num_messages > 0 else 0
            st.caption(
                f"ℹ️ **What this means in plain English**: "
                f"Participants sent an average of **{avg_w} words per message**. "
                f"Along with text, **{num_media:,} media files** (photos/videos) and **{num_links:,} links** were shared. "
                f"The single most repeated conversation word was '**{top_word_display}**'."
            )

            st.subheader("Chat vibe & tone", icon=":material/mood:")
            st.caption("Measures apologies, gratitude, humor, and curiosity in your conversation:")
            fun_stats, user_sorry_df = helper.fun_word_stats(selected_user, filtered_df)

            with st.container(horizontal=True, wrap=True):
                st.metric("Apologies", f"{fun_stats['sorry']:,}", help="Sorry, sry, maaf, apologize", border=True)
                st.metric("Gratitude", f"{fun_stats['thanks']:,}", help="Thanks, shukriya, dhanyawad", border=True)
                st.metric("Laughter", f"{fun_stats['laugh']:,}", help="Haha, lol, lmao, rofl, hehe", border=True)
                st.metric("Affection", f"{fun_stats['love']:,}", help="Love, pyar, miss you", border=True)
                st.metric("Questions", f"{fun_stats['questions']:,}", help="Total question marks sent", border=True)

            st.caption(
                f"ℹ️ **Tone Explanation**: "
                f"This conversation shows **{fun_stats['sorry']:,} apologies** ('sorry'), "
                f"**{fun_stats['thanks']:,} expressions of thanks**, "
                f"**{fun_stats['laugh']:,} laughing moments**, and "
                f"**{fun_stats['questions']:,} questions asked**."
            )

            st.subheader("Activity dashboard", icon=":material/monitoring:")
            trend_col, rhythm_col = st.columns(2, gap="medium", wrap=True)
            with trend_col:
                with st.container(border=True):
                    st.markdown("**Monthly conversation rhythm**")
                    monthly_data = helper.monthly_timeline(selected_user, filtered_df)
                    chart_style = st.segmented_control(
                        "Chart style",
                        ["Area", "Line", "Bars"],
                        default="Area",
                        key="overview_chart_style"
                    )
                    if monthly_data.empty:
                        st.info("There is no monthly activity to chart in this date range.")
                    elif chart_style == "Line":
                        st.line_chart(monthly_data, color="#63B3ED", height=260)
                    elif chart_style == "Bars":
                        st.bar_chart(monthly_data, color="#B197FC", height=260)
                    else:
                        st.area_chart(monthly_data, color="#38D9A9", height=260)

            with rhythm_col:
                with st.container(border=True):
                    if selected_user == "Overall":
                        st.markdown("**Who keeps the conversation moving?**")
                        busy_users, user_percent = helper.most_busy_users(filtered_df)
                        if user_percent.empty:
                            st.info("No participant messages are available for this date range.")
                        else:
                            if len(user_percent) > 1:
                                participant_limit = st.slider(
                                    "Participants shown",
                                    min_value=1,
                                    max_value=min(10, len(user_percent)),
                                    value=min(5, len(user_percent)),
                                    key="overview_participant_limit"
                                )
                            else:
                                participant_limit = 1
                            st.bar_chart(
                                busy_users.head(participant_limit),
                                horizontal=True,
                                color="#B197FC",
                                height=260
                            )
                    else:
                        st.markdown("**Your busiest days**")
                        week_data = helper.week_activity_map(selected_user, filtered_df)
                        st.bar_chart(week_data, color="#FFD166", height=300)

            if selected_user == "Overall" and not user_percent.empty:
                with st.container(border=True):
                    st.markdown("**Who contributed to the conversation?**")
                    st.caption("Each slice shows a participant's share of messages in the selected date range.")
                    share_data = user_percent.head(5).rename(
                        columns={"User": "Participant", "Percentage (%)": "Share"}
                    ).copy()
                    if len(user_percent) > 5:
                        share_data.loc[len(share_data)] = {
                            "Participant": "Others",
                            "Share": user_percent["Percentage (%)"].iloc[5:].sum()
                        }
                    share_data["LegendLabel"] = share_data.apply(
                        lambda row: f"{row['Participant']} ({row['Share']:.1f}%)",
                        axis=1
                    )

                    share_chart = alt.Chart(share_data).mark_arc(
                        innerRadius=72,
                        outerRadius=116,
                        cornerRadius=4
                    ).encode(
                        theta=alt.Theta("Share:Q", stack=True),
                        color=alt.Color(
                            "LegendLabel:N",
                            legend=alt.Legend(orient="bottom", title=None)
                        ),
                        tooltip=[
                            alt.Tooltip("Participant:N", title="Participant"),
                            alt.Tooltip("Share:Q", title="Message share (%)", format=".1f")
                        ]
                    )
                    dark_theme = st.context.theme.type == "dark"
                    center_value = alt.Chart(
                        pd.DataFrame({"label": ["100%"]})
                    ).mark_text(
                        size=24,
                        fontWeight="bold",
                        color="#EDF3F9" if dark_theme else "#182230",
                        dy=-8
                    ).encode(text="label:N")
                    center_caption = alt.Chart(
                        pd.DataFrame({"label": ["TOTAL SHARE"]})
                    ).mark_text(
                        size=10,
                        fontWeight="bold",
                        color="#AAB8C8" if dark_theme else "#64748B",
                        dy=16
                    ).encode(text="label:N")
                    st.altair_chart(
                        share_chart + center_value + center_caption,
                        width="stretch",
                        height=320
                    )

            # Sorry Leaderboard if group chat
            if selected_user == "Overall" and not user_sorry_df.empty:
                st.markdown("#### 🙇 Who Says 'Sorry' The Most?")
                scol1, scol2 = st.columns([2, 1], gap="medium", wrap=True)
                top_sorry_person = user_sorry_df.iloc[0]['User']
                top_sorry_val = user_sorry_df.iloc[0]['Sorry Count']
                with scol1:
                    st.bar_chart(user_sorry_df.set_index('User'), color="#FF8787")
                with scol2:
                    st.dataframe(user_sorry_df, width="stretch", hide_index=True)
                st.info(f"💡 **Apology Takeaway**: **{top_sorry_person}** is the most apologetic member with **{top_sorry_val:,} apologies**.")

        # -------------------------------------------------------------
        # TAB 2: CHAT HISTORY BETWEEN DATES
        # -------------------------------------------------------------
        elif selected_section == dashboard_sections[1]:
            st.header("Conversation history", icon=":material/chat:")
            st.caption(
                f"Read the actual WhatsApp messages sent between **{first_dt.strftime('%d %b %Y, %I:%M %p')}** "
                f"and **{last_dt.strftime('%d %b %Y, %I:%M %p')}**"
            )

            col_h1, col_h2 = st.columns([3, 1], gap="medium", wrap=True)
            with col_h1:
                hist_search = st.text_input("🔍 Filter messages by typing a word:", placeholder="e.g. hello, thanks, meeting...")
            with col_h2:
                display_mode = st.segmented_control(
                    "Display style",
                    ["Chat log", "Table"],
                    default="Chat log"
                )

            chat_history_df = helper.get_chat_history(selected_user, filtered_df, search_term=hist_search)

            st.write(f"Showing **{chat_history_df.shape[0]:,} messages** matching your date filter.")

            # Download buttons for chat history
            csv_data = chat_history_df.to_csv(index=False).encode('utf-8')
            txt_lines = [f"[{row['Date & Time']}] {row['Sender']}: {row['Message']}" for _, row in chat_history_df.iterrows()]
            txt_data = "\n".join(txt_lines).encode('utf-8')

            dcol1, dcol2 = st.columns(2, gap="medium", wrap=True)
            with dcol1:
                st.download_button(
                    label="📥 Download Chat History as Text (.txt)",
                    data=txt_data,
                    file_name=f"chat_{selected_user}_{first_dt.strftime('%Y%m%d')}_{last_dt.strftime('%Y%m%d')}.txt",
                    mime="text/plain",
                    width="stretch"
                )
            with dcol2:
                st.download_button(
                    label="📥 Download Chat History as Excel/CSV (.csv)",
                    data=csv_data,
                    file_name=f"chat_{selected_user}_{first_dt.strftime('%Y%m%d')}_{last_dt.strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    width="stretch"
                )

            st.markdown("---")
            if display_mode == "Table":
                st.dataframe(chat_history_df, width="stretch", hide_index=True)
            else:
                max_display = st.selectbox(
                    "Messages to display",
                    [25, 50, 100, 200],
                    index=1,
                    key="history_display_limit"
                )
                for _, row in chat_history_df.head(max_display).iterrows():
                    with st.chat_message(str(row["Sender"])):
                        st.caption(f"🕒 {row['Date & Time']}")
                        st.write(str(row["Message"]))
                if chat_history_df.shape[0] > max_display:
                    st.info(f"Showing first {max_display} messages for smooth performance. Switch to 'Table View' or download the .txt file to view all {chat_history_df.shape[0]:,} messages.")

        # -------------------------------------------------------------
        # TAB 3: TIMELINES & PEAK HOURS
        # -------------------------------------------------------------
        elif selected_section == dashboard_sections[2]:
            st.header("Activity & rhythms", icon=":material/timeline:")
            st.subheader("Monthly activity")
            st.caption("Shows how message volume changed from month to month:")
            monthly_data = helper.monthly_timeline(selected_user, filtered_df)
            if not monthly_data.empty:
                busiest_month_label = monthly_data.idxmax()
                st.write(f"ℹ️ **What this means**: The busiest month of conversation was **{busiest_month_label}** with **{monthly_data.max():,} messages**.")
                st.area_chart(monthly_data, color="#38D9A9")
            else:
                st.info("No monthly timeline data available for the chosen date range.")

            st.subheader("Daily activity trend")
            st.caption("Shows message volume on every single day:")
            daily_data = helper.daily_timeline(selected_user, filtered_df)
            if not daily_data.empty:
                busiest_day_record = daily_data.idxmax().strftime('%d %b %Y')
                st.write(f"ℹ️ **What this means**: The single most active date was **{busiest_day_record}**, reaching an all-time record of **{daily_data.max():,} messages** in 24 hours.")
                st.line_chart(daily_data, color="#63B3ED")
            else:
                st.info("No daily data available for the chosen date range.")

            col_t1, col_t2 = st.columns(2, gap="medium", wrap=True)

            with col_t1:
                st.subheader("Peak chatting hours", icon=":material/schedule:")
                st.caption("Shows what time of day people chat most:")
                hourly_data = helper.hourly_activity(selected_user, filtered_df)
                peak_hour = hourly_data.idxmax()
                st.write(f"ℹ️ **What this means**: Conversation activity peaks at **{peak_hour}** ({hourly_data.max():,} messages).")
                st.bar_chart(hourly_data, color="#B197FC")

            with col_t2:
                st.subheader("Busiest day of the week", icon=":material/calendar_month:")
                st.caption("Shows which days of the week are most active:")
                week_data = helper.week_activity_map(selected_user, filtered_df)
                busiest_day = week_data.idxmax()
                st.write(f"ℹ️ **What this means**: **{busiest_day}** is the most active day of the week with **{week_data.max():,} messages**.")
                st.bar_chart(week_data, color="#FFD166")

        # -------------------------------------------------------------
        # TAB 4: MEMBER LEADERBOARD & COMPARISON
        # -------------------------------------------------------------
        elif selected_section == dashboard_sections[3]:
            if selected_user == "Overall":
                st.header("People & participation", icon=":material/groups:")
                st.subheader("Member activity leaderboard")
                busy_users, user_percent = helper.most_busy_users(filtered_df)
                top_user_name = user_percent.iloc[0]['User']
                top_user_pct = user_percent.iloc[0]['Percentage (%)']

                st.write(f"ℹ️ **What this means**: **{top_user_name}** talks the most in this chat, contributing **{top_user_pct}%** of all messages.")

                col_u1, col_u2 = st.columns(2, gap="medium", wrap=True)
                with col_u1:
                    st.write("**Top Active Participants**")
                    st.bar_chart(busy_users, horizontal=True, color="#38D9A9")
                with col_u2:
                    st.write("**Message Share Breakdown (%)**")
                    st.dataframe(user_percent, width="stretch", hide_index=True)

                st.subheader("Participant comparison", icon=":material/compare_arrows:")
                st.caption("Compares each member's habits: who writes long essays vs. who sends short texts, who shares photos, and who asks questions:")
                comparison_df = helper.user_comparison_stats(filtered_df)
                if not comparison_df.empty:
                    st.dataframe(comparison_df, width="stretch", hide_index=True)
            else:
                st.info(f"Leaderboard is available in 'Overall' scope. You are currently viewing **{selected_user}**.")

        # -------------------------------------------------------------
        # TAB 5: MOST COMMON WORDS & EMOJIS
        # -------------------------------------------------------------
        elif selected_section == dashboard_sections[4]:
            st.header("Words & reactions", icon=":material/emoji_objects:")
            st.subheader("Most common words")
            st.write(
                "💡 **How to understand this**: These are the words used most frequently across your chat. "
                "Common filler words (like *the, is, and, to, hai, ki, message deleted*) have been automatically "
                "filtered out so you see the real topics and vocabulary of your conversation!"
            )

            if not common_words_df.empty:
                # Highlight top 3 words with medals
                top_w1 = common_words_df.iloc[0]['Word']
                top_c1 = common_words_df.iloc[0]['Count']
                top_w2 = common_words_df.iloc[1]['Word'] if len(common_words_df) > 1 else ""
                top_c2 = common_words_df.iloc[1]['Count'] if len(common_words_df) > 1 else 0
                top_w3 = common_words_df.iloc[2]['Word'] if len(common_words_df) > 2 else ""
                top_c3 = common_words_df.iloc[2]['Count'] if len(common_words_df) > 2 else 0

                wcol1, wcol2, wcol3 = st.columns(3, gap="small", wrap=True)
                wcol1.metric("🥇 #1 Most Common Word", f"'{top_w1}'", f"{top_c1:,} times")
                if top_w2:
                    wcol2.metric("🥈 #2 Most Common Word", f"'{top_w2}'", f"{top_c2:,} times")
                if top_w3:
                    wcol3.metric("🥉 #3 Most Common Word", f"'{top_w3}'", f"{top_c3:,} times")

                st.markdown("#### Top 25 most frequent words")
                st.bar_chart(common_words_df.set_index('Word'), color="#B197FC")

                # Detailed ranking table
                ranking_df = common_words_df.copy()
                ranking_df.insert(0, 'Rank', [f"#{i+1}" for i in range(len(ranking_df))])
                ranking_df.rename(columns={'Count': 'Times Spoken'}, inplace=True)
                st.markdown("#### Word frequency ranking")
                st.dataframe(ranking_df, width="stretch", hide_index=True)
            else:
                st.info("No frequent words found.")

            st.subheader("Favorite emojis", icon=":material/mood:")
            st.write("💡 **How to understand this**: Shows the most popular emojis and emotional reactions in your chat:")
            emoji_df = helper.emoji_helper(selected_user, filtered_df)
            if not emoji_df.empty:
                top_em = emoji_df.iloc[0]['Emoji']
                top_em_cnt = emoji_df.iloc[0]['Count']
                st.write(f"ℹ️ **Emoji Insight**: The #1 favorite emoji is **{top_em}**, sent **{top_em_cnt:,} times**.")

                ecol1, ecol2 = st.columns([2, 1], gap="medium", wrap=True)
                with ecol1:
                    st.bar_chart(emoji_df.set_index('Emoji'), color="#FF8787")
                with ecol2:
                    emoji_table = emoji_df.copy()
                    emoji_table.insert(0, 'Rank', [f"#{i+1}" for i in range(len(emoji_table))])
                    emoji_table.rename(columns={'Count': 'Times Used'}, inplace=True)
                    st.dataframe(emoji_table, width="stretch", hide_index=True)
            else:
                st.info("No emojis detected in chat.")

        # -------------------------------------------------------------
        # TAB 6: ALL SHARED LINKS
        # -------------------------------------------------------------
        elif selected_section == dashboard_sections[5]:
            st.header("Links worth revisiting", icon=":material/link:")
            st.caption("Here is every web link, YouTube video, Instagram post, or document URL shared in your chat:")
            links_df, domain_counts, user_link_counts = helper.extract_all_links(selected_user, filtered_df)

            if not links_df.empty:
                st.write(
                    f"ℹ️ **What this means**: A total of **{links_df.shape[0]:,} links** were shared "
                    f"from **{links_df['Domain'].nunique():,} different websites/domains**."
                )

                col_l1, col_l2 = st.columns(2, gap="medium", wrap=True)
                with col_l1:
                    st.write("**Top Shared Websites / Domains**")
                    st.bar_chart(domain_counts, color="#63B3ED")

                with col_l2:
                    if selected_user == "Overall" and not user_link_counts.empty:
                        st.write("**Top Link Sharers**")
                        st.dataframe(user_link_counts, width="stretch", hide_index=True)
                    else:
                        st.write("**Domain Counts**")
                        domain_df = domain_counts.reset_index()
                        domain_df.columns = ['Domain', 'Links Count']
                        st.dataframe(domain_df, width="stretch", hide_index=True)

                st.subheader("🌐 Clickable Links Directory")
                st.caption("Click on any link in the URL column to open it directly in a new browser tab:")
                st.dataframe(
                    links_df,
                    column_config={
                        "URL": st.column_config.LinkColumn(
                            "URL (Click to Open)",
                            help="Click link to open in new tab",
                            validate=r"^https?://",
                            max_chars=120
                        )
                    },
                    width="stretch",
                    hide_index=True
                )
            else:
                st.info("No links or URLs were found in the selected chat messages.")

        # -------------------------------------------------------------
        # TAB 7: KEYWORD EXPLORER
        # -------------------------------------------------------------
        elif selected_section == dashboard_sections[6]:
            st.header("Explore a keyword", icon=":material/search:")
            st.write("Search for any word or phrase (e.g. *sorry*, *meeting*, *call*, *party*, *bhai*) to see text and frequency insights:")
            search_query = st.text_input("Enter a word or phrase to search", value="sorry")

            if search_query.strip():
                count, user_dist, preview = helper.search_keyword(search_query, selected_user, filtered_df)
                st.write(f"ℹ️ **Search Result in Text**: The word '**{search_query}**' was found **{count:,} times** in the selected chat messages.")

                if count > 0:
                    kcol1, kcol2 = st.columns([1, 2], gap="medium", wrap=True)
                    with kcol1:
                        if selected_user == "Overall" and not user_dist.empty:
                            top_search_user = user_dist.iloc[0]['User']
                            top_search_cnt = user_dist.iloc[0][f"Count of '{search_query}'"]
                            st.write(f"**Leader for '{search_query}'**: **{top_search_user}** ({top_search_cnt:,} times)")
                            st.dataframe(user_dist, width="stretch", hide_index=True)
                    with kcol2:
                        st.write(f"**Sample chat snippets containing '{search_query}':**")
                        st.dataframe(preview, width="stretch", hide_index=True)

        # Raw Data View
        with st.expander("🔍 View Raw Extracted Chat Data"):
            st.dataframe(filtered_df, width="stretch")
    else:
        with st.container(border=True):
            st.subheader("Your dashboard is ready")
            st.write("Choose a participant and date range in the sidebar, then analyze the conversation to reveal its insights.")
else:
    with st.container(border=True):
        st.badge("CHATSCAPE · WHATSAPP ANALYTICS", icon=":material/lock:", color="green")
        st.title("A better way to understand your conversations", icon=":material/forum:")
        st.write("Turn a WhatsApp export into a private, interactive story about your chats.")
        st.caption("Everything is analyzed locally on this device. Your chat is never uploaded to a cloud service.")
    st.subheader("Start in three steps", icon=":material/rocket_launch:")
    with st.container(horizontal=True, wrap=True):
        with st.container(border=True):
            st.markdown("**01 · Export**")
            st.caption("Export a WhatsApp conversation as a `.txt` file.")
        with st.container(border=True):
            st.markdown("**02 · Upload**")
            st.caption("Add the export using the uploader in the sidebar.")
        with st.container(border=True):
            st.markdown("**03 · Explore**")
            st.caption("Use the dashboard buttons to discover trends and moments.")