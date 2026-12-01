POSITIVE_WORDS = {
    "good", "great", "excellent", "amazing", "love", "loved",
    "helpful", "easy", "fast", "best", "happy", "useful",
    "fantastic", "awesome", "recommend", "perfect", "smooth",
}

NEGATIVE_WORDS = {
    "bad", "poor", "terrible", "awful", "hate", "hated",
    "slow", "bug", "bugs", "broken", "crash", "crashes",
    "confusing", "difficult", "worst", "disappointed", "disappointing",
    "useless", "frustrating", "issue", "issues", "problem", "problems",
}

TOPIC_KEYWORDS = {
    "usability": {"easy", "simple", "confusing", "difficult", "usability", "interface", "ui"},
    "performance": {"fast", "slow", "speed", "performance", "loading", "lag"},
    "reliability": {"bug", "bugs", "crash", "crashes", "broken", "error", "issue", "issues"},
    "support": {"support", "help", "service", "response", "team"},
    "pricing": {"price", "pricing", "cost", "expensive", "cheap", "value"},
    "features": {"feature", "features", "functionality", "integration", "report", "reports"},
}


def analyze_feedback(comment: str, rating: int) -> tuple[str, float, list[str]]:
    words = {
        word.strip(".,!?;:()[]\"'")
        .lower()
        for word in comment.split()
        if word.strip(".,!?;:()[]\"'")
    }

    positive_hits = len(words & POSITIVE_WORDS)
    negative_hits = len(words & NEGATIVE_WORDS)

    score = (rating - 3) / 2.0 + (positive_hits - negative_hits) * 0.15
    score = max(-1.0, min(1.0, score))

    if score > 0.15:
        sentiment = "positive"
    elif score < -0.15:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    topics = [
        topic
        for topic, keywords in TOPIC_KEYWORDS.items()
        if words & keywords
    ]

    return sentiment, round(score, 3), topics