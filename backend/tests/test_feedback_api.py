def feedback_payload(
    customer_name: str = "Alice Johnson",
    email: str = "alice@example.com",
    product: str = "AI Assistant",
    rating: int = 5,
    comment: str = "Great product, very helpful and easy to use.",
) -> dict:
    return {
        "customer_name": customer_name,
        "email": email,
        "product": product,
        "rating": rating,
        "comment": comment,
    }


def test_health_check(test_client):
    response = test_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_feedback(test_client):
    response = test_client.post("/feedback", json=feedback_payload())

    assert response.status_code == 201

    data = response.json()
    assert data["customer_name"] == "Alice Johnson"
    assert data["product"] == "AI Assistant"
    assert data["rating"] == 5
    assert data["sentiment"] == "positive"
    assert "usability" in data["topics"]


def test_create_feedback_validation_error(test_client):
    payload = feedback_payload(rating=6)

    response = test_client.post("/feedback", json=payload)

    assert response.status_code == 422


def test_list_feedback(test_client):
    test_client.post("/feedback", json=feedback_payload())
    test_client.post(
        "/feedback",
        json=feedback_payload(
            customer_name="Bob Smith",
            email="bob@example.com",
            product="Data Platform",
            rating=2,
            comment="The application is slow and has bugs.",
        ),
    )

    response = test_client.get("/feedback")

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_list_feedback_filters_by_sentiment(test_client):
    test_client.post("/feedback", json=feedback_payload())
    test_client.post(
        "/feedback",
        json=feedback_payload(
            customer_name="Bob Smith",
            email="bob@example.com",
            product="Data Platform",
            rating=2,
            comment="The application is slow and has bugs.",
        ),
    )

    response = test_client.get("/feedback?sentiment=negative")

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["sentiment"] == "negative"


def test_get_feedback_by_id(test_client):
    create_response = test_client.post("/feedback", json=feedback_payload())
    feedback_id = create_response.json()["id"]

    response = test_client.get(f"/feedback/{feedback_id}")

    assert response.status_code == 200
    assert response.json()["id"] == feedback_id


def test_get_missing_feedback(test_client):
    response = test_client.get("/feedback/999")

    assert response.status_code == 404


def test_metrics(test_client):
    test_client.post("/feedback", json=feedback_payload())
    test_client.post(
        "/feedback",
        json=feedback_payload(
            customer_name="Bob Smith",
            email="bob@example.com",
            product="Data Platform",
            rating=2,
            comment="The application is slow and has bugs.",
        ),
    )

    response = test_client.get("/feedback/metrics")

    assert response.status_code == 200

    data = response.json()
    assert data["total_feedback"] == 2
    assert data["average_rating"] == 3.5
    assert data["sentiment_counts"]["positive"] == 1
    assert data["sentiment_counts"]["negative"] == 1
    assert data["rating_distribution"]["5"] == 1
    assert data["rating_distribution"]["2"] == 1