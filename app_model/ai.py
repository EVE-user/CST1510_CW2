"""
ai.py - Week 12: ask an AI model questions about your own data.

Groq (free tier) and OpenAI both use the `openai` library, so the code is the same.
Only the settings below change.
"""
from openai import OpenAI, OpenAIError

# ---- Settings ------------------------------------------------------------------
AI_PROVIDER = "gemini"# "groq" or "openai"
AI_SETTINGS = {
    "gemini": {
   "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "model":"gemini-3.5-flash-lite"
}
}
# Model names change over time. If you get a "model not found" error, look at the
# provider's current model list and paste a current name into "model" above.


SYSTEM_PROMPT = (
    "You are a helpful data assistant inside Covid Pedia. "
    "Never show code, Python formulas, SQL queries or technical implementation steps. "
    "You are given information from the application's COVID-19 dataset. "
    "Analyse the provided information internally and give only the final answer. "
    "Use only the information provided in the dataset. "
    "Do not invent facts or make unsupported assumptions. "
    "If the information is unavailable, say 'The data does not provide that information.' "
    "Answer in simple, clear English. "
    "Keep responses short and concise."
)




def build_data_summary(df, sample_rows=5):
    """Turn a DataFrame into a short piece of text the AI can read."""

    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]

    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())

    for column in df.select_dtypes(exclude="number").columns:
        if 1 < df[column].nunique() <= 20:
            counts = df[column].value_counts().head(10)
            lines.append(f"Rows per {column}: " + ", ".join(f"{k}: {v}" for k, v in counts.items()))

    if "country" in df.columns and "cases" in df.columns:
        # Country with the most cases
        top_country = df.loc[df["cases"].idxmax()]

        lines.append(
            f"Country with the most cases: {top_country['country']} "
            f"with {top_country['cases']:,} cases."
        )

        # Country or countries with the least cases
        min_cases = df["cases"].min()

        least_countries = df.loc[
            df["cases"] == min_cases, "country"
        ].tolist()

        lines.append(
            f"Country or countries with the least cases: "
            f"{', '.join(least_countries)} ({int(min_cases)} cases)."
        )

    lines.append("Full COVID-19 dataset:")
    lines.append(df.to_string(index=False))
    return "\n".join(lines)

def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client:  can be passed in for testing, so no real network call is made.
    """
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": "Dataset information: " + build_data_summary(df)},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content