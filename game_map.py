
import streamlit as st
import random
import re


# =========================================
# GAME LOCATIONS
# =========================================

LOCATIONS = [
    {
        "name": "Castle of Knowledge",
        "emoji": "🏰",
        "mission": "The Lost Scroll",
        "description": "Recover the missing scroll and begin your adventure."
    },
    {
        "name": "Enchanted Forest",
        "emoji": "🌳",
        "mission": "The Ancient Key",
        "description": "Explore the forest and discover the ancient key."
    },
    {
        "name": "Crystal Cave",
        "emoji": "💎",
        "mission": "Restore the Crystal",
        "description": "Restore the magical crystal to protect the kingdom."
    },
    {
        "name": "Dragon's Library",
        "emoji": "🐉",
        "mission": "The Final Challenge",
        "description": "Complete the final challenge and become a Knowledge Master."
    }
]


# =========================================
# INITIALIZE GAME
# =========================================

def initialize_game():

    defaults = {
        "xp": 0,
        "stars": 0,
        "completed_missions": [],
        "question_history": [],
        "selected_location": None,
        "current_question": None,
        "question_number": 0,
        "mission_result": None,
        "reward_earned": False,
        "mission_banks": {},
        "mission_progress": {},
        "flashcards": [],
        "flashcard_notes": "",
        "flashcard_index": 0,
        "flashcard_flipped": False,
        "byte_messages": [
            ("Byte", "Beep boop! Welcome, adventurer! I'm Byte, your study companion.")
        ]
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


# =========================================
# LEVELS AND RANKS
# =========================================

def get_player_rank(xp):

    level = (xp // 100) + 1

    if level >= 5:
        rank = "Knowledge Master"
    elif level >= 4:
        rank = "Grand Scholar"
    elif level >= 3:
        rank = "Wise Explorer"
    elif level >= 2:
        rank = "Apprentice Scholar"
    else:
        rank = "Novice Adventurer"

    return level, rank


# =========================================
# ACHIEVEMENT BADGES
# =========================================

def get_badges():

    completed = len(st.session_state.completed_missions)
    badges = []

    if completed >= 1:
        badges.append(("📜", "First Mission", "Completed your first mission."))

    if completed >= 2:
        badges.append(("🌲", "Forest Explorer", "Completed two missions."))

    if completed >= 3:
        badges.append(("💎", "Crystal Champion", "Completed three missions."))

    if completed >= 4:
        badges.append(("🐉", "Knowledge Master", "Completed all four missions."))

    if st.session_state.xp >= 100:
        badges.append(("⭐", "Rising Star", "Earned 100 XP."))

    return badges


# =========================================
# CREATE QUESTIONS FROM STUDY NOTES
# =========================================

def make_question(notes):

    if not notes or not notes.strip():
        return None

    notes = re.sub(r"\s+", " ", notes).strip()

    stopwords = {
        "the", "and", "for", "that", "with", "this", "from",
        "are", "was", "were", "has", "have", "had", "their",
        "they", "them", "then", "than", "into", "when", "what",
        "which", "will", "would", "could", "should", "about",
        "also", "some", "more", "most", "such", "only", "over",
        "under", "each", "other", "been", "being", "because",
        "through", "while", "where", "there", "these", "those"
    }

    sentences = re.split(r"[.!?]", notes)
    usable_sentences = []

    for sentence in sentences:

        words = re.findall(r"\b[a-zA-Z]{4,}\b", sentence)

        useful_words = [
            word for word in words
            if word.lower() not in stopwords
        ]

        if len(useful_words) >= 3:
            usable_sentences.append((sentence.strip(), useful_words))

    if not usable_sentences:
        return None

    original_sentence, useful_words = random.choice(usable_sentences)
    answer = random.choice(useful_words)

    question_sentence = re.sub(
        r"\b" + re.escape(answer) + r"\b",
        "________",
        original_sentence,
        count=1,
        flags=re.IGNORECASE
    )

    all_words = set(
        word.lower()
        for word in re.findall(r"\b[a-zA-Z]{4,}\b", notes)
        if word.lower() not in stopwords
    )

    all_words.discard(answer.lower())

    distractors = list(all_words)

    if len(distractors) < 3:
        return None

    choices = random.sample(distractors, 3)
    choices.append(answer)
    random.shuffle(choices)

    return {
        "question": question_sentence,
        "answer": answer,
        "choices": choices,
        "explanation": (
            f"The correct answer is '{answer}'. "
            "It completes the original sentence from your study notes."
        )
    }


# =========================================
# BYTE'S NOTE-AWARE STUDY COACH
# =========================================

BYTE_STOPWORDS = {
    "the", "and", "for", "that", "with", "this", "from", "are",
    "was", "were", "has", "have", "had", "their", "they", "them",
    "then", "than", "into", "when", "what", "which", "will", "would",
    "could", "should", "about", "also", "some", "more", "most", "such",
    "only", "over", "under", "each", "other", "been", "being",
    "because", "through", "while", "where", "there", "these", "those",
    "explain", "understand", "please", "tell", "show", "help", "hint",
    "stuck", "give", " me", "can", "you", "how", "why", "about"
}


def get_relevant_note_sentence(message, notes):
    """Find the best-matching sentence in the uploaded notes."""

    if not notes or not notes.strip():
        return None

    clean_notes = re.sub(r"\s+", " ", notes).strip()
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", clean_notes)
        if len(sentence.strip()) > 15
    ]

    message_words = {
        word.lower()
        for word in re.findall(r"[a-zA-Z]{3,}", message)
        if word.lower() not in BYTE_STOPWORDS
    }

    if not message_words:
        return None

    best_sentence = None
    best_score = 0

    for sentence in sentences:
        sentence_words = {
            word.lower()
            for word in re.findall(r"[a-zA-Z]{3,}", sentence)
        }
        overlap = message_words.intersection(sentence_words)

        # Give more weight to sentences that match several of the topic words.
        # A small length adjustment helps avoid favoring very long paragraphs.
        if overlap:
            score = len(overlap) + (len(overlap) / (len(sentence_words) ** 0.5))
            if score > best_score:
                best_score = score
                best_sentence = sentence

    # Require at least one topic word, and avoid returning a weak accidental match.
    return best_sentence if best_score >= 1 else None


def build_byte_explanation(passage):
    """Create a simple, scripted breakdown without adding facts not in the notes."""

    passage = passage.strip()

    # Common definition patterns, checked from the longest phrase to the shortest.
    definition_match = re.match(
        r"^(.+?)\s+(?:is defined as|refers to|means|is|are)\s+(.+)$",
        passage,
        flags=re.IGNORECASE
    )

    if definition_match:
        topic = definition_match.group(1).strip(" ,;:")
        meaning = definition_match.group(2).strip(" .;:")
        return (
            f"I found this in your notes: ‘{passage}’\n\n"
            f"**Let's break it down:**\n"
            f"The topic is **{topic}**. Your notes describe it as **{meaning}**.\n\n"
            f"**A simple way to remember it:**\n"
            f"{topic} = {meaning}."
        )

    cause_match = re.split(
        r"\b(because|therefore|as a result|leads to|results in|causes)\b",
        passage,
        maxsplit=1,
        flags=re.IGNORECASE
    )

    if len(cause_match) == 3:
        first_part = cause_match[0].strip(" ,;:")
        connector = cause_match[1].strip()
        second_part = cause_match[2].strip(" .;:")
        return (
            f"I found this in your notes: ‘{passage}’\n\n"
            f"**Let's break it down:**\n"
            f"First idea: {first_part}.\n"
            f"Connection: **{connector}**.\n"
            f"Second idea: {second_part}.\n\n"
            "The important thing is to understand how the two ideas are connected."
        )

    return (
        f"I found this related sentence in your notes: ‘{passage}’\n\n"
        "**Let's break it down:** The sentence has a main topic and gives information "
        "about that topic. Read it once to identify what it is about, then read it again "
        "to identify the fact or detail your notes give.\n\n"
        "**Check your understanding:** Can you explain the sentence in your own words?"
    )


def get_byte_greeting():

    completed = len(st.session_state.completed_missions)
    xp = st.session_state.xp

    if completed == 4:
        return "WOW! You completed the entire kingdom! I officially declare you a Knowledge Master!"

    if completed == 3:
        return "Amazing progress! Only one mission remains. The Dragon's Library awaits!"

    if completed == 2:
        return "Two missions completed! Your adventure is going wonderfully. Keep going!"

    if completed == 1:
        return "Your first mission is complete! I'm detecting excellent learning skills!"

    if xp > 0:
        return "Welcome back! Your learning adventure is underway. Let's keep earning XP!"

    return "Beep boop! Welcome, adventurer! I'm Byte. I'll help you learn, explore, and earn rewards!"


def get_byte_response(message, notes=""):
    """Return a scripted response that can quote relevant uploaded study notes."""

    message = message.lower().strip()
    completed = len(st.session_state.completed_missions)
    xp = st.session_state.xp
    level, rank = get_player_rank(xp)
    question = st.session_state.current_question

    if any(word in message for word in ["hello", "hi", "hey"]):
        return "Beep boop! Hello, adventurer! Ask me about a topic in your uploaded notes, or ask for a hint!"

    elif re.search(r"\bxp\b", message) or re.search(r"\bpoints?\b", message):
        return f"You currently have {xp} XP! Complete new missions to earn more."

    elif "star" in message:
        return f"You have collected {st.session_state.stars} stars! Keep completing missions."

    elif "level" in message or "rank" in message:
        return f"You're Level {level}, with the rank of {rank}! Every 100 XP brings another level."

    elif "badge" in message:
        return f"You have completed {completed} missions. Keep going to collect more achievement badges!"

    elif any(word in message for word in ["unlock", "locked"]):
        return "Complete the mission in your current area to unlock the next kingdom location."

    elif any(word in message for word in ["mission", "quest"]):
        if completed == 4:
            return "All four missions are complete! You have conquered the Kingdom of Knowledge!"
        return f"You have completed {completed} out of 4 missions. Your next adventure is waiting!"

    elif any(word in message for word in ["thank", "thanks"]):
        return "You're welcome! Keep exploring your notes. Every question is a chance to learn!"

    elif any(word in message for word in ["tired", "difficult", "hard", "frustrated"]):
        return "Take a short break if you need one. Learning takes practice, and you don't have to master everything at once."

    elif any(word in message for word in ["wrong", "incorrect", "mistake"]):
        return "That's okay! Mistakes are part of learning. Look at the explanation, then find the matching idea in your notes."

    elif any(word in message for word in ["hint", "help", "stuck"]):
        if question:
            return (
                "Here's a hint from your current challenge: read the words around the blank. "
                f"Your notes phrase it this way: ‘{question['question']}’ "
                "Use the surrounding words as clues, and try to explain the sentence in your own words."
            )

        passage = get_relevant_note_sentence(message, notes)
        if passage:
            return f"I found a related line in your uploaded notes: ‘{passage}’ Try identifying the main idea and putting it in your own words."
        return "I can help with a hint! Tell me the topic or a key word from your uploaded notes, and I'll look for a related sentence."

    elif any(word in message for word in ["explain", "understand", "what is", "what does", "why does", "how does"]):
        passage = get_relevant_note_sentence(message, notes)
        if passage:
            return build_byte_explanation(passage)
        if question:
            return (
                "Let's use your current challenge. The sentence is: "
                f"‘{question['question']}’ Read it in smaller parts and look at how the words connect."
            )
        return "Tell me the specific topic or a key word from your notes. I'll look for a matching sentence so we can study what your document says."

    else:
        passage = get_relevant_note_sentence(message, notes)
        if passage:
            return (
                f"I found a possible match in your uploaded notes: ‘{passage}’ "
                "Is this the topic you meant? I can help you review the sentence or make a hint from it."
            )
        return (
            "Beep boop! I can answer game questions and help review your uploaded notes. "
            "Try asking ‘Explain [topic]’ or ‘Give me a hint.’"
        )


# =========================================
# DISPLAY BYTE
# =========================================

def show_byte(notes=""):

    st.markdown("""
    <style>

    .byte-container {
        background: linear-gradient(135deg, #E9E4FF, #DDEBFF);
        border: 2px solid #BBA9E8;
        border-radius: 18px;
        padding: 18px;
        margin-top: 12px;
        margin-bottom: 15px;
    }

    .byte-character {
        font-size: 65px;
        text-align: center;
        line-height: 1.2;
    }

    .byte-name {
        color: #513783;
        font-size: 23px;
        font-weight: bold;
        text-align: center;
    }

    .byte-description {
        text-align: center;
        color: #705B9C;
        font-size: 14px;
    }

    </style>
    """, unsafe_allow_html=True)

    st.markdown(
        """
        <div class="byte-container">
            <div class="byte-character">🤖</div>
            <div class="byte-name">BYTE</div>
            <div class="byte-description">
                Your Friendly Robot Study Companion
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info("**Byte:** " + get_byte_greeting())

    if notes and notes.strip():
        st.caption("Byte can search the text in your uploaded study notes for related sentences.")
    else:
        st.caption("Upload your Word study notes to let Byte look up related sentences.")

    for speaker, message in st.session_state.byte_messages[-4:]:
        st.write(f"**{speaker}:** {message}")

    with st.form("byte_chat_form", clear_on_submit=True):
        byte_input = st.text_input(
            "Talk to Byte",
            placeholder="Try: Explain [topic] or Give me a hint..."
        )
        send_message = st.form_submit_button("Send Message")

    if send_message and byte_input.strip():
        st.session_state.byte_messages.append(("You", byte_input))
        response = get_byte_response(byte_input, notes)
        st.session_state.byte_messages.append(("Byte", response))
        st.rerun()


# =========================================
# CHECK UNLOCKED LOCATIONS
# =========================================

def location_is_unlocked(index):

    if index == 0:
        return True

    previous_location = LOCATIONS[index - 1]["name"]

    return previous_location in st.session_state.completed_missions


# =========================================
# QUESTION BANKS AND FLASHCARDS
# =========================================

def build_question_bank(notes, count=10):
    """Build distinct fill-in-the-blank questions using only uploaded notes."""

    if not notes or not notes.strip():
        return []

    stopwords = {
        "the", "and", "for", "that", "with", "this", "from", "are",
        "was", "were", "has", "have", "had", "their", "they", "them",
        "then", "than", "into", "when", "what", "which", "will",
        "would", "could", "should", "about", "also", "some", "more",
        "most", "such", "only", "over", "under", "each", "other",
        "been", "being", "because", "through", "while", "where",
        "there", "these", "those"
    }

    clean_notes = re.sub(r"\s+", " ", notes).strip()
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", clean_notes)
        if len(sentence.strip()) >= 25
    ]

    all_words = {
        word.lower()
        for word in re.findall(r"\b[a-zA-Z]{4,}\b", clean_notes)
        if word.lower() not in stopwords
    }

    if len(all_words) < 4:
        return []

    candidates = []
    seen = set()

    for sentence in sentences:
        useful_words = [
            word for word in re.findall(r"\b[a-zA-Z]{4,}\b", sentence)
            if word.lower() not in stopwords
        ]

        for answer in useful_words:
            key = (sentence.lower(), answer.lower())
            if key in seen:
                continue
            seen.add(key)

            distractors = list(all_words - {answer.lower()})
            if len(distractors) < 3:
                continue

            question_sentence = re.sub(
                r"\b" + re.escape(answer) + r"\b",
                "________",
                sentence,
                count=1,
                flags=re.IGNORECASE
            )

            choices = random.sample(distractors, 3) + [answer]
            random.shuffle(choices)

            candidates.append({
                "question": question_sentence,
                "answer": answer,
                "choices": choices,
                "explanation": (
                    f"The correct answer is '{answer}'. "
                    "It completes the original sentence from your uploaded notes."
                )
            })

    random.shuffle(candidates)
    return candidates[:count]


def build_flashcards(notes):
    """Create recall cards from sentences in the uploaded notes."""

    if not notes or not notes.strip():
        return []

    stopwords = {
        "the", "and", "for", "that", "with", "this", "from", "are",
        "was", "were", "has", "have", "had", "their", "they", "them",
        "then", "than", "into", "when", "what", "which", "will",
        "would", "could", "should", "about", "also", "some", "more",
        "most", "such", "only", "over", "under", "each", "other",
        "been", "being", "because", "through", "while", "where",
        "there", "these", "those"
    }

    clean_notes = re.sub(r"\s+", " ", notes).strip()
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", clean_notes)
        if len(sentence.strip()) >= 25
    ]

    cards = []
    seen = set()

    for sentence in sentences:
        words = [
            word for word in re.findall(r"\b[a-zA-Z]{4,}\b", sentence)
            if word.lower() not in stopwords
        ]
        if not words:
            continue

        answer = max(words, key=len)
        front = re.sub(
            r"\b" + re.escape(answer) + r"\b",
            "________",
            sentence,
            count=1,
            flags=re.IGNORECASE
        )

        if front.lower() in seen:
            continue
        seen.add(front.lower())

        cards.append({
            "front": f"Complete the statement from your notes:\n\n{front}",
            "back": sentence
        })

    return cards



def show_flashcards(notes):
    """Display an interactive flashcard deck based on uploaded notes."""

    if not notes or not notes.strip():
        st.info("Upload your Word study notes to create flashcards.")
        return

    if st.session_state.flashcard_notes != notes:
        st.session_state.flashcards = build_flashcards(notes)
        st.session_state.flashcard_notes = notes
        st.session_state.flashcard_index = 0
        st.session_state.flashcard_flipped = False

    cards = st.session_state.flashcards

    if not cards:
        st.warning(
            "I couldn't create flashcards from these notes yet. "
            "Try notes with complete sentences."
        )
        return

    st.caption(
        f"{len(cards)} flashcards created from your uploaded notes."
    )

    card = cards[st.session_state.flashcard_index]

    # Keep the heading and card text inside the same container.
    with st.container(border=True):
        if st.session_state.flashcard_flipped:
            st.markdown("### 💡 ANSWER")
            st.markdown(card["back"])
        else:
            st.markdown("### 📖 QUESTION")
            st.markdown(card["front"])

    flip_label = (
        "🙈 Hide Answer"
        if st.session_state.flashcard_flipped
        else "👀 Flip Card"
    )

    if st.button(
        flip_label,
        key="flip_flashcard",
        use_container_width=True
    ):
        st.session_state.flashcard_flipped = (
            not st.session_state.flashcard_flipped
        )
        st.rerun()

    nav_left, nav_mid, nav_right = st.columns([1, 2, 1])

    with nav_left:
        if st.button(
            "⬅️ Previous",
            key="flashcard_previous",
            use_container_width=True
        ):
            st.session_state.flashcard_index = (
                st.session_state.flashcard_index - 1
            ) % len(cards)
            st.session_state.flashcard_flipped = False
            st.rerun()

    with nav_mid:
        st.caption(
            f"Card {st.session_state.flashcard_index + 1} "
            f"of {len(cards)}"
        )

    with nav_right:
        if st.button(
            "Next ➡️",
            key="flashcard_next",
            use_container_width=True
        ):
            st.session_state.flashcard_index = (
                st.session_state.flashcard_index + 1
            ) % len(cards)
            st.session_state.flashcard_flipped = False
            st.rerun()

    if st.button(
        "🔀 Shuffle Cards",
        key="shuffle_flashcards"
    ):
        random.shuffle(st.session_state.flashcards)
        st.session_state.flashcard_index = 0
        st.session_state.flashcard_flipped = False
        st.rerun()


# =========================================
# MAIN GAME
# =========================================

def show_game_header():
    """Display the game header and left-side mission navigation."""

    initialize_game()
    level, rank = get_player_rank(st.session_state.xp)

    st.markdown("""
    <style>
    /* Give the title and player stats a little more breathing room from the top. */
    .block-container {
        padding-top: 3.2rem;
    }

    .kingdom-title {
        color: #513783;
        font-size: 34px;
        font-weight: 800;
        line-height: 1.15;
        margin-bottom: 4px;
    }

    .kingdom-subtitle {
        color: #705B9C;
        font-size: 15px;
        margin-bottom: 4px;
    }

    /* Make the sidebar mission buttons look and feel like navigation links. */
    [data-testid="stSidebar"] button {
        background: transparent;
        border: none;
        color: #513783;
        text-align: left;
        justify-content: flex-start;
        padding: 0.45rem 0.25rem;
        box-shadow: none;
    }

    [data-testid="stSidebar"] button:hover {
        background: #EEE8FA;
        color: #39215F;
        border-radius: 8px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Left-side navigation remains available on the map and inside missions.
    with st.sidebar:
        st.markdown("## 🧭 Missions")
        st.caption("Choose an unlocked area")

        for index, location in enumerate(LOCATIONS):
            unlocked = location_is_unlocked(index)
            completed = location["name"] in st.session_state.completed_missions

            if completed:
                label = f"✅ {location['mission']}"
            elif unlocked:
                label = f"{location['emoji']} {location['mission']}"
            else:
                label = f"🔒 {location['mission']}"

            if st.button(
                label,
                key=f"sidebar_mission_{index}",
                disabled=not unlocked,
                use_container_width=True
            ):
                st.session_state.selected_location = index
                st.session_state.current_question = None
                st.session_state.mission_result = None
                st.rerun()

        st.divider()
        if st.session_state.selected_location is not None:
            if st.button("⬅️ Kingdom Map", key="sidebar_return_map", use_container_width=True):
                st.session_state.selected_location = None
                st.session_state.current_question = None
                st.session_state.mission_result = None
                st.rerun()

    # Add a small spacer so the title and stats do not sit too close to the top.
    st.markdown('<div style="height: 14px;"></div>', unsafe_allow_html=True)

    if st.session_state.selected_location is None:
        title_col, status_col = st.columns([3, 2], vertical_alignment="center")

        with title_col:
            st.markdown(
                '<div class="kingdom-title">✨ STUDY QUEST ✨</div>'
                '<div class="kingdom-subtitle">Your Adventure Through the Kingdom of Knowledge</div>',
                unsafe_allow_html=True
            )

        with status_col:
            stat1, stat2, stat3 = st.columns(3)
            stat1.metric("⭐ Stars", st.session_state.stars)
            stat2.metric("⚡ XP", st.session_state.xp)
            stat3.metric("🏅 Level", level)
            st.caption(f"Player Rank: **{rank}**")

        progress = (st.session_state.xp % 100) / 100
        if st.session_state.xp > 0 and st.session_state.xp % 100 == 0:
            progress = 1.0
        st.progress(progress)
        st.caption("Progress toward your next level")
        st.divider()

    else:
        index = st.session_state.selected_location
        header_col, status_col = st.columns([3, 2], vertical_alignment="center")
        with header_col:
            st.markdown(
                f"### {LOCATIONS[index]['emoji']} {LOCATIONS[index]['name']}"
            )
        with status_col:
            st.caption(
                f"⭐ {st.session_state.stars} stars  ·  "
                f"⚡ {st.session_state.xp} XP  ·  Level {level}"
            )
        st.divider()


def show_quest_journal():

    initialize_game()

    st.markdown("## 📖 Adventurer's Quest Journal")
    st.write("Track your learning journey and kingdom achievements.")

    # =========================================
    # PROGRESS DASHBOARD
    # =========================================

    st.markdown("### 📊 Progress Dashboard")

    history = st.session_state.question_history

    total_attempts = len(history)
    correct_count = sum(1 for item in history if item["correct"])
    incorrect_count = total_attempts - correct_count

    accuracy = (
        (correct_count / total_attempts) * 100
        if total_attempts > 0 else 0
    )

    completed_count = len(st.session_state.completed_missions)
    total_missions = len(LOCATIONS)

    dashboard_col1, dashboard_col2, dashboard_col3 = st.columns(3)

    with dashboard_col1:
        st.metric("📝 Questions Answered", total_attempts)

    with dashboard_col2:
        st.metric("✅ Correct Answers", correct_count)

    with dashboard_col3:
        st.metric("❌ Incorrect Answers", incorrect_count)

    dashboard_col4, dashboard_col5, dashboard_col6 = st.columns(3)

    with dashboard_col4:
        st.metric("🎯 Accuracy", f"{accuracy:.1f}%")

    with dashboard_col5:
        st.metric("⚡ Total XP", st.session_state.xp)

    with dashboard_col6:
        st.metric("⭐ Total Stars", st.session_state.stars)

    st.markdown("#### 🎯 Answer Accuracy")

    if total_attempts > 0:
        st.progress(accuracy / 100)
        st.caption(
            f"You answered {correct_count} out of "
            f"{total_attempts} recorded attempts correctly."
        )
    else:
        st.info("Answer some questions to start tracking your accuracy!")

    st.markdown("#### 🏰 Kingdom Completion")

    st.progress(completed_count / total_missions)

    st.caption(
        f"{completed_count} of {total_missions} missions completed."
    )

    level, rank = get_player_rank(st.session_state.xp)

    st.markdown(f"**🏅 Current Rank:** {rank} — Level {level}")

    st.divider()

    # =========================================
    # PLAYER STATISTICS
    # =========================================

    st.markdown("### ⭐ Your Statistics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total XP", st.session_state.xp)

    with col2:
        st.metric("Stars Earned", st.session_state.stars)

    with col3:
        st.metric(
            "Missions Completed",
            f"{completed_count}/{total_missions}"
        )

    st.divider()

    # =========================================
    # OVERALL KINGDOM PROGRESS
    # =========================================

    st.markdown("### 🗺️ Kingdom Progress")

    st.progress(completed_count / total_missions)

    st.caption(
        f"You have completed {completed_count} out of "
        f"{total_missions} missions."
    )

    st.divider()

    # =========================================
    # INDIVIDUAL MISSION PROGRESS
    # =========================================

    st.markdown("### 📜 Mission Records")

    for index, location in enumerate(LOCATIONS):

        bank_key = str(index)
        progress = st.session_state.mission_progress.get(bank_key, 0)

        completed = (
            location["name"] in st.session_state.completed_missions
        )

        unlocked = location_is_unlocked(index)

        if completed:
            status = "✅ Completed"
        elif unlocked:
            status = "🔓 Unlocked"
        else:
            status = "🔒 Locked"

        with st.container(border=True):

            st.markdown(f"**{location['emoji']} {location['name']}**")
            st.caption(location["mission"])
            st.write(status)

            st.progress(min(progress / 10, 1.0))
            st.caption(f"{progress} of 10 questions completed")

    st.divider()

    # =========================================
    # ACHIEVEMENTS
    # =========================================

    st.markdown("### 🏅 Your Badges")

    badges = get_badges()

    if badges:

        badge_columns = st.columns(2)

        for badge_index, badge in enumerate(badges):

            with badge_columns[badge_index % 2]:

                with st.container(border=True):
                    st.markdown(f"### {badge[0]}")
                    st.markdown(f"**{badge[1]}**")
                    st.caption(badge[2])

    else:
        st.info("No badges earned yet. Complete missions to collect badges!")

    st.divider()

    # =========================================
    # REVIEW MISSED QUESTIONS
    # =========================================

    st.markdown("### 🔄 Practice Center")

    missed_count = sum(
        1 for item in history if not item["correct"]
    )

    st.caption(f"You have {missed_count} recorded missed answers to review.")

    if st.button(
        "Review Missed Questions",
        key="review_missed_button",
        use_container_width=True
    ):
        st.session_state.show_missed = not st.session_state.get(
            "show_missed", False
        )

    if st.session_state.get("show_missed", False):
        show_missed_questions()

    st.divider()

    # =========================================
    # QUESTION HISTORY
    # =========================================

    st.markdown("### 📝 Question History")

    if history:

        st.caption(f"You have answered {len(history)} questions.")

        for number, item in enumerate(reversed(history), start=1):

            with st.container(border=True):

                if item["correct"]:
                    st.success(f"Question {number} — Correct!")
                else:
                    st.error(f"Question {number} — Needs Practice")

                st.write(f"**Mission:** {item['mission']}")
                st.write(f"**Question:** {item['question']}")
                st.write(f"**Your answer:** {item['your_answer']}")
                st.write(f"**Correct answer:** {item['correct_answer']}")
                st.info(item["explanation"])

    else:
        st.info(
            "Your question history is empty. "
            "Complete a question to see it here!"
        )

    st.caption("Keep learning, adventurer! Byte believes in you. 🤖")


    # REVIEW MISSED QUESTIONS
def show_missed_questions():

    initialize_game()

    st.markdown("### 🔄 Review Missed Questions")

    missed = [
        item for item in st.session_state.question_history
        if not item["correct"]
    ]

    if missed:

        st.write(f"You have {len(missed)} questions to practice.")

        for number, item in enumerate(missed, start=1):

            with st.container(border=True):

                st.markdown(f"**Question {number}**")
                st.write(item["question"])

                st.write(f"Your previous answer: {item['your_answer']}")

                with st.expander("Show correct answer"):
                    st.success(item["correct_answer"])
                    st.info(item["explanation"])

    else:
        st.success("🎉 No missed questions! Excellent work!")

def show_game_map(notes="", show_header=True):

    initialize_game()
    badges = get_badges()

    st.markdown("""
    <style>
    .game-card {
        background: linear-gradient(135deg, #F1EAFE, #E5E9FF);
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #D5C8F0;
        margin-bottom: 15px;
    }
    .location-title {
        color: #513783;
        font-size: 21px;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

    if show_header:
        show_game_header()

     # QUEST JOURNAL
    if (
        st.session_state.selected_location is None
        and st.session_state.get("show_journal", False)
    ):

        show_quest_journal()

        if st.button("⬅️ Return to Kingdom", key="close_journal"):
            st.session_state.show_journal = False
            st.rerun()

    # KINGDOM MAP
    elif st.session_state.selected_location is None:

        st.subheader("🗺️ Your Kingdom")

        if st.button("📖 Open Quest Journal", use_container_width=True):
            st.session_state.show_journal = True
            st.rerun()

        st.write("Complete all 10 questions in each mission to unlock the next area.")

        completed_count = len(st.session_state.completed_missions)
        st.progress(completed_count / len(LOCATIONS))
        st.caption(f"{completed_count} of {len(LOCATIONS)} missions completed")

        columns = st.columns(2)

        for index, location in enumerate(LOCATIONS):

            unlocked = location_is_unlocked(index)
            completed = location["name"] in st.session_state.completed_missions

            with columns[index % 2]:

                if unlocked:
                    status = "✅ Completed" if completed else "🔓 Unlocked"

                    st.markdown(
                        f"""
                        <div class="game-card">
                            <div style="font-size:42px;">{location["emoji"]}</div>
                            <div class="location-title">{location["name"]}</div>
                            <p><b>{location["mission"]}</b></p>
                            <p>{location["description"]}</p>
                            <p>{status}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    if st.button(
                        f"Enter {location['name']}",
                        key=f"enter_{index}",
                        use_container_width=True
                    ):
                        st.session_state.selected_location = index
                        st.session_state.current_question = None
                        st.session_state.mission_result = None
                        st.rerun()

                else:
                    st.markdown(
                        f"""
                        <div class="game-card">
                            <div style="font-size:42px;">🔒</div>
                            <div class="location-title">{location["name"]}</div>
                            <p><b>{location["mission"]}</b></p>
                            <p>{location["description"]}</p>
                            <p>Complete the previous mission to unlock!</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.divider()
        st.subheader("🏅 Your Achievement Collection")

        if badges:
            badge_columns = st.columns(2)

            for badge_index, badge in enumerate(badges):
                with badge_columns[badge_index % 2]:
                    st.markdown(
                        f"""
                        <div class="game-card">
                            <div style="font-size:35px;">{badge[0]}</div>
                            <b>{badge[1]}</b>
                            <p>{badge[2]}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        else:
            st.info("Your badge collection is empty. Complete your first mission to earn a badge!")

        st.divider()
        st.subheader("🃏 Flashcard Library")
        show_flashcards(notes)

        st.divider()
        st.subheader("🤖 Meet Your Companion")
        show_byte(notes)

    # MISSION PAGE
    else:

        index = st.session_state.selected_location
        location = LOCATIONS[index]

        mission_col, byte_col = st.columns([2.1, 1], gap="large")

        with mission_col:

            st.caption(
                f"**Mission:** {location['mission']} · {location['description']}"
            )

            if not notes or not notes.strip():

                st.warning("Please upload your Word study notes before starting a mission.")

            # COMPLETED MISSION
            elif (
                location["name"] in st.session_state.completed_missions
                and st.session_state.mission_progress.get(str(index), 0) >= 10
            ):

                st.success("🏆 Mission Complete!")
                st.balloons()

                st.write("You answered all 10 questions correctly!")
                st.success("⭐ You earned 50 XP and 2 stars!")

                if index < len(LOCATIONS) - 1:
                    next_location = LOCATIONS[index + 1]
                    st.success(
                        f"🔓 New Area Unlocked: {next_location['name']}!"
                    )
                else:
                    st.success(
                        "🐉 You completed all four missions! "
                        "You are now a Knowledge Master!"
                    )

                if st.button(
                    "Return to Kingdom Map",
                    key="completed_return_map",
                    use_container_width=True
                ):
                    st.session_state.selected_location = None
                    st.session_state.current_question = None
                    st.session_state.mission_result = None
                    st.rerun()

            # ACTIVE MISSION
            else:

                bank_key = str(index)

                if bank_key not in st.session_state.mission_banks:
                    st.session_state.mission_banks[bank_key] = build_question_bank(
                        notes, 10
                    )

                bank = st.session_state.mission_banks[bank_key]
                progress = st.session_state.mission_progress.get(bank_key, 0)

                st.progress(progress / 10)

                st.caption(
                    f"Question {min(progress + 1, 10)} of 10 · "
                    f"{progress} answered correctly"
                )

                if len(bank) < 10:

                    st.warning(
                        f"I could only create {len(bank)} distinct questions "
                        "from this document. Please upload more complete "
                        "study notes with additional details so this mission "
                        "can contain 10 questions."
                    )

                elif progress >= 10:

                    st.success("🏆 Mission Complete!")
                    st.write("You answered all 10 questions correctly!")

                else:

                    question_data = bank[progress]

                    # CORRECT ANSWER FEEDBACK
                    if st.session_state.mission_result == "correct":

                        st.success("🎉 Correct! Excellent work, adventurer.")
                        st.info(question_data["explanation"])

                        if st.button(
                            "Continue to Next Question ➡️",
                            key=f"continue_question_{index}_{progress}",
                            use_container_width=True
                        ):

                            st.session_state.mission_progress[bank_key] = progress + 1
                            st.session_state.current_question = None
                            st.session_state.mission_result = None

                            if progress + 1 == 10:
                                if location["name"] not in st.session_state.completed_missions:
                                    st.session_state.completed_missions.append(
                                        location["name"]
                                    )
                                    st.session_state.xp += 50
                                    st.session_state.stars += 2

                                st.session_state.reward_earned = True

                            st.rerun()

                    # INCORRECT ANSWER FEEDBACK
                    elif st.session_state.mission_result == "incorrect":

                        st.error("Not quite. Review the explanation and try this question again.")
                        st.write("**Correct answer:** " + question_data["answer"])
                        st.info(question_data["explanation"])

                        if st.button(
                            "Try This Question Again",
                            key=f"retry_question_{index}_{progress}",
                            use_container_width=True
                        ):
                            st.session_state.mission_result = None
                            st.rerun()

                    # DISPLAY QUESTION
                    else:

                        st.markdown("### 📜 Knowledge Challenge")
                        st.write(question_data["question"])

                        selected_answer = st.radio(
                            "Choose the missing word:",
                            question_data["choices"],
                            key=f"answer_{index}_{progress}",
                            index=None
                        )

                        if st.button(
                            "Check Answer",
                            key=f"check_answer_{index}_{progress}",
                            use_container_width=True
                        ):

                            if selected_answer is None:
                                st.warning("Please select an answer first.")

                            else:
                                is_correct = (
                                    selected_answer.lower() == question_data["answer"].lower()
                                )

                                st.session_state.question_history.append({
                                    "mission": location["name"],
                                    "question": question_data["question"],
                                    "your_answer": selected_answer,
                                    "correct_answer": question_data["answer"],
                                    "correct": is_correct,
                                    "explanation": question_data["explanation"]
                                })

                                if is_correct:
                                    st.session_state.mission_result = "correct"
                                else:
                                    st.session_state.mission_result = "incorrect"

                                st.rerun()

        # BYTE COMPANION
        with byte_col:

            st.markdown("### 🤖 Byte")
            st.caption("Your study companion")
            show_byte(notes)

