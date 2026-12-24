"""
Career Guidance Agent  (CE-103 Computer Engineering Workshop)

What it does:
    1. Asks about interests
    2. Identifies skills
    3. Suggests possible learning paths

Python topics used (from the course outline):
    - Conditional statements (if / elif / else)
    - Nested loops (input validation loop inside question loop)
    - Dictionaries (career database, user profile)
    - Functions (each step is its own function)

PSEUDOCODE
    START
      show welcome message
      interests = ask_interests()        # user picks from a menu
      skills    = ask_skills()           # user rates themselves 1-5
      for each career in database:
          score = interest points + skill points
      sort careers by score
      show top 3 careers with learning paths
      (later) send profile to an AI model for extra advice
    END
"""

import os

# The AI part is optional: the program still works without it.
try:
    from openai import OpenAI      # works with any OpenAI-compatible API
except ImportError:
    OpenAI = None

# =====================  AI SETTINGS (Groq - free)  =====================
# 1) Get a free key at https://console.groq.com/keys
# 2) Replace XXXXXXXX with your key, inside the quotes.
#    Leave it as XXXXXXXX and the program still runs, just without AI advice.
API_KEY = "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"

BASE_URL = "https://api.groq.com/openai/v1"
AI_MODEL = "openai/gpt-oss-20b"

# To use another provider, only change BASE_URL, AI_MODEL and API_KEY:
#   NVIDIA NIM : "https://integrate.api.nvidia.com/v1"  + "meta/llama-3.3-70b-instruct"
#   OpenRouter : "https://openrouter.ai/api/v1"        + "openai/gpt-oss-120b:free"
# =======================================================================

# ---------------------------------------------------------------
# DATA (dictionaries)
# ---------------------------------------------------------------
INTERESTS = {
    1: "Programming & Software",
    2: "Electronics & Hardware",
    3: "Artificial Intelligence & Data",
    4: "Networks & Security",
    5: "Web & Design",
    6: "Math & Problem Solving",
}

SKILLS = [
    "Programming",
    "Math",
    "Problem solving",
    "Creativity",
    "Electronics",
    "Communication",
]

# Each career: related interests, minimum skill levels, learning path
CAREERS = {
    "Software Developer": {
        "interests": [1, 6],
        "skills": {"Programming": 4, "Problem solving": 4},
        "path": [
            "Learn Python basics (lists, dictionaries, functions)",
            "Learn Git and GitHub",
            "Study data structures and algorithms",
            "Build 2-3 small projects (e.g. Cafe Management System)",
        ],
    },
    "AI / Machine Learning Engineer": {
        "interests": [3, 6, 1],
        "skills": {"Programming": 4, "Math": 4},
        "path": [
            "Strengthen Python and Math (linear algebra, probability)",
            "Learn NumPy, Pandas and Matplotlib",
            "Take a machine learning course (scikit-learn)",
            "Try a small AI project, then deep learning",
        ],
    },
    "Embedded Systems Engineer": {
        "interests": [2, 1],
        "skills": {"Electronics": 4, "Programming": 3},
        "path": [
            "Learn digital logic and circuits",
            "Practice Proteus simulation",
            "Learn C and Arduino / microcontrollers",
            "Build a sensor-based project",
        ],
    },
    "Network / Cyber Security Engineer": {
        "interests": [4, 1],
        "skills": {"Problem solving": 4, "Programming": 3},
        "path": [
            "Learn networking basics (IP, TCP, DNS)",
            "Learn Linux and the command line",
            "Study security fundamentals and ethical hacking",
            "Practice on safe labs (e.g. TryHackMe)",
        ],
    },
    "Web / UI Developer": {
        "interests": [5, 1],
        "skills": {"Creativity": 4, "Programming": 3},
        "path": [
            "Learn HTML, CSS and JavaScript",
            "Learn a framework (React) and responsive design",
            "Study basic UI/UX design",
            "Build a portfolio website",
        ],
    },
    "Hardware / PCB Design Engineer": {
        "interests": [2, 6],
        "skills": {"Electronics": 4, "Math": 3},
        "path": [
            "Master DLD and basic electronics",
            "Learn Proteus and PCB layout",
            "Learn AutoCAD / Visio for diagrams",
            "Design and build a small circuit board",
        ],
    },
    "Data Analyst": {
        "interests": [3, 6],
        "skills": {"Math": 3, "Communication": 3},
        "path": [
            "Learn Excel and basic statistics",
            "Learn Python with Pandas",
            "Learn data visualization",
            "Do a project on a public dataset",
        ],
    },
}


# ---------------------------------------------------------------
# FUNCTIONS
# ---------------------------------------------------------------
def get_number(prompt, low, high):
    """Keep asking until the user types a whole number from low to high."""
    while True:
        text = input(prompt).strip()
        if text.isdigit() and low <= int(text) <= high:
            return int(text)
        print(f"  Please enter a number between {low} and {high}.")


def ask_interests():
    """Step 1: ask the user about their interests (max 3)."""
    print("\n--- STEP 1: YOUR INTERESTS ---")
    for number, name in INTERESTS.items():
        print(f"  {number}. {name}")

    chosen = []
    while len(chosen) < 3:                       # outer loop: up to 3 picks
        pick = get_number(f"Pick interest #{len(chosen) + 1} (0 to finish): ",
                          0, len(INTERESTS))    # inner loop inside get_number
        if pick == 0:
            if len(chosen) == 0:
                print("  Please pick at least one interest.")
                continue
            break
        elif pick in chosen:
            print("  You already picked that one.")
        else:
            chosen.append(pick)
    return chosen


def ask_skills():
    """Step 2: ask the user to rate each skill from 1 to 5."""
    print("\n--- STEP 2: YOUR SKILLS ---")
    print("Rate yourself from 1 (beginner) to 5 (very strong).")
    ratings = {}
    for skill in SKILLS:
        ratings[skill] = get_number(f"  {skill}: ", 1, 5)
    return ratings


def score_career(career, interests, ratings):
    """Give one career a score based on interests and skills."""
    score = 0
    for interest in career["interests"]:
        if interest in interests:
            score += 3                           # interest match

    for skill, needed in career["skills"].items():
        have = ratings[skill]
        if have >= needed:
            score += 2                           # skill is enough
        elif have == needed - 1:
            score += 1                           # almost there
    return score


def rank_careers(interests, ratings):
    """Score every career and return them sorted, best first."""
    results = {}
    for name, career in CAREERS.items():
        results[name] = score_career(career, interests, ratings)
    return sorted(results.items(), key=lambda item: item[1], reverse=True)


def skill_gaps(career, ratings):
    """List the skills the user should improve for this career."""
    gaps = []
    for skill, needed in career["skills"].items():
        if ratings[skill] < needed:
            gaps.append(f"{skill} (you: {ratings[skill]}, needed: {needed})")
    return gaps


def show_results(ranked, ratings):
    """Step 3: show the top 3 careers and their learning paths."""
    print("\n--- STEP 3: SUGGESTED CAREERS & LEARNING PATHS ---")
    for place, (name, score) in enumerate(ranked[:3], start=1):
        career = CAREERS[name]
        if score >= 8:
            fit = "Excellent fit"
        elif score >= 5:
            fit = "Good fit"
        else:
            fit = "Possible fit"

        print(f"\n#{place} {name}  [{fit}, score {score}]")

        gaps = skill_gaps(career, ratings)
        if gaps:
            print("  Skills to improve: " + ", ".join(gaps))
        else:
            print("  Your skills already match this career.")

        print("  Learning path:")
        for step_no, step in enumerate(career["path"], start=1):
            print(f"    {step_no}. {step}")


def get_ai_advice(interests, ratings, ranked):
    """
    Send the user's profile to an AI model (Groq by default) and return
    personal advice. Returns None if the AI is not available (no library,
    no API key, no internet), so the rest of the program keeps working.
    """
    # Tell the user clearly why the AI part is skipped (never fail silently)
    if OpenAI is None:
        print("\n(AI skipped: the 'openai' library is not installed for this "
              "Python. Run: python -m pip install openai)")
        return None
    if API_KEY == "XXXXXXXX" or API_KEY.strip() == "":
        print("\n(AI skipped: put your API key in API_KEY near the top "
              "of the file.)")
        return None

    # Build a text summary of the profile (uses dictionaries and loops)
    interest_names = [INTERESTS[i] for i in interests]
    skill_text = ", ".join(f"{k}: {v}/5" for k, v in ratings.items())
    top_names = [name for name, score in ranked[:3]]

    prompt = (
        "You are a friendly career counselor for a first-semester "
        "Computer Engineering student.\n"
        f"Interests: {', '.join(interest_names)}\n"
        f"Skills (1-5): {skill_text}\n"
        f"Careers suggested by my program: {', '.join(top_names)}\n\n"
        "In under 120 words, give short, practical advice on what to "
        "learn in the next 3 months. Use simple English."
    )

    try:
        client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
        reply = client.chat.completions.create(
            model=AI_MODEL,
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
            extra_body={"reasoning_effort": "low"},   # think less, answer faster
        )
        text = reply.choices[0].message.content
        if not text or not text.strip():
            print("\n(AI skipped: the AI sent an empty reply. Try again.)")
            return None
        return text
    except Exception as error:                  # no internet, bad key, etc.
        print(f"\n(AI advice not available: {error})")
        return None


def main():
    print("=" * 50)
    print("      CAREER GUIDANCE AGENT")
    print("=" * 50)
    print("I will ask about your interests and skills,")
    print("then suggest careers and learning paths.")

    while True:                                  #if the user want to try again
        interests = ask_interests()
        ratings = ask_skills()
        ranked = rank_careers(interests, ratings)
        show_results(ranked, ratings)

        advice = get_ai_advice(interests, ratings, ranked)
        if advice:
            print("\n--- AI ADVICE ---")
            print(advice)

        again = input("\nTry again? (y/n): ").strip().lower()
        if again != "y":
            print("Good luck with your career journey!")
            break


if __name__ == "__main__":
    main()
    input("\nPress Enter to exit...")