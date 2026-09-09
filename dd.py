import streamlit as st
from openai import OpenAI
import os
import requests
from dotenv import load_dotenv

load_dotenv()


# =========================================================
# Initialize Hugging Face Client
# =========================================================

HF_TOKEN = os.getenv("HF_TOKEN")

if not HF_TOKEN:
    st.error("HF_TOKEN was not found. Please check your .env file.")
    st.stop()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)


# =========================================================
# Web Search
# =========================================================

def web_search(query, num_results=5):

    SERPER_API_KEY = os.getenv("SERPER_API_KEY")

    if not SERPER_API_KEY:
        return []

    url = "https://google.serper.dev/search"

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "q": query,
        "gl": "eg",
        "hl": "en",
        "num": num_results
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        results = []

        for item in data.get("organic", []):

            title = item.get("title", "").strip()
            link = item.get("link", "").strip()
            snippet = item.get("snippet", "").strip()

            if title and link and snippet:

                results.append({
                    "title": title,
                    "link": link,
                    "snippet": snippet
                })

        return results

    except Exception as e:

        st.warning(f"Web search error: {e}")

        return []


# =========================================================
# Page Title
# =========================================================

st.title("Egypt Tour Planner Chatbot")


# =========================================================
# Questions in Different Languages
# =========================================================

travel_questions = {

    "English": [

        "What place do you want to visit in Egypt?",

        "Do you prefer to visit historical/archaeological sites or natural/marine sites?",

        "How many hours or days do you have available for the tour?",

        "Do you travel alone or with family/friends?",

        "Do you like to shop and buy souvenirs, or do you focus on visiting and taking pictures?",

        "What is your budget for the tour? Do you prefer something economical or luxury?"

    ],

    "Arabic": [

        "ما المكان الذي ترغب بزيارته في مصر؟",

        "هل تفضل زيارة المواقع التاريخية/الأثرية أم المواقع الطبيعية/البحرية؟",

        "كم عدد الساعات أو الأيام المتاحة لديك للجولة؟",

        "هل تسافر وحدك أم مع العائلة/الأصدقاء؟",

        "هل تحب التسوق وشراء الهدايا التذكارية أم تركز على الزيارة والتقاط الصور؟",

        "ما هي ميزانيتك للجولة؟ هل تفضل شيئًا اقتصاديًا أم فاخرًا؟"

    ],

    "Russian": [

        "Какое место вы хотите посетить в Египте?",

        "Вы предпочитаете посещать исторические/археологические места или природные/морские места?",

        "Сколько часов или дней у вас есть на тур?",

        "Вы путешествуете в одиночку или с семьей/друзьями?",

        "Вы любите делать покупки и покупать сувениры, или вы сосредотачиваетесь на посещении и фотографировании?",

        "Каков ваш бюджет на тур? Вы предпочитаете что-то экономичное или роскошное?"

    ],

    "German": [

        "Welchen Ort möchten Sie in Ägypten besuchen?",

        "Bevorzugen Sie historische/archäologische Stätten oder Natur-/Meeresschutzgebiete?",

        "Wie viele Stunden oder Tage stehen Ihnen für die Tour zur Verfügung?",

        "Reisen Sie alleine oder mit Familie/Freunden?",

        "Kaufen Sie gerne ein und kaufen Sie Souvenirs, oder konzentrieren Sie sich auf Besichtigungen und Fotografieren?",

        "Wie hoch ist Ihr Budget für die Tour? Bevorzugen Sie etwas Preisgünstiges oder Luxuriöses?"

    ]
}


# =========================================================
# Button Texts
# =========================================================

button_texts = {

    "English": {

        "next_question": "Next Question",

        "generate_itinerary": "Generate Itinerary",

        "escape_generate": "Escape and Generate Itinerary",

        "generating": "Thank you for answering the questions. Generating your personalized itinerary...",

        "suggested_itinerary": "Your Suggested Itinerary:"

    },

    "Arabic": {

        "next_question": "السؤال التالي",

        "generate_itinerary": "إنشاء خط سير الرحلة",

        "escape_generate": "تجاوز وإنشاء خط سير الرحلة",

        "generating": "شكراً لإجابتك على الأسئلة. جاري إنشاء خط سير رحلتك المخصص...",

        "suggested_itinerary": "خط سير الرحلة المقترح لك:"

    },

    "Russian": {

        "next_question": "Следующий вопрос",

        "generate_itinerary": "Сформировать маршрут",

        "escape_generate": "Пропустить и сформировать маршрут",

        "generating": "Спасибо за ответы на вопросы. Формируем ваш персональный маршрут...",

        "suggested_itinerary": "Ваш предложенный маршрут:"

    },

    "German": {

        "next_question": "Nächste Frage",

        "generate_itinerary": "Reiseroute generieren",

        "escape_generate": "Überspringen und Reiseroute generieren",

        "generating": "Vielen Dank für die Beantwortung der Fragen. Ihre personalisierte Reiseroute wird generiert...",

        "suggested_itinerary": "Ihre vorgeschlagene Reiseroute:"

    }
}


# =========================================================
# Session State
# =========================================================

if "selected_language" not in st.session_state:

    st.session_state.selected_language = None

if "user_answers" not in st.session_state:

    st.session_state.user_answers = {}

if "current_question_index" not in st.session_state:

    st.session_state.current_question_index = 0

if "itinerary" not in st.session_state:

    st.session_state.itinerary = None


# =========================================================
# Generate Itinerary
# =========================================================

def generate_itinerary(answers, language):

    """
    Generate a personalized Egypt itinerary
    using Hugging Face Inference Providers.
    """

    # -----------------------------------------------------
    # Create Prompt
    # -----------------------------------------------------

    prompt = f"""
You are an expert Egypt travel planner.

Create a personalized travel itinerary for a trip to Egypt.

The user's preferred language is: {language}

The user's preferences are:

"""
        # IMPORTANT:
    # The final itinerary MUST be written entirely
    # in the selected language.

    language_instruction = {
        "English": "Write the entire final itinerary in English.",
        "Arabic": "اكتب خط سير الرحلة بالكامل باللغة العربية فقط.",
        "Russian": "Напишите весь окончательный маршрут полностью на русском языке.",
        "German": "Schreiben Sie die gesamte endgültige Reiseroute vollständig auf Deutsch."
    }

    prompt += f"""

IMPORTANT LANGUAGE RULE:
{language_instruction.get(language, "Write the entire final itinerary in English.")}

Do NOT write the itinerary in another language.
Do NOT translate the selected language into English.
The final answer, including headings, descriptions, tips, and explanations,
MUST be written entirely in the selected language.
"""

    valid_answers = []

    for question, answer in answers.items():

        if answer and answer.strip().lower() != "skip":

            valid_answers.append((question, answer))

            prompt += f"- {question}: {answer}\n"


    # -----------------------------------------------------
    # Default Prompt
    # -----------------------------------------------------

    if not valid_answers:

        default_prompts = {

            "English":
                """
Generate a general 3-day itinerary for visiting
the highlights of Cairo, Egypt, including historical
and cultural sites.
""",

            "Arabic":
                """
قم بإنشاء خط سير رحلة عام لمدة 3 أيام
لزيارة أبرز معالم القاهرة في مصر،
بما في ذلك المواقع التاريخية والثقافية.
""",

            "Russian":
                """
Создайте общий 3-дневный маршрут
для посещения основных достопримечательностей
Каира, Египет, включая исторические и культурные места.
""",

            "German":
                """
Erstellen Sie eine allgemeine 3-Tages-Reiseroute
für den Besuch der wichtigsten Sehenswürdigkeiten
von Kairo, Ägypten, einschließlich historischer
und kultureller Orte.
"""

        }

        prompt = default_prompts.get(
            language,
            default_prompts["English"]
        )

        prompt += f"""

IMPORTANT:
The entire final answer MUST be written in {language}.
Do NOT answer in English unless English is the selected language.
"""

    else:

        prompt += """

Please create a clear and practical day-by-day itinerary.

Important instructions:

1. Write the entire answer in the user's selected language.

2. Organize the itinerary by Day 1, Day 2, Day 3, etc.

3. Consider the user's destination and preferences.

4. Consider the available time.

5. Consider whether the user travels alone, with family, or friends.

6. Consider shopping preferences.

7. Consider the user's budget.

8. Suggest suitable attractions and activities in Egypt.

9. Suggest reasonable transportation options.

10. Do not create an unrealistic schedule.

11. If the user provides a specific number of days, follow it.

12. Keep the answer clear and useful.

13. Do not invent tourist attractions.

14. Do not mix attractions from different cities as if they are close.

15. Do not invent exact ticket prices.

16. Prefer official Egyptian tourism and government sources.

17. Use ONLY the verified search information provided below
    as factual evidence.

18. If the search results do not provide enough information,
    do not make up information.

19. Keep the itinerary geographically logical.

20. End the itinerary with a section called "Practical Tips"
    in the user's selected language.

21. The Practical Tips section must contain 3 to 5 short,
    useful tips.

22. Practical Tips must ONLY contain information supported
    by the verified search results.

23. Do not stop after writing the Practical Tips heading.
    Complete the section before ending the answer.

24. Keep the answer concise enough to finish completely.

25. Do not provide unsupported prices, opening hours,
    travel times, addresses, availability, or other exact facts.

"""


    # =====================================================
    # SEARCH
    # =====================================================

    if valid_answers:

        destination = valid_answers[0][1]

        preference = (
            valid_answers[1][1]
            if len(valid_answers) > 1
            else "tourism"
        )

    else:

        destination = "Cairo"
        preference = "general tourism"


    # -----------------------------------------------------
    # Improved Search Queries
    # -----------------------------------------------------

    search_queries = [

        # Official Egypt Tourism
        f'site:experienceegypt.eg "{destination}" attractions',

        f'site:experienceegypt.eg "{destination}" tourism',

        f'site:experienceegypt.eg "{destination}" places to visit',

        # Official monuments
        f'site:egymonuments.gov.eg "{destination}"',

        f'site:egymonuments.gov.eg "{destination}" monuments',

        # Destination + user preference
        f'"{destination}" Egypt attractions "{preference}"',

        f'"{destination}" Egypt places to visit "{preference}"',

        # More variety
        f'"{destination}" Egypt historical sites',

        f'"{destination}" Egypt cultural attractions',

        f'"{destination}" Egypt markets shopping',

        # Government tourism
        f'site:gov.eg "{destination}" tourism'

    ]


    search_results = []

    seen_links = set()


    with st.spinner(
        "Searching for updated Egypt tourism information..."
    ):

        for query in search_queries:

            results = web_search(
                query,
                num_results=5
            )

            for result in results:

                link = result.get("link", "").strip()

                if link and link not in seen_links:

                    seen_links.add(link)

                    search_results.append(result)

                if len(search_results) >= 20:

                    break

            if len(search_results) >= 20:

                break


    # =====================================================
    # Separate Official Sources
    # =====================================================

    official_results = []

    other_results = []


    for result in search_results:

        link = result.get("link", "").lower()

        if (
            "experienceegypt.eg" in link
            or "egymonuments.gov.eg" in link
            or ".gov.eg" in link
        ):

            official_results.append(result)

        else:

            other_results.append(result)


    # Put official sources first

    prioritized_results = (
        official_results + other_results
    )


    # Keep maximum 12 results

    prioritized_results = prioritized_results[:12]


    # =====================================================
    # Add Search Results to Prompt
    # =====================================================

    if prioritized_results:

        prompt += """

=====================================================
VERIFIED WEB SOURCES
=====================================================

The following search results are the factual evidence
available to you.

"""

        for i, result in enumerate(
            prioritized_results,
            start=1
        ):

            prompt += f"""

SOURCE {i}

Title:

{result["title"]}

URL:

{result["link"]}

Information:

{result["snippet"]}

"""


        # -------------------------------------------------
        # Strong Verification Rules
        # -------------------------------------------------

        prompt += """

=====================================================
STRICT VERIFICATION RULES
=====================================================

IMPORTANT:

The search results above are the PRIMARY factual source.

You MUST NOT rely on your general knowledge when selecting
specific tourist places.

A specific place is VERIFIED only when its actual name
appears explicitly in the Title or Information of at least
one provided source.

-----------------------------------------------------

ALLOWED PLACES
-----------------------------------------------------

You may ONLY recommend specific:

- tourist attractions
- museums
- mosques
- churches
- markets
- restaurants
- hotels
- activities
- tourist locations

when their exact names are explicitly supported by
the provided search results.

-----------------------------------------------------

NO HALLUCINATIONS
-----------------------------------------------------

Do NOT invent:

- tourist attractions
- museums
- markets
- restaurants
- activities
- hotels
- transportation services
- ticket prices
- transportation prices
- opening hours
- travel times
- addresses
- availability

Do not turn a generic description into a specific
place name.

Do not use common knowledge as evidence.

Do not assume that a place exists, is open, is cheap,
is nearby, or is suitable for the user's budget.

-----------------------------------------------------

NO UNVERIFIED GENERAL RECOMMENDATIONS
-----------------------------------------------------

Do NOT add unsupported statements such as:

- "enjoy local food"
- "visit a nearby cafe"
- "take photos"
- "walk around"
- "use public transportation"
- "stay in a cheap hostel"
- "buy souvenirs"

unless the provided search results explicitly support
that recommendation.

-----------------------------------------------------

NO REPETITION
-----------------------------------------------------

Do NOT repeat the same attraction on different days
unless the user explicitly asks to revisit it.

Prefer different verified attractions on different days.

If there are not enough verified attractions for the
requested number of days, DO NOT invent or repeat places.

Use a lighter schedule instead.

-----------------------------------------------------

PRICES AND BUDGET
-----------------------------------------------------

Never invent or estimate prices.

Do not say that the user's budget is enough,
affordable, suitable, or sufficient unless verified
prices are explicitly provided.

If prices are not available, simply do not provide
numerical prices or budget conclusions.

-----------------------------------------------------

TRANSPORTATION
-----------------------------------------------------

Only recommend a specific transportation service,
metro line, station, bus, taxi service, or route if it
is explicitly supported by the search results.

Do not invent transportation details.

Do not invent travel times or distances.

-----------------------------------------------------

GEOGRAPHY
-----------------------------------------------------

Keep the itinerary geographically logical.

Do NOT combine attractions from different cities
as if they are close.

Do NOT claim that two places are nearby or within
walking distance unless explicitly supported.

Do NOT invent distances or travel times.

-----------------------------------------------------

OFFICIAL SOURCES
-----------------------------------------------------

Prefer information from:

- experienceegypt.eg
- egymonuments.gov.eg
- official Egyptian government sources

If official sources and other sources disagree,
prefer the official source.

Avoid social media sources when official sources
provide sufficient information.

-----------------------------------------------------

SOURCE LIST
-----------------------------------------------------

At the end of the itinerary, include a short
"Sources" section.

Only include URLs that appear EXACTLY in the
provided search results.

Never create, modify, or guess a URL.

-----------------------------------------------------

FINAL QUALITY CHECK
-----------------------------------------------------

Before answering, verify every specific place,
price, transportation detail, opening time,
distance, and travel-time claim against the
provided sources.

If something is not supported, REMOVE IT.

Do not replace missing information with a guess.

The final answer must be conservative rather than creative.

Complete the entire itinerary, including:

1. Day-by-day itinerary

2. Transportation tips, only if supported

3. Budget information, only if supported

4. Practical Tips

5. Sources

Do not stop at a heading.

"""


    else:

        prompt += """

=====================================================
NO VERIFIED WEB SOURCES
=====================================================

No reliable web search results are available.

Do not provide specific tourist attractions,
exact prices, opening hours, addresses,
travel times, or availability.

Do not invent information.

Keep the itinerary general and clearly state
when specific information could not be verified.

"""


# -----------------------------------------------------
# Call Hugging Face
# -----------------------------------------------------

    try:

        completion = client.chat.completions.create(

            model="openai/gpt-oss-20b:fastest",

            messages=[

                {
                    "role": "system",

                    "content": (
                        "You are a helpful and knowledgeable "
                        "Egypt tourism assistant. "
                        "You must follow the verification rules "
                        "provided in the user's prompt."
                    )
                },

                {
                    "role": "user",

                    "content": prompt
                }

            ],

            temperature=0.4,

            max_tokens=5000

        )


        if completion.choices:

            itinerary_text = (
                completion.choices[0].message.content
            )

            if itinerary_text:

                return itinerary_text

            st.error(
                "The model returned an empty response."
            )

            return None


        st.error(
            "No response was returned by the model."
        )

        return None


    except Exception as e:

        st.error("Hugging Face API Error:")

        st.code(str(e))

        return None


# =========================================================
# Language Selection
# =========================================================

if st.session_state.selected_language is None:

    st.subheader(
        "Please select your preferred language:"
    )

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        if st.button("English 🇺🇸", key="language_english"):

            st.session_state.selected_language = "English"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


    with col2:

        if st.button("Arabic 🇪🇬", key="language_arabic"):

            st.session_state.selected_language = "Arabic"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


    with col3:

        if st.button("Russian 🇷🇺", key="language_russian"):

            st.session_state.selected_language = "Russian"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


    with col4:

        if st.button("German 🇩🇪", key="language_german"):

            st.session_state.selected_language = "German"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


# =========================================================
# Change Language
# =========================================================

if st.session_state.selected_language:

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        if st.button(
            "English 🇺🇸",
            key="change_english"
        ):

            st.session_state.selected_language = "English"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


    with col2:

        if st.button(
            "Arabic 🇪🇬",
            key="change_arabic"
        ):

            st.session_state.selected_language = "Arabic"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


    with col3:

        if st.button(
            "Russian 🇷🇺",
            key="change_russian"
        ):

            st.session_state.selected_language = "Russian"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


    with col4:

        if st.button(
            "German 🇩🇪",
            key="change_german"
        ):

            st.session_state.selected_language = "German"

            st.session_state.user_answers = {}

            st.session_state.current_question_index = 0

            st.session_state.itinerary = None

            st.rerun()


# =========================================================
# Questions
# =========================================================

if st.session_state.selected_language:

    language = st.session_state.selected_language

    st.write(
        f"Language selected: {language}"
    )

    current_questions = travel_questions[language]

    current_button_texts = button_texts[language]


    # -----------------------------------------------------
    # Display Current Question
    # -----------------------------------------------------

    if (
        st.session_state.current_question_index
        < len(current_questions)
    ):

        current_question = current_questions[
            st.session_state.current_question_index
        ]


        user_input = st.text_input(

            current_question,

            key=(
                f"question_"
                f"{st.session_state.current_question_index}_"
                f"{language}"
            )

        )


        # -------------------------------------------------
        # Save Answer
        # -------------------------------------------------

        if user_input:

            st.session_state.user_answers[
                current_question
            ] = user_input


        # -------------------------------------------------
        # Buttons
        # -------------------------------------------------

        col_next, col_escape = st.columns(2)


        with col_next:

            button_text = (

                current_button_texts["next_question"]

                if st.session_state.current_question_index
                < len(current_questions) - 1

                else current_button_texts[
                    "generate_itinerary"
                ]

            )


            if st.button(button_text):

                st.session_state.current_question_index += 1

                st.rerun()


        with col_escape:

            if st.button(
                current_button_texts[
                    "escape_generate"
                ],
                key="escape_generate_button"
            ):

                # Skip the remaining questions
                # and generate the itinerary
                # using any answers already provided.

                st.session_state.current_question_index = (
                    len(current_questions)
                )

                st.session_state.itinerary = None

                result = generate_itinerary(
                    st.session_state.user_answers,
                    st.session_state.selected_language
                )

                if result:
                    st.session_state.itinerary = result

                st.rerun()


    # =====================================================
    # Generate Itinerary
    # =====================================================

    if (
        st.session_state.current_question_index
        >= len(current_questions)
    ):

        if st.session_state.itinerary is None:

            st.write(
                current_button_texts["generating"]
            )


            result = generate_itinerary(

                st.session_state.user_answers,

                st.session_state.selected_language

            )


            # ---------------------------------------------
            # Save only successful result
            # ---------------------------------------------

            if result:

                st.session_state.itinerary = result

                st.rerun()


        # -------------------------------------------------
        # Display Result
        # -------------------------------------------------

        if st.session_state.itinerary:

            st.subheader(
                current_button_texts[
                    "suggested_itinerary"
                ]
            )

            st.markdown(
                st.session_state.itinerary
            )
