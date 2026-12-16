"""FinScope's local Streamlit application entry point."""

from collections import Counter

import streamlit as st

from analysis import analyze_headlines
from data import load_demo_headlines, parse_uploaded_csv
from evaluation import evaluate_predictions
from events import extract_event_type
from sentiment import analyze_sentiment


st.set_page_config(page_title="FinScope", page_icon="📊", layout="wide")

st.title("FinScope")
st.caption("Explore the language and event types in financial news headlines.")

st.info(
    "The examples on this page are synthetic demo data created for learning. "
    "They are not live news or evidence of real-world performance."
)

headlines = load_demo_headlines()
example_options = ["Choose a demo headline…"] + [
    item["headline"] for item in headlines
]
selected_example = st.selectbox("Browse a demo headline", example_options)

default_headline = "" if selected_example == example_options[0] else selected_example
headline_text = st.text_area(
    "Headline to explore",
    value=default_headline,
    height=110,
    help="Choose a demo headline above or type your own.",
)

if headline_text.strip():
    st.subheader("Headline preview")
    st.write(headline_text.strip())

    if st.button("Analyze headline", type="primary"):
        sentiment = analyze_sentiment(headline_text)
        event = extract_event_type(headline_text)
        left, right = st.columns(2)
        left.metric("Predicted sentiment", sentiment["label"])
        right.metric("Predicted event type", event["event_type"])
        st.caption(f"Sentiment word score: {sentiment['score']}")

        st.write(
            "Positive word matches:",
            ", ".join(sentiment["positive_matches"]) or "None",
        )
        st.write(
            "Negative word matches:",
            ", ".join(sentiment["negative_matches"]) or "None",
        )
        if not sentiment["positive_matches"] and not sentiment["negative_matches"]:
            st.caption(
                "No words from the current lists matched, so this baseline "
                "assigns a neutral label. That does not prove the wording is neutral."
            )

        st.write("Matched event keywords:")
        if event["matched_categories"]:
            for category, matches in event["matched_categories"].items():
                st.write(f"{category}: {', '.join(matches)}")
            if event["event_type"] == "Ambiguous":
                st.caption(
                    "The leading categories tied. Review the headline instead "
                    "of treating this result as certain."
                )
        else:
            st.caption(
                "No event keywords matched. Unclassified does not mean that "
                "the headline contains no event."
            )
else:
    st.caption("Choose an example or enter a headline to preview it here.")

with st.expander("How the sentiment score works"):
    st.write(
        "FinScope lowercases the headline, finds whole-word matches in two "
        "hand-written lists, and counts each occurrence. Each positive match "
        "adds 1; each negative match subtracts 1. A score above zero is Positive, "
        "below zero is Negative, and a score of zero is Neutral."
    )
    st.caption(
        "This simple baseline does not understand negation, context, or irony. "
        "For example, a word can sound positive in one headline and negative in "
        "another. Its labels are predictions to evaluate, not investment advice."
    )

with st.expander("How event type is selected"):
    st.write(
        "FinScope looks for whole-word or whole-phrase matches in keyword lists "
        "for earnings, regulatory news, legal issues, partnerships, operations, "
        "and macroeconomic events. The category with the most different matches "
        "is selected. A tie is shown as Ambiguous; no matches are shown as "
        "Unclassified."
    )
    st.caption(
        "These are hand-written keyword rules. They can miss unfamiliar wording "
        "or match a word in the wrong context, so inspect the evidence."
    )

with st.expander("About the demo data"):
    st.write(
        "Each row is an invented practice headline. It has an ID and a data "
        "type, but no human reference label. Sentiment and event labels shown "
        "after analysis are FinScope predictions."
    )

st.divider()
st.caption(
    "Sentiment describes headline wording. FinScope does not predict "
    "share prices or provide investment advice."
)

st.divider()
st.header("Headline dashboard")
dashboard_source = st.selectbox(
    "Dashboard data source",
    ["Demo headlines", "Upload a CSV"],
)

dashboard_rows = None
if dashboard_source == "Demo headlines":
    dashboard_rows = load_demo_headlines()
    st.caption("These are synthetic examples for demonstrating the dashboard.")
else:
    st.caption(
        "Required column: headline. Optional reference columns: "
        "reference_sentiment and reference_event_type."
    )
    st.caption(
        "Sentiment labels: Positive, Neutral, Negative. Event labels: Earnings, "
        "Regulatory, Legal, Partnership, Operations, Macroeconomic, Other, or "
        "Ambiguous. Leave a reference cell blank when it has not been labeled."
    )
    st.code(
        "headline,reference_sentiment,reference_event_type\n"
        "Example headline,Positive,Earnings",
        language="csv",
    )
    st.caption("Format illustration only; these are not project data or evidence.")
    st.info(
        "The machine running FinScope processes this file. FinScope does not "
        "save the uploaded CSV to disk; only upload data you have permission to use.",
        title="Before uploading",
    )
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],
        help="CSV files must use UTF-8 text and include a headline column.",
    )
    if uploaded_file is None:
        st.info("Upload a CSV to build a dashboard from your headlines.")
    else:
        try:
            dashboard_rows = parse_uploaded_csv(uploaded_file.getvalue())
        except ValueError as error:
            st.error(str(error), title="Could not read this CSV")
        else:
            st.caption(f"Loaded {len(dashboard_rows)} user-uploaded headlines.")
            if any(
                row["reference_sentiment"] or row["reference_event_type"]
                for row in dashboard_rows
            ):
                st.info(
                    "Reference labels are shown as uploaded. Confirm they were "
                    "assigned independently by a person before using them for evaluation."
                )

if dashboard_rows:
    dashboard_results = analyze_headlines(dashboard_rows)
    st.metric("Headlines analyzed", len(dashboard_results), border=True)

    sentiment_order = ["Positive", "Neutral", "Negative"]
    event_order = [
        "Earnings",
        "Regulatory",
        "Legal",
        "Partnership",
        "Operations",
        "Macroeconomic",
        "Ambiguous",
        "Unclassified",
    ]
    sentiment_counts = Counter(
        row["predicted_sentiment"] for row in dashboard_results
    )
    event_counts = Counter(row["predicted_event_type"] for row in dashboard_results)

    left_chart, right_chart = st.columns(2)
    with left_chart:
        with st.container(border=True):
            st.subheader("Predictions by sentiment")
            st.bar_chart(
                {
                    "Sentiment": sentiment_order,
                    "Headline count": [
                        sentiment_counts[label] for label in sentiment_order
                    ],
                },
                x="Sentiment",
                y="Headline count",
                horizontal=True,
                sort=False,
                alt="Number of FinScope predictions in each sentiment category",
            )

    with right_chart:
        with st.container(border=True):
            st.subheader("Predictions by event type")
            st.bar_chart(
                {
                    "Event type": event_order,
                    "Headline count": [event_counts[label] for label in event_order],
                },
                x="Event type",
                y="Headline count",
                horizontal=True,
                sort=False,
                alt="Number of FinScope predictions in each event category",
            )

    st.subheader("Headline results")
    has_reference_labels = any(
        row["reference_sentiment"] or row["reference_event_type"]
        for row in dashboard_results
    )
    table_rows = []
    for row in dashboard_results:
        display_row = {
            "Headline": row["headline"],
            "Data type": row["data_type"],
            "Predicted sentiment": row["predicted_sentiment"],
            "Sentiment score": row["sentiment_score"],
            "Sentiment matches": row["sentiment_matches"],
            "Predicted event type": row["predicted_event_type"],
            "Event matches": row["event_matches"],
        }
        if has_reference_labels:
            display_row["Reference sentiment"] = row["reference_sentiment"]
            display_row["Reference event type"] = row["reference_event_type"]
        table_rows.append(display_row)

    st.dataframe(
        table_rows,
        hide_index=True,
        alt="FinScope predictions and matched terms for each headline",
    )
    st.caption(
        "The charts count FinScope predictions. They do not measure accuracy "
        "or compare predictions with reference labels."
    )

    st.subheader("Evaluate against reference labels")
    st.write(
        "Evaluation compares FinScope's predictions with labels independently "
        "assigned by a person. Demo rows have no reference labels."
    )
    st.caption(
        "For event references, Other means none of the six event categories fits. "
        "Ambiguous means a person cannot decide. Unclassified is reserved for "
        "FinScope's prediction when no event keyword matches."
    )

    if st.button("Evaluate reference labels", type="primary"):
        for task_name, reference_field, prediction_field, reference_labels, prediction_labels in (
            (
                "Sentiment",
                "reference_sentiment",
                "predicted_sentiment",
                ("Positive", "Neutral", "Negative"),
                ("Positive", "Neutral", "Negative"),
            ),
            (
                "Event type",
                "reference_event_type",
                "predicted_event_type",
                (
                    "Earnings", "Regulatory", "Legal", "Partnership",
                    "Operations", "Macroeconomic", "Other", "Ambiguous",
                ),
                (
                    "Earnings", "Regulatory", "Legal", "Partnership",
                    "Operations", "Macroeconomic", "Ambiguous", "Unclassified",
                ),
            ),
        ):
            try:
                scores = evaluate_predictions(
                    dashboard_results,
                    reference_field,
                    prediction_field,
                    reference_labels,
                    prediction_labels,
                )
            except ValueError as error:
                st.error(f"{task_name}: {error}")
                continue

            st.markdown(f"#### {task_name}")
            st.caption(
                f"Scored {scores['evaluated_rows']} of {scores['total_rows']} rows; "
                f"skipped {scores['missing_reference_rows']} rows with blank references."
            )
            if scores["evaluated_rows"] == 0:
                st.info("No reference labels are available for this task yet.")
                continue

            metric_columns = st.columns(4)
            metric_columns[0].metric("Accuracy", f"{scores['accuracy']:.1%}")
            metric_columns[1].metric("Macro precision", f"{scores['macro_precision']:.1%}")
            metric_columns[2].metric("Macro recall", f"{scores['macro_recall']:.1%}")
            metric_columns[3].metric("Macro F1", f"{scores['macro_f1']:.1%}")

            st.write("Per-class scores")
            st.dataframe(
                [
                    {
                        "Reference class": item["label"],
                        "Labeled examples": item["support"],
                        "Precision": item["precision"],
                        "Recall": item["recall"],
                        "F1": item["f1"],
                    }
                    for item in scores["per_class"]
                ],
                hide_index=True,
                column_config={
                    "Precision": st.column_config.NumberColumn(format="%.1%"),
                    "Recall": st.column_config.NumberColumn(format="%.1%"),
                    "F1": st.column_config.NumberColumn(format="%.1%"),
                },
            )
            st.write("Confusion matrix (rows = human reference, columns = prediction)")
            st.dataframe(
                [
                    {"Reference \\ prediction": label, **scores["confusion_matrix"][label]}
                    for label in scores["labels"]
                ],
                hide_index=True,
            )

    with st.expander("What these evaluation measures mean"):
        st.write(
            "Accuracy is the share of scored headlines whose labels match. "
            "Precision asks, for a class, how often FinScope's predictions of it "
            "were correct. Recall asks how many reference examples of that class "
            "FinScope found. F1 balances precision and recall. Macro scores average "
            "the class scores equally across classes present in the references, so "
            "large classes do not dominate. A confusion matrix counts each actual "
            "class against each predicted class; off-diagonal counts show the mix-ups."
        )
        st.caption(
            "These scores describe only the labeled rows you provide. Small, "
            "unrepresentative, or inconsistently labeled samples can give a "
            "misleading impression; they do not establish performance on all news."
        )
