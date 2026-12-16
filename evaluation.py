"""Calculate transparent multi-class metrics against reference labels."""


def evaluate_predictions(
    rows,
    reference_field,
    prediction_field,
    reference_labels,
    prediction_labels,
):
    """Score labeled rows and return metrics plus an actual-by-predicted matrix.

    Macro averages include only labels that occur in the reference rows.
    Rows with blank reference values are counted as missing and excluded.
    """
    reference_lookup = {label.casefold(): label for label in reference_labels}
    prediction_lookup = {label.casefold(): label for label in prediction_labels}
    pairs = []
    invalid_references = []
    missing_reference_rows = 0

    for row_number, row in enumerate(rows, start=1):
        raw_reference = (row.get(reference_field) or "").strip()
        if not raw_reference:
            missing_reference_rows += 1
            continue

        reference = reference_lookup.get(raw_reference.casefold())
        if reference is None:
            invalid_references.append(raw_reference)
            continue

        raw_prediction = (row.get(prediction_field) or "").strip()
        prediction = prediction_lookup.get(raw_prediction.casefold())
        if prediction is None:
            raise ValueError(
                f"Row {row_number} has an unsupported prediction "
                f"'{raw_prediction}' in {prediction_field}."
            )
        pairs.append((reference, prediction))

    if invalid_references:
        invalid_values = ", ".join(
            repr(value) for value in dict.fromkeys(invalid_references)
        )
        allowed = ", ".join(reference_labels)
        raise ValueError(
            f"{reference_field} contains unsupported label(s): {invalid_values}. "
            f"Use one of: {allowed}."
        )

    actual_values = {reference for reference, _ in pairs}
    predicted_values = {prediction for _, prediction in pairs}
    actual_classes = [label for label in reference_labels if label in actual_values]
    labels = list(
        dict.fromkeys(
            label
            for label in (*prediction_labels, *reference_labels)
            if label in actual_values or label in predicted_values
        )
    )

    matrix = {actual: {predicted: 0 for predicted in labels} for actual in labels}
    for actual, predicted in pairs:
        matrix[actual][predicted] += 1

    evaluated_rows = len(pairs)
    if evaluated_rows == 0:
        return {
            "total_rows": len(rows),
            "evaluated_rows": 0,
            "missing_reference_rows": missing_reference_rows,
            "labels": labels,
            "confusion_matrix": matrix,
            "per_class": [],
            "accuracy": None,
            "macro_precision": None,
            "macro_recall": None,
            "macro_f1": None,
        }

    correct = sum(matrix[label][label] for label in labels)
    per_class = []

    for label in actual_classes:
        true_positive = matrix[label][label]
        support = sum(matrix[label].values())
        false_positive = sum(matrix[actual][label] for actual in labels) - true_positive
        false_negative = support - true_positive

        precision_denominator = true_positive + false_positive
        precision = (
            true_positive / precision_denominator if precision_denominator else 0.0
        )
        recall = true_positive / support
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )

        per_class.append(
            {
                "label": label,
                "support": support,
                "precision": precision,
                "recall": recall,
                "f1": f1,
            }
        )

    return {
        "total_rows": len(rows),
        "evaluated_rows": evaluated_rows,
        "missing_reference_rows": missing_reference_rows,
        "labels": labels,
        "confusion_matrix": matrix,
        "per_class": per_class,
        "accuracy": correct / evaluated_rows,
        "macro_precision": sum(item["precision"] for item in per_class)
        / len(per_class),
        "macro_recall": sum(item["recall"] for item in per_class) / len(per_class),
        "macro_f1": sum(item["f1"] for item in per_class) / len(per_class),
    }
