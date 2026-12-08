"""Send a short summary of the project data to an AI model."""

from openai import OpenAI, OpenAIError


# Groq accepts the OpenAI Python library, so we can keep the client code simple.
AI_PROVIDER = "groq"
AI_SETTINGS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-20b",
    }
}

SYSTEM_PROMPT = (
    "You are a careful data assistant. Answer using only the dataset summary "
    "provided. If it does not contain the answer, say you do not know. "
    "Keep your answer short."
)


def build_data_summary(df, sample_rows=5):
    """Create a compact text summary instead of sending the whole dataset."""
    lines = [
        f"The dataset has {len(df)} rows.",
        f"The columns are: {', '.join(str(column) for column in df.columns)}.",
    ]

    # Give the AI useful statistics for number columns, but not the database row ID.
    numbers = df.select_dtypes(include="number").drop(
        columns=["row_id"], errors="ignore"
    )
    if not numbers.empty:
        summary = numbers.describe().loc[["count", "mean", "min", "max"]]
        lines.append("Numeric column statistics (count, mean, minimum, maximum):")
        lines.append(summary.round(2).to_string())

    # Include short category counts when a text column has a manageable number of values.
    text_columns = df.select_dtypes(exclude="number").columns
    for column in text_columns:
        unique_count = df[column].nunique(dropna=True)
        if 1 < unique_count <= 20:
            counts = df[column].value_counts().head(10)
            count_text = ", ".join(
                f"{name}: {count}" for name, count in counts.items()
            )
            lines.append(f"Rows per {column}: {count_text}")

    # A few example rows help answer simple questions without sending the whole table.
    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    return "\n".join(lines)


def make_client(api_key):
    """Connect the OpenAI library to Groq using the user's private key."""
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key, history=None):
    """Ask a question about the data and return the model's reply as text."""
    if not api_key:
        return "No AI API key is set. See the Ask AI page for setup instructions."

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages.extend(history or [])
    messages.append({"role": "user", "content": question})

    try:
        client = make_client(api_key)
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
        answer = response.choices[0].message.content
        return answer or "The AI returned an empty response. Please try again."
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
