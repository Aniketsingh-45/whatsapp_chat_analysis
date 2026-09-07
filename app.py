import streamlit as st
import importlib
import preprocessor
import helper
import pandas as pd

# Ensure latest module code is always loaded
importlib.reload(preprocessor)
importlib.reload(helper)

st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.sidebar.title("💬 WhatsApp Analyzer")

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

    btn_clicked = st.sidebar.button("🚀 Analyze Chat", width="stretch")

    if btn_clicked or 'analyzed' in st.session_state:
        st.session_state['analyzed'] = True

        st.title(f"📊 Chat Analysis & Insights: {selected_user}")

        # -------------------------------------------------------------
        # EXACT CHAT DATE & TIME IN TEXT
        # -------------------------------------------------------------
        first_dt = filtered_df['date'].min()
        last_dt = filtered_df['date'].max()
        duration = last_dt - first_dt
        d_days = duration.days
        d_hours = duration.seconds // 3600
        d_mins = (duration.seconds % 3600) // 60

        st.info(
            f"🕒 **Chat Timeline in Text**:\n\n"
            f"• **Started On**: **{first_dt.strftime('%A, %d %B %Y at %I:%M:%S %p')}**\n\n"
            f"• **Ended On**: **{last_dt.strftime('%A, %d %B %Y at %I:%M:%S %p')}**\n\n"
            f"• **Total Duration Between Dates**: **{d_days} days, {d_hours} hours, and {d_mins} minutes** ({filtered_df.shape[0]:,} messages analyzed)"
        )

        # -------------------------------------------------------------
        # HOW TO UNDERSTAND THIS DASHBOARD (BEGINNER-FRIENDLY GUIDE)
        # -------------------------------------------------------------
        with st.expander("💡 Click here for a quick guide on how to understand this dashboard"):
            st.markdown(
                """
                Welcome! This dashboard analyzes your WhatsApp conversation and explains the results in plain English:
                * **📊 Overview & Fun Vibe**: See message counts, word counts, and fun metrics like who apologizes ('sorry') or laughs ('haha/lol') the most.
                * **📜 Chat History Between Dates**: Read the actual conversation like in WhatsApp, search messages, or download the chat transcript.
                * **📈 Timelines & Peak Hours**: Discover when you talked the most across months, days, and your 24-hour peak chatting hour (Night Owl vs. Early Bird).
                * **👥 Member Leaderboard**: See who talks the most and who writes long paragraphs vs. short replies.
                * **🔤 Most Common Words & Emojis**: Discover the top words people repeat and the favorite emojis used.
                * **🔗 Shared Links**: A clickable directory of every website link, YouTube video, or Instagram post shared.
                * **🔎 Keyword Explorer**: Search any custom word (like *call*, *party*, *bhai*) to see who said it and read the exact messages.
                """
            )

        # -------------------------------------------------------------
        # EXECUTIVE WRITTEN TEXT SUMMARY
        # -------------------------------------------------------------
        st.markdown("### 📝 Written Summary & Key Takeaways")
        summary_bullets = helper.generate_text_summary(selected_user, filtered_df)
        
        summary_html = "<div style='background-color: rgba(28, 131, 225, 0.08); padding: 18px 22px; border-radius: 10px; border-left: 5px solid #1C83E1; margin-bottom: 20px;'>"
        for bullet in summary_bullets:
            summary_html += f"<p style='margin: 6px 0; font-size: 15px; line-height: 1.5;'>• {bullet}</p>"
        summary_html += "</div>"
        st.markdown(summary_html, unsafe_allow_html=True)

        # Fetch common words for top metrics
        common_words_df = helper.most_common_words(selected_user, filtered_df)
        top_word_display = common_words_df.iloc[0]['Word'] if not common_words_df.empty else "N/A"
        top_word_count = common_words_df.iloc[0]['Count'] if not common_words_df.empty else 0

        # Tabs for detailed views
        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "📊 Overview & Fun Vibe",
            "📜 Chat History Between Dates",
            "📈 Timelines & Peak Hours",
            "👥 Member Leaderboard",
            "🔤 Most Common Words & Emojis",
            "🔗 Shared Links",
            "🔎 Keyword Explorer"
        ])

        # -------------------------------------------------------------
        # TAB 1: OVERVIEW & FUN VIBE
        # -------------------------------------------------------------
        with tab1:
            st.subheader("📌 Key Numerical Highlights")
            st.caption("Here are the core numbers describing the size, volume, and top vocabulary of your chat:")
            num_messages, words, num_media, num_links = helper.fetch_stats(selected_user, filtered_df)

            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("💬 Total Messages", f"{num_messages:,}", help="Total text messages sent in this conversation")
            col2.metric("📝 Total Words", f"{words:,}", help="Total words across all text messages")
            col3.metric("📷 Media Shared", f"{num_media:,}", help="Total photos, videos, stickers, and voice notes")
            col4.metric("🔗 Links Shared", f"{num_links:,}", help="Total website URLs shared")
            col5.metric("🔤 Top Word", f"'{top_word_display}'", f"{top_word_count:,} times", help="The #1 most frequently spoken word")

            avg_w = round(words / num_messages, 1) if num_messages > 0 else 0
            st.write(
                f"ℹ️ **What this means in plain English**: "
                f"Participants sent an average of **{avg_w} words per message**. "
                f"Along with text, **{num_media:,} media files** (photos/videos) and **{num_links:,} links** were shared. "
                f"The single most repeated conversation word was '**{top_word_display}**'."
            )

            st.markdown("---")
            st.subheader("🎭 Chat Vibe & Politeness Meter")
            st.caption("Measures apologies, gratitude, humor, and curiosity in your conversation:")
            fun_stats, user_sorry_df = helper.fun_word_stats(selected_user, filtered_df)

            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("🙏 'Sorry' Count", f"{fun_stats['sorry']:,}", help="Apologies: sorry, sry, maaf, apologize")
            m2.metric("🤝 'Thank You' Count", f"{fun_stats['thanks']:,}", help="Gratitude: thank you, thanks, shukriya, dhanyawad")
            m3.metric("😂 Laughter (LOL/Haha)", f"{fun_stats['laugh']:,}", help="Humor: haha, lol, lmao, rofl, hehe")
            m4.metric("❤️ Love / Affection", f"{fun_stats['love']:,}", help="Affection: love, pyar, miss you")
            m5.metric("❓ Questions Asked", f"{fun_stats['questions']:,}", help="Total question marks (?) sent")

            st.write(
                f"ℹ️ **Tone Explanation**: "
                f"This conversation shows **{fun_stats['sorry']:,} apologies** ('sorry'), "
                f"**{fun_stats['thanks']:,} expressions of thanks**, "
                f"**{fun_stats['laugh']:,} laughing moments**, and "
                f"**{fun_stats['questions']:,} questions asked**."
            )

            # Sorry Leaderboard if group chat
            if selected_user == "Overall" and not user_sorry_df.empty:
                st.markdown("#### 🙇 Who Says 'Sorry' The Most?")
                scol1, scol2 = st.columns([2, 1])
                top_sorry_person = user_sorry_df.iloc[0]['User']
                top_sorry_val = user_sorry_df.iloc[0]['Sorry Count']
                with scol1:
                    st.bar_chart(user_sorry_df.set_index('User'))
                with scol2:
                    st.dataframe(user_sorry_df, width="stretch", hide_index=True)
                st.info(f"💡 **Apology Takeaway**: **{top_sorry_person}** is the most apologetic member with **{top_sorry_val:,} apologies**.")

        # -------------------------------------------------------------
        # TAB 2: CHAT HISTORY BETWEEN DATES
        # -------------------------------------------------------------
        with tab2:
            st.subheader("📜 Chat History Between Dates")
            st.caption(
                f"Read the actual WhatsApp messages sent between **{first_dt.strftime('%d %b %Y, %I:%M %p')}** "
                f"and **{last_dt.strftime('%d %b %Y, %I:%M %p')}**"
            )

            col_h1, col_h2 = st.columns([3, 1])
            with col_h1:
                hist_search = st.text_input("🔍 Filter messages by typing a word:", placeholder="e.g. hello, thanks, meeting...")
            with col_h2:
                display_mode = st.radio("Display Style:", ["💬 Chat Log View", "📋 Table View"], horizontal=True)

            chat_history_df = helper.get_chat_history(selected_user, filtered_df, search_term=hist_search)

            st.write(f"Showing **{chat_history_df.shape[0]:,} messages** matching your date filter.")

            # Download buttons for chat history
            csv_data = chat_history_df.to_csv(index=False).encode('utf-8')
            txt_lines = [f"[{row['Date & Time']}] {row['Sender']}: {row['Message']}" for _, row in chat_history_df.iterrows()]
            txt_data = "\n".join(txt_lines).encode('utf-8')

            dcol1, dcol2 = st.columns(2)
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
            if display_mode == "📋 Table View":
                st.dataframe(chat_history_df, width="stretch", hide_index=True)
            else:
                max_display = 200
                st.caption(f"Showing up to {max_display} messages in scrollable view:")
                chat_container = st.container(height=520)
                with chat_container:
                    for _, row in chat_history_df.head(max_display).iterrows():
                        st.markdown(
                            f"<div style='margin-bottom: 10px; padding: 8px 12px; background: rgba(128, 128, 128, 0.08); border-radius: 8px; border-left: 3px solid #25D366;'>"
                            f"<span style='font-size: 11px; opacity: 0.7;'>🕒 {row['Date & Time']}</span><br>"
                            f"<strong>{row['Sender']}</strong>: {row['Message']}"
                            f"</div>",
                            unsafe_allow_html=True
                        )
                if chat_history_df.shape[0] > max_display:
                    st.info(f"Showing first {max_display} messages for smooth performance. Switch to 'Table View' or download the .txt file to view all {chat_history_df.shape[0]:,} messages.")

        # -------------------------------------------------------------
        # TAB 3: TIMELINES & PEAK HOURS
        # -------------------------------------------------------------
        with tab3:
            st.subheader("📈 Monthly Activity")
            st.caption("Shows how message volume changed from month to month:")
            monthly_data = helper.monthly_timeline(selected_user, filtered_df)
            if not monthly_data.empty:
                busiest_month_label = monthly_data.idxmax()
                st.write(f"ℹ️ **What this means**: The busiest month of conversation was **{busiest_month_label}** with **{monthly_data.max():,} messages**.")
                st.line_chart(monthly_data)
            else:
                st.info("No monthly timeline data available for the chosen date range.")

            st.subheader("📅 Daily Activity Trend")
            st.caption("Shows message volume on every single day:")
            daily_data = helper.daily_timeline(selected_user, filtered_df)
            if not daily_data.empty:
                busiest_day_record = daily_data.idxmax().strftime('%d %b %Y')
                st.write(f"ℹ️ **What this means**: The single most active date was **{busiest_day_record}**, reaching an all-time record of **{daily_data.max():,} messages** in 24 hours.")
                st.line_chart(daily_data)
            else:
                st.info("No daily data available for the chosen date range.")

            st.markdown("---")
            col_t1, col_t2 = st.columns(2)

            with col_t1:
                st.subheader("🕒 Peak Chatting Hours (24-Hour Cycle)")
                st.caption("Shows what time of day people chat most:")
                hourly_data = helper.hourly_activity(selected_user, filtered_df)
                peak_hour = hourly_data.idxmax()
                st.write(f"ℹ️ **What this means**: Conversation activity peaks at **{peak_hour}** ({hourly_data.max():,} messages).")
                st.bar_chart(hourly_data)

            with col_t2:
                st.subheader("🗓️ Busiest Day of the Week")
                st.caption("Shows which days of the week are most active:")
                week_data = helper.week_activity_map(selected_user, filtered_df)
                busiest_day = week_data.idxmax()
                st.write(f"ℹ️ **What this means**: **{busiest_day}** is the most active day of the week with **{week_data.max():,} messages**.")
                st.bar_chart(week_data)

        # -------------------------------------------------------------
        # TAB 4: MEMBER LEADERBOARD & COMPARISON
        # -------------------------------------------------------------
        with tab4:
            if selected_user == "Overall":
                st.subheader("🏆 Member Activity Leaderboard")
                busy_users, user_percent = helper.most_busy_users(filtered_df)
                top_user_name = user_percent.iloc[0]['User']
                top_user_pct = user_percent.iloc[0]['Percentage (%)']

                st.write(f"ℹ️ **What this means**: **{top_user_name}** talks the most in this chat, contributing **{top_user_pct}%** of all messages.")

                col_u1, col_u2 = st.columns(2)
                with col_u1:
                    st.write("**Top Active Participants**")
                    st.bar_chart(busy_users)
                with col_u2:
                    st.write("**Message Share Breakdown (%)**")
                    st.dataframe(user_percent, width="stretch", hide_index=True)

                st.markdown("---")
                st.subheader("📊 In-Depth Participant Comparison")
                st.caption("Compares each member's habits: who writes long essays vs. who sends short texts, who shares photos, and who asks questions:")
                comparison_df = helper.user_comparison_stats(filtered_df)
                if not comparison_df.empty:
                    st.dataframe(comparison_df, width="stretch", hide_index=True)
            else:
                st.info(f"Leaderboard is available in 'Overall' scope. You are currently viewing **{selected_user}**.")

        # -------------------------------------------------------------
        # TAB 5: MOST COMMON WORDS & EMOJIS
        # -------------------------------------------------------------
        with tab5:
            st.subheader("🔤 Most Common Words in Conversation")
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

                wcol1, wcol2, wcol3 = st.columns(3)
                wcol1.metric("🥇 #1 Most Common Word", f"'{top_w1}'", f"{top_c1:,} times")
                if top_w2:
                    wcol2.metric("🥈 #2 Most Common Word", f"'{top_w2}'", f"{top_c2:,} times")
                if top_w3:
                    wcol3.metric("🥉 #3 Most Common Word", f"'{top_w3}'", f"{top_c3:,} times")

                st.markdown("#### 📊 Top 25 Most Frequent Words Chart")
                st.bar_chart(common_words_df.set_index('Word'))

                # Detailed ranking table
                ranking_df = common_words_df.copy()
                ranking_df.insert(0, 'Rank', [f"#{i+1}" for i in range(len(ranking_df))])
                ranking_df.rename(columns={'Count': 'Times Spoken'}, inplace=True)
                st.markdown("#### 📋 Word Frequency Ranking Table")
                st.dataframe(ranking_df, width="stretch", hide_index=True)
            else:
                st.info("No frequent words found.")

            st.markdown("---")
            st.subheader("😀 Favorite Emojis Used")
            st.write("💡 **How to understand this**: Shows the most popular emojis and emotional reactions in your chat:")
            emoji_df = helper.emoji_helper(selected_user, filtered_df)
            if not emoji_df.empty:
                top_em = emoji_df.iloc[0]['Emoji']
                top_em_cnt = emoji_df.iloc[0]['Count']
                st.write(f"ℹ️ **Emoji Insight**: The #1 favorite emoji is **{top_em}**, sent **{top_em_cnt:,} times**.")

                ecol1, ecol2 = st.columns([2, 1])
                with ecol1:
                    st.bar_chart(emoji_df.set_index('Emoji'))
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
        with tab6:
            st.subheader("🔗 All Shared Links & Websites")
            st.caption("Here is every web link, YouTube video, Instagram post, or document URL shared in your chat:")
            links_df, domain_counts, user_link_counts = helper.extract_all_links(selected_user, filtered_df)

            if not links_df.empty:
                st.write(
                    f"ℹ️ **What this means**: A total of **{links_df.shape[0]:,} links** were shared "
                    f"from **{links_df['Domain'].nunique():,} different websites/domains**."
                )

                col_l1, col_l2 = st.columns(2)
                with col_l1:
                    st.write("**Top Shared Websites / Domains**")
                    st.bar_chart(domain_counts)

                with col_l2:
                    if selected_user == "Overall" and not user_link_counts.empty:
                        st.write("**Top Link Sharers**")
                        st.dataframe(user_link_counts, width="stretch", hide_index=True)
                    else:
                        st.write("**Domain Counts**")
                        domain_df = domain_counts.reset_index()
                        domain_df.columns = ['Domain', 'Links Count']
                        st.dataframe(domain_df, width="stretch", hide_index=True)

                st.markdown("---")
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
        with tab7:
            st.subheader("🔎 Interactive Keyword Search")
            st.write("Search for any word or phrase (e.g. *sorry*, *meeting*, *call*, *party*, *bhai*) to see text and frequency insights:")
            search_query = st.text_input("Enter a word or phrase to search", value="sorry")

            if search_query.strip():
                count, user_dist, preview = helper.search_keyword(search_query, selected_user, filtered_df)
                st.write(f"ℹ️ **Search Result in Text**: The word '**{search_query}**' was found **{count:,} times** in the selected chat messages.")

                if count > 0:
                    kcol1, kcol2 = st.columns([1, 2])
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
        st.markdown("---")
        with st.expander("🔍 View Raw Extracted Chat Data"):
            st.dataframe(filtered_df, width="stretch")
else:
    st.info("👈 Please upload a WhatsApp exported `.txt` chat file from the sidebar to begin analysis.")