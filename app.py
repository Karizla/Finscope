"""FinScope's local Streamlit application entry point."""

from collections import Counter

import streamlit as st

from analysis import analyze_headlines
from data import load_demo_headlines, parse_uploaded_csv
from evaluation import evaluate_predictions
from events import extract_event_type
from sentiment import analyze_sentiment


SENTIMENT_ORDER = ("Positive", "Neutral", "Negative")
EVENT_ORDER = (
    "Earnings",
    "Regulatory",
    "Legal",
    "Partnership",
    "Operations",
    "Macroeconomic",
)
EVENT_REFERENCE_LABELS = (*EVENT_ORDER, "Other", "Ambiguous")
EVENT_PREDICTION_LABELS = (*EVENT_ORDER, "Ambiguous", "Unclassified")


st.set_page_config(
    page_title="FinScope",
    page_icon=":material/monitoring:",
    layout="wide",
)


def _open_news_feed():
    """Send the headline-analysis button to the News feed section."""
    st.session_state["workspace_view"] = "News feed"


def _render_sidebar(demo_rows):
    """Show the FinScope identity, page navigation, and data-source controls."""
    with st.sidebar:
        st.markdown("### :green[:material/monitoring:] FinScope")
        st.caption("Headline intelligence · student edition")

        st.radio(
            "Workspace",
            ["Overview", "News feed", "Methodology"],
            key="workspace_view",
        )

        st.markdown("#### Data source")
        source = st.selectbox(
            "Choose headlines",
            ["Demo workspace", "Upload a CSV"],
            label_visibility="collapsed",
            key="dashboard_source",
        )

        if source == "Demo workspace":
            rows = demo_rows
            st.caption("Synthetic examples · no live news feed")
        else:
            st.caption(
                "CSV columns: headline, reference_sentiment (optional), "
                "reference_event_type (optional)."
            )
            uploaded_file = st.file_uploader(
                "Choose a CSV file",
                type=["csv"],
                help="The file is processed by the machine running FinScope.",
                key="headline_csv",
            )
            rows = []
            if uploaded_file is not None:
                try:
                    rows = parse_uploaded_csv(uploaded_file.getvalue())
                except ValueError as error:
                    st.error(str(error), title="Could not read this CSV")
                else:
                    st.caption(f"Loaded {len(rows)} headlines from your CSV.")
                    if any(
                        row["reference_sentiment"] or row["reference_event_type"]
                        for row in rows
                    ):
                        st.info(
                            "Confirm that reference labels were assigned independently "
                            "before evaluating predictions."
                        )
            else:
                st.info("Upload a CSV to explore your headlines.")

        st.space("stretch")
        with st.container(border=True):
            st.markdown(":green[:material/circle:] **Prototype mode**")
            st.caption("Local demo · rules only · no live feed")
        st.caption("Emerging Technologies · student workspace")

    return source, rows


def _render_evaluation(rows):
    """Compare rule predictions with uploaded human reference labels."""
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

    if not any(
        row["reference_sentiment"] or row["reference_event_type"] for row in rows
    ):
        st.info("Upload human reference labels in the CSV to calculate evaluation scores.")
        return

    if not st.button(
        "Evaluate reference labels",
        type="primary",
        key="evaluate_reference_labels",
    ):
        st.caption("Scores appear after you choose to evaluate the uploaded labels.")
        return

    tasks = (
        (
            "Sentiment",
            "reference_sentiment",
            "predicted_sentiment",
            SENTIMENT_ORDER,
            SENTIMENT_ORDER,
        ),
        (
            "Event type",
            "reference_event_type",
            "predicted_event_type",
            EVENT_REFERENCE_LABELS,
            EVENT_PREDICTION_LABELS,
        ),
    )

    for task_name, reference_field, prediction_field, reference_labels, prediction_labels in tasks:
        try:
            scores = evaluate_predictions(
                rows,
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
            f"skipped {scores['missing_reference_rows']} blank references."
        )
        if scores["evaluated_rows"] == 0:
            st.info(f"No {task_name.lower()} reference labels are available yet.")
            continue

        metric_columns = st.columns(4)
        metric_columns[0].metric("Accuracy", f"{scores['accuracy']:.1%}", border=True)
        metric_columns[1].metric(
            "Macro precision", f"{scores['macro_precision']:.1%}", border=True
        )
        metric_columns[2].metric(
            "Macro recall", f"{scores['macro_recall']:.1%}", border=True
        )
        metric_columns[3].metric("Macro F1", f"{scores['macro_f1']:.1%}", border=True)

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
            alt=f"Per-class {task_name.lower()} evaluation scores",
        )
        st.write("Confusion matrix · rows are references, columns are predictions")
        st.dataframe(
            [
                {"Reference \\ prediction": label, **scores["confusion_matrix"][label]}
                for label in scores["labels"]
            ],
            hide_index=True,
            alt=f"{task_name} references compared with FinScope predictions",
        )


def _render_overview(rows, results):
    """Show the summary dashboard modeled on the supplied visual reference."""
    title_column, action_column = st.columns([4, 1], vertical_alignment="bottom")
    with title_column:
        st.caption("FINANCIAL LANGUAGE · STUDENT EDITION")
        st.title("News sentiment & events")
        st.write("Turn financial headlines into a clearer picture of the stories they describe.")
    with action_column:
        st.button(
            "Analyze a headline",
            type="primary",
            icon=":material/add:",
            width="stretch",
            on_click=_open_news_feed,
        )

    if st.session_state["dashboard_source"] == "Demo workspace":
        st.caption("Synthetic demo workspace · no live news · no real-world performance claims")
    else:
        st.caption("User-uploaded headlines · predictions are rule based")

    sentiment_counts = Counter(row["predicted_sentiment"] for row in results)
    event_counts = Counter(row["predicted_event_type"] for row in results)
    observed_event_types = sum(event_counts[label] > 0 for label in EVENT_ORDER)

    metric_columns = st.columns(4)
    metric_columns[0].metric(
        "Headlines analyzed",
        f"{len(results):02d}",
        border=True,
        help="Number of headlines analyzed in the selected data source.",
    )
    metric_columns[1].metric(
        "Positive sentiment",
        f"{sentiment_counts['Positive']:02d}",
        border=True,
        help="Headlines whose rule-based language score is positive.",
    )
    metric_columns[2].metric(
        "Negative sentiment",
        f"{sentiment_counts['Negative']:02d}",
        border=True,
        help="Headlines whose rule-based language score is negative.",
    )
    metric_columns[3].metric(
        "Event types observed",
        f"{observed_event_types:02d}",
        border=True,
        help="How many of the six event categories received a prediction.",
    )

    sentiment_column, event_column = st.columns([0.95, 1.2])
    with sentiment_column:
        with st.container(border=True, height="stretch"):
            st.caption("SENTIMENT SNAPSHOT")
            st.subheader("What's the tone?")
            st.echarts_chart(
                {
                    "tooltip": {
                        "trigger": "item",
                        "formatter": "{b}: {c} headlines ({d}%)",
                    },
                    "legend": {
                        "orient": "vertical",
                        "right": "4%",
                        "top": "middle",
                        "itemGap": 18,
                    },
                    "graphic": [
                        {
                            "type": "text",
                            "left": "22%",
                            "top": "42%",
                            "style": {
                                "text": f"{len(results)}\nheadlines",
                                "textAlign": "center",
                                "fill": "#24463B",
                                "fontSize": 18,
                                "fontWeight": 600,
                            },
                        }
                    ],
                    "series": [
                        {
                            "name": "Predicted sentiment",
                            "type": "pie",
                            "radius": ["58%", "78%"],
                            "center": ["31%", "50%"],
                            "avoidLabelOverlap": True,
                            "label": {"show": False},
                            "emphasis": {"scale": True},
                            "data": [
                                {
                                    "name": label,
                                    "value": sentiment_counts[label],
                                    "itemStyle": {"color": color},
                                }
                                for label, color in (
                                    ("Positive", "#55A77D"),
                                    ("Neutral", "#DDE7E0"),
                                    ("Negative", "#DF766B"),
                                )
                            ],
                        }
                    ],
                },
                height=300,
                alt="Distribution of rule-based positive, neutral, and negative headline labels",
            )

            if results:
                leading_label, leading_count = sentiment_counts.most_common(1)[0]
                if leading_count == len(results):
                    note = f"All headlines in this sample were labeled {leading_label.lower()}."
                elif leading_count > len(results) / 2:
                    note = f"{leading_label} is the most common label in this sample."
                else:
                    note = "The labels are mixed across this sample."
                st.info(
                    f"{note} Check each headline's context before interpreting its language."
                )
            else:
                st.info("Add headlines to see their sentiment labels.")

    with event_column:
        with st.container(border=True, height="stretch"):
            st.caption("EVENT LANDSCAPE")
            heading_column, view_column = st.columns([4, 1], vertical_alignment="center")
            with heading_column:
                st.subheader("What's happening?")
            with view_column:
                st.button(
                    "View all",
                    key="view_all_headlines",
                    icon=":material/arrow_forward:",
                    on_click=_open_news_feed,
                )

            maximum = max((event_counts[label] for label in EVENT_ORDER), default=0)
            if maximum:
                for label in EVENT_ORDER:
                    count = event_counts[label]
                    if count == 0:
                        continue
                    category_column, count_column = st.columns([5, 0.45])
                    with category_column:
                        st.markdown(f"**{label}**")
                        st.progress(count / maximum)
                    with count_column:
                        st.markdown(f"{count:02d}")
            else:
                st.info("No specific event categories were predicted in this sample.")

            uncertain_count = event_counts["Ambiguous"] + event_counts["Unclassified"]
            st.caption(
                "Counts are rule-based event predictions. "
                f"Ambiguous or unclassified: {uncertain_count}."
            )

    st.caption(
        "Sentiment describes headline wording. FinScope does not predict share prices "
        "or provide investment advice."
    )


def _render_news_feed(rows, results, demo_rows):
    """Show a single-headline analyzer, results table, and optional evaluation."""
    st.caption("WORKSPACE / NEWS FEED")
    st.title("News feed")
    st.write("Explore individual headlines and inspect the words behind each prediction.")

    with st.container(border=True):
        st.subheader("Analyze a headline")
        with st.form("single_headline_form"):
            input_mode = st.segmented_control(
                "Headline source",
                ["Demo headline", "Write my own"],
                default="Demo headline",
                key="single_headline_mode",
            )
            selected_headline = ""
            if input_mode == "Demo headline":
                selected_headline = st.selectbox(
                    "Choose a demo headline",
                    [row["headline"] for row in demo_rows],
                    key="single_demo_headline",
                )
            else:
                selected_headline = st.text_area(
                    "Type or paste a headline",
                    height=100,
                    key="single_custom_headline",
                )
            submitted = st.form_submit_button(
                "Analyze headline",
                type="primary",
                icon=":material/search:",
            )

        if submitted and selected_headline.strip():
            sentiment = analyze_sentiment(selected_headline)
            event = extract_event_type(selected_headline)
            sentiment_column, event_column = st.columns(2)
            sentiment_column.metric("Predicted sentiment", sentiment["label"], border=True)
            event_column.metric("Predicted event type", event["event_type"], border=True)
            st.caption(f"Sentiment word score: {sentiment['score']}")
            st.write(
                "Positive word matches:",
                ", ".join(sentiment["positive_matches"]) or "None",
            )
            st.write(
                "Negative word matches:",
                ", ".join(sentiment["negative_matches"]) or "None",
            )
            st.write("Matched event keywords:")
            if event["matched_categories"]:
                for category, matches in event["matched_categories"].items():
                    st.write(f"{category}: {', '.join(matches)}")
            else:
                st.caption(
                    "No current event keywords matched. Unclassified does not mean "
                    "the headline contains no event."
                )

    if not results:
        st.info("Choose the demo workspace or upload a CSV in the sidebar to see results.")
        return

    st.subheader("Analyzed headlines")
    has_reference_labels = any(
        row["reference_sentiment"] or row["reference_event_type"] for row in results
    )
    filter_columns = st.columns([2, 1, 1])
    with filter_columns[0]:
        search_text = st.text_input(
            "Search headlines",
            placeholder="Search words in a headline",
            key="feed_search_text",
        )
    with filter_columns[1]:
        selected_sentiments = st.multiselect(
            "Sentiment",
            SENTIMENT_ORDER,
            placeholder="All sentiments",
            key="feed_sentiment_filter",
        )
    with filter_columns[2]:
        selected_event_types = st.multiselect(
            "Event type",
            EVENT_PREDICTION_LABELS,
            placeholder="All event types",
            key="feed_event_filter",
        )

    normalized_search = search_text.strip().casefold()
    visible_results = [
        row
        for row in results
        if normalized_search in row["headline"].casefold()
        and (
            not selected_sentiments
            or row["predicted_sentiment"] in selected_sentiments
        )
        and (
            not selected_event_types
            or row["predicted_event_type"] in selected_event_types
        )
    ]
    st.caption(
        f"Showing {len(visible_results)} of {len(results)} headlines. "
        "Filters affect this table only; evaluation below still uses every labeled row."
    )

    if visible_results:
        display_rows = []
        for row in visible_results:
            display_row = {
                "Headline": row["headline"],
                "Predicted sentiment": row["predicted_sentiment"],
                "Word score": row["sentiment_score"],
                "Sentiment evidence": row["sentiment_matches"],
                "Predicted event type": row["predicted_event_type"],
                "Event evidence": row["event_matches"],
            }
            if has_reference_labels:
                display_row["Reference sentiment"] = row["reference_sentiment"]
                display_row["Reference event type"] = row["reference_event_type"]
            display_rows.append(display_row)

        st.dataframe(
            display_rows,
            hide_index=True,
            height=420,
            alt="FinScope headline predictions, rule evidence, and any supplied reference labels",
        )
    else:
        st.info("No headlines match these search terms and filters.")

    st.caption(
        "Predictions and reference labels are separate. The charts and counts describe "
        "rule outputs; they are not accuracy measures."
    )
    _render_evaluation(results)


def _render_methodology():
    """Explain the rules, their limits, and responsible-use boundaries."""
    st.caption("WORKSPACE / METHODOLOGY")
    st.title("Methodology")
    st.write(
        "FinScope uses transparent keyword rules so you can inspect how a label was "
        "produced. The rules are a learning baseline, not a trained or validated model."
    )

    with st.container(border=True):
        st.subheader("Sentiment")
        st.write(
            "The app lowercases a headline, finds exact whole-word matches in a small "
            "hand-written positive list and negative list, then calculates:"
        )
        st.code("score = positive word matches - negative word matches")
        st.write(
            "A score above zero is Positive, below zero is Negative, and zero is Neutral. "
            "The app displays matched words so you can inspect the rule's evidence."
        )
        st.caption(
            "The rule does not understand negation, context, or irony. A sentiment label "
            "describes headline wording; it does not predict prices or give investment advice."
        )

    with st.container(border=True):
        st.subheader("Event type")
        st.write(
            "The app searches keyword and phrase lists for Earnings, Regulatory, Legal, "
            "Partnership, Operations, and Macroeconomic events. The category with the "
            "most different matches is selected. A tie is Ambiguous; no match is Unclassified."
        )
        st.caption(
            "A keyword can have different meanings in different headlines, and the lists "
            "can miss unfamiliar wording. Inspect the matches instead of treating a label as certain."
        )

    with st.container(border=True):
        st.subheader("Evaluation and data")
        st.write(
            "Evaluation compares predictions with human reference labels. Accuracy is the "
            "share of matching predictions. Precision asks how often predictions of a class "
            "are correct; recall asks how many reference examples of that class were found; "
            "F1 balances precision and recall. A confusion matrix shows which labels were mixed up."
        )
        st.caption(
            "Metrics only describe the labeled rows supplied. Small or unrepresentative samples "
            "do not establish general performance. FinScope's demo headlines are synthetic."
        )
        st.write(
            "Uploaded CSV files are processed by the machine running the app and are not saved "
            "to disk by FinScope. Only upload data you have permission to use."
        )


demo_rows = load_demo_headlines()
data_source, input_rows = _render_sidebar(demo_rows)
analysis_rows = analyze_headlines(input_rows) if input_rows else []
current_view = st.session_state["workspace_view"]

if current_view == "Overview":
    _render_overview(input_rows, analysis_rows)
elif current_view == "News feed":
    _render_news_feed(input_rows, analysis_rows, demo_rows)
else:
    _render_methodology()
