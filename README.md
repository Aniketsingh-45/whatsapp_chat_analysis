# 💬 WhatsApp Chat Analyzer

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.63%2B-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458.svg?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

🚀 **Try the live app:** [chatscape-chat-analysis.streamlit.app](https://chatscape-chat-analysis.streamlit.app/)

An interactive, feature-rich web dashboard built with **Streamlit** and **Pandas** to analyze exported WhatsApp chats. It transforms raw `.txt` chat logs into visual metrics, timelines, sentiment/politeness analysis, word counts, and readable conversation histories.

---

## 🚀 Key Features

### 1. 📝 Executive Written Summary & Key Takeaways
* **Plain-English Insights**: Auto-generated text summary explaining who dominated the chat, who apologizes most, when conversations peak, and average message lengths.
* **Exact Timestamps**: Precise start and end dates and times (e.g. *Monday, 25 February 2026 at 04:57:12 PM*) and duration down to the minute.

### 2. 🎭 Politeness & Vibe Tracker
* **🙏 'Sorry' Counter**: Tracks occurrences of *sorry, sry, maaf, apologize*.
* **🙇 Apology Leaderboard**: Highlights which member apologized the most in group chats.
* **🤝 Gratitude Meter**: Counts *thanks, thank you, shukriya, dhanyawad*.
* **😂 Humor & Laughter**: Measures *haha, lol, lmao, rofl, hehe*.
* **❤️ Affection & Love**: Tracks *love, pyar, miss you*.
* **❓ Curiosity**: Counts questions asked (`?`).

### 3. 📜 Chat History Between Dates
* **💬 WhatsApp Chat Log View**: Formatted message bubbles with timestamps and sender names in a scrollable view.
* **📋 Table View**: Tabular conversation log.
* **🔍 Search & Filter**: Search keywords within the date window.
* **📥 Export / Download**: Download the filtered chat history as `.txt` or `.csv`.

### 4. 📈 Timelines & Peak Chatting Hours
* **Monthly & Daily Trends**: Interactive line charts showing chat frequency over months and individual days.
* **🕒 24-Hour Peak Cycle**: Identifies peak chatting hours and diagnoses the conversation pattern (**Night Owl 🦉** vs. **Early Bird 🌅**).
* **🗓️ Busiest Days**: Analyzes the most active day of the week.

### 5. 👥 Member Leaderboard & Deep Comparison
* **Message Share**: Identifies top active chatters and calculates percentage contribution.
* **Habit Comparison**: Compares average words per message (identifies who sends paragraphs vs. 1-word replies), media files sent, apologies, and questions.

### 6. 🔤 Most Common Words & Emojis
* **🥇 Podium Highlights**: Displays the #1, #2, and #3 most spoken words with medal badges.
* **Smart Noise Filter**: Automatically filters common stopwords and filler words (English, Hinglish/Hindi, and system messages like *message deleted* or *media omitted*).
* **Top 25 Words Chart & Ranking Table**: Ranked vocabulary list.
* **😀 Favorite Emojis**: Frequency chart and count table of emojis.

### 7. 🔗 All Shared Links Hub
* **Clickable Directory**: Interactive table listing every link shared with direct click-to-open browser support.
* **Domain Breakdown**: Bar chart of the top shared websites (YouTube, Instagram, Google Drive, etc.).
* **Top Link Sharers**: Shows who shared the most links.

### 8. 🔎 Interactive Keyword Explorer
* Search **any custom word or phrase** (e.g., *meeting, party, call, bhai, project*) to see occurrences, who said it most, and matching chat snippets.

### 9. 📅 Date Range Filter
* Sidebar date picker allowing analysis across any specific timeframe.

### 10. 🎨 ChatScape Dashboard
* **One-click dashboard navigation**: Jump between the overview, conversation history, activity, people, words and emoji, links, and keyword search.
* **Personalized look**: A colorful emerald-and-indigo theme with light and dark appearance options.
* **At-a-glance insights**: Bordered metric cards, a conversation timeline, and a plain-language summary.
* **Interactive charts**: Switch monthly trends between area, line, and bar styles; explore participant ranking bars and a colorful conversation-share chart.
* **Responsive layout**: Dashboard controls and content adapt to narrow screens, with adjustable chat-history display to keep mobile browsing comfortable.

---

## 📂 Project Structure

```text
whatsapp_chat_anlysis/
├── .streamlit/
│   └── config.toml      # Theme colors and dashboard appearance
├── app.py              # Streamlit dashboard and UI interface
├── preprocessor.py     # Regex parser converting raw chat text into a Pandas DataFrame
├── helper.py           # Analytics engine for metrics, word counts, and timelines
└── README.md           # Project documentation
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.10 or later installed. Verify via:
```bash
python --version
```

### 2. Clone or Navigate to the Project Directory
```bash
cd "whatsapp_chat_anlysis"
```

### 3. Set Up a Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
```

Activate the environment:
* **Windows (PowerShell)**:
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
* **Windows (Command Prompt)**:
  ```cmd
  .\venv\Scripts\activate.bat
  ```
* **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```

### 4. Install Dependencies
```bash
python -m pip install streamlit pandas
```

---

## 💻 How to Run the App

Start the Streamlit application by running:
```bash
python -m streamlit run app.py
```

Once started, open your browser and navigate to:
```text
http://localhost:8501
```

### Windows: Fix a stale Streamlit launcher

If `streamlit run app.py` fails with `Fatal error in launcher` and mentions a Python path from an old project location, the virtual environment was moved or copied. Run Streamlit through the Python interpreter in the current project instead:

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

To repair the environment so its launchers point to the current location, recreate it from the project directory:

```powershell
deactivate
Remove-Item -Recurse -Force .\venv
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install streamlit pandas
python -m streamlit run app.py
```

---

## 📱 How to Export Your WhatsApp Chat

1. Open **WhatsApp** on your phone.
2. Open the desired individual or group chat.
3. Tap the **Three Dots (⋮)** or **Group/Contact Info** at the top.
4. Select **More** > **Export Chat**.
5. Choose **Without Media** *(attaches a `.txt` file)*.
6. Save or transfer the `.txt` file to your computer.
7. Upload the `.txt` file in the sidebar of the analyzer app and click **🚀 Analyze Chat**!

---

## 🔒 Privacy & Security

* **Local app**: Chat parsing and analytics run on your machine when you start the app locally.
* **Hosted demo**: Uploaded chats are processed by the hosted Streamlit app, not your device. Avoid uploading sensitive conversations; use the local app for private chats.

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
