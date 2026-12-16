# FinScope

FinScope is a student project for exploring how simple natural language processing (NLP) rules can analyze financial news headlines.

## Project question

How well can a simple, explainable system identify sentiment and event types in financial news headlines?

Here, NLP means methods that help a computer work with human language. FinScope will describe language in a headline; it will not predict share prices or provide investment advice.

## First-version objectives

- Accept a financial news headline as text.
- Assign a sentiment label: positive, neutral, or negative.
- Assign an event type, such as earnings, regulatory news, legal issues, partnerships, operations, or macroeconomic events.
- Explain which words or rules contributed to each prediction.
- Show results in a small local dashboard.
- Allow later comparison with human reference labels, so performance is measured rather than assumed.

## Scope and data labels

The first version will run locally and use a small, clearly identified set of demo headlines. Demo examples are for learning and interface development; they are not evidence about real-world accuracy. Later, we can add user-provided headlines or a properly sourced dataset after reviewing its license and privacy implications.

We will keep these categories distinct:

- **Demo data:** examples included to demonstrate the app.
- **Sourced data:** headlines obtained from a named external source, with its terms and license reviewed.
- **Human reference labels:** labels assigned by people for evaluation.
- **Model predictions:** the sentiment and event labels produced by FinScope.

## Initial requirements

1. A user can enter one headline and see the predicted sentiment and event type.
2. The app explains the rules that led to the predictions.
3. The interface identifies predictions as predictions and states that sentiment is not investment advice.
4. The project can later compare predictions with independent human reference labels using suitable evaluation measures.
5. The app can be run locally without a paid service or API key.

## Planned milestones

1. Define the project question, objectives, and first-version requirements.
2. Set up a local application and explain its file structure.
3. Build the FinScope interface and add clearly marked demo headlines.
4. Implement and explain a transparent sentiment baseline.
5. Implement event-type extraction and show the evidence for each label.
6. Add dashboard visualizations and support for user headlines or labeled CSV data.
7. Evaluate predictions against independent reference labels and explain accuracy, precision, recall, F1, and confusion matrices.
8. Document limitations, privacy, responsible use, and prepare a project demonstration.

## Learning log

### Milestone 1: Project definition

- **Decision:** Start with a small, local, rule-based application. Rules are visible and easier to learn from than a complex model; they still need independent evaluation.
- **Concept:** A prediction is the system's output. A human reference label is a label prepared for comparison. They must not be confused.
- **Boundary:** Headline sentiment describes wording only. It does not forecast market performance or recommend trades.

### Milestone 4: Sentiment baseline

FinScope uses a small, hand-written list of positive words and a separate list of negative words. It lowercases the headline, matches whole words, and counts every occurrence. The score is:

```text
score = positive word matches - negative word matches
```

A score above zero produces **Positive**, a score below zero produces **Negative**, and a score of zero produces **Neutral**. The app shows the matched words so a person can inspect why the rule produced its label.

This is a transparent teaching baseline, not a validated financial sentiment model. It does not understand negation or context: for example, “profit falls” can receive a positive match for “profit” and a negative match for “falls.” A neutral result can mean no listed words matched or that positive and negative matches tied. The lists and rule need independent evaluation before anyone makes claims about their performance.

- **Concept:** A baseline is a simple starting method that helps us understand and compare later approaches.
- **Decision:** Count exact word matches rather than use a complex model, so the score and evidence are easy to inspect.
- **Boundary:** A sentiment label describes the words caught by this rule. It is not a share-price forecast or investment advice.

### Milestone 5: Event type extraction

FinScope checks the headline for listed words and phrases in six categories: **Earnings**, **Regulatory**, **Legal**, **Partnership**, **Operations**, and **Macroeconomic**. A listed phrase can match at most once in each category, even if it appears multiple times. The category with the most distinct matched phrases becomes the prediction. A tie is labeled **Ambiguous**; if nothing matches, the result is **Unclassified**.

The app displays every matched category and its phrases, not only the winning category. This helps explain ties and secondary signals. The categories are hand-written rules, not independent human labels. Words like “review,” “profit,” and “launch” can refer to different events in different contexts, and new wording may not be in the lists.

- **Concept:** Information extraction means finding useful details in text. Here the details are event-related keywords and the category they point to.
- **Decision:** Use a most-matched-category rule, show all matches, and expose ties as ambiguous instead of silently hiding them.
- **Boundary:** “Unclassified” means none of the current phrases matched; it does not mean that the headline has no event.
- **Check results:** All 11 unit checks pass. In the running app, the synthetic regulator-and-merger example displayed a Neutral sentiment prediction, a Regulatory event prediction, and the matched terms for both Regulatory and Partnership.

### Milestone 6: Dashboard and user CSV input

The dashboard analyzes the clearly marked demo headlines or a CSV chosen by the user. The CSV needs a `headline` column. Optional `reference_sentiment` and `reference_event_type` columns are displayed separately from predicted labels. FinScope does not treat uploaded labels as independently verified human labels; confirm how they were assigned before using them for evaluation.

Two bar charts count sentiment predictions and event predictions. They summarize what the rules produced; they do not show accuracy. The result table includes the headline, its data type, predictions, matched terms, and any uploaded reference labels.

The CSV is handled by the machine running the Streamlit server and is not saved to disk by FinScope. If you run it locally, that is your computer; if you host it elsewhere, the host receives the upload. Review data permissions and privacy before uploading. See [Streamlit's client-server model](https://docs.streamlit.io/develop/concepts/architecture/architecture).

- **Concept:** A dashboard chart summarizes counts. It can describe predictions but cannot tell whether they are correct without reference labels.
- **Decision:** Use Streamlit's built-in bar charts and Python's CSV tools, keeping extra dependencies small.
- **Boundary:** Uploaded reference labels are shown as provided. The app does not confirm who assigned them.
- **Check results:** All 16 unit checks pass. A temporary page-runner check confirmed the demo charts and table render, and a synthetic CSV test row kept uploaded reference labels separate from FinScope's predictions. These checks confirm program behavior; they are not an accuracy evaluation.

### Milestone 7: Evaluation with reference labels

Use an uploaded CSV with independently assigned labels, then press **Evaluate reference labels**. Sentiment references must be `Positive`, `Neutral`, or `Negative`. Event references may be `Earnings`, `Regulatory`, `Legal`, `Partnership`, `Operations`, `Macroeconomic`, `Other`, or `Ambiguous`. Leave a reference cell blank if it has not been labeled. `Other` means a human reviewer found none of the six event categories suitable; `Ambiguous` means the reviewer could not choose. `Unclassified` is a FinScope prediction and is not an allowed human reference category.

The dashboard evaluates sentiment and event type separately. It reports:

- **Accuracy:** the fraction of scored rows where prediction equals reference. It can hide poor results on smaller classes.
- **Precision:** among predictions of a particular class, the fraction that match that class in the reference labels. Low precision means more false alarms for that class.
- **Recall:** among reference rows of a class, the fraction FinScope found. Low recall means more examples of that class were missed.
- **F1:** the harmonic mean of precision and recall, balancing both into one score. It does not explain which kind of error happened.
- **Confusion matrix:** a count table with reference classes in rows and predictions in columns. Off-diagonal counts show which classes were confused.

The per-class scores and macro scores include only classes that occur in the evaluated reference rows. A macro score gives each such class equal weight. This makes rare classes visible, but scores based on very few examples can vary sharply. Empty reference cells are skipped and counted, not scored as errors. Unsupported nonblank labels trigger an error rather than being silently ignored. A prediction-only outcome such as `Unclassified` still appears in the confusion matrix.

These metrics summarize only the supplied labeled rows. They do not establish general accuracy unless the reference labels are independently assigned, suitable for the task, and representative of the headlines where the rules may be used. The formulas and conventions follow the standard classification metric definitions in [scikit-learn's model evaluation guide](https://scikit-learn.org/stable/modules/model_evaluation.html) and its [confusion matrix guide](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html).

- **Concept:** Evaluation compares predictions with reference labels; it is distinct from software tests, which check whether code behaves as written.
- **Decision:** Use transparent pure-Python calculations and show blank-label counts, per-class results, and a confusion matrix.
- **Boundary:** Scores from demo data or a small hand-labeled sample are not proof of broad real-world performance.
- **Check results:** All 22 unit checks pass. A Streamlit page-runner check uploaded two temporary labeled examples, displayed separate sentiment and event metrics, and completed without app errors. Those temporary examples only checked interface wiring; they are not real-world evidence or a performance result.

### Interface refresh: dashboard layout

The overview now follows a dashboard layout with a sidebar for **Overview**, **News feed**, and **Methodology**; four summary cards; a sentiment distribution chart; and an event-type summary. The 12 invented demo headlines are arranged to show different sentiment and event counts, making the charts easier to explore. Those counts are interface examples, not real-world findings. The News feed keeps single-headline analysis, the results table, and optional reference-label evaluation. Search and sentiment/event filters narrow the displayed table. The Methodology section explains the rules and their limitations.

- **Decision:** Use Streamlit's built-in theme settings and dashboard components for the light background, green accent, cards, chart, and sidebar. This keeps the interface local and avoids adding a styling library or custom web code.
- **Decision:** Show counts calculated from the selected rows and avoid decorative time-trend lines because the demo headlines have no timeline.
- **Boundary:** Dashboard counts describe predictions. They are not market signals, forecasts, or accuracy results.
- **Concept:** A dashboard organizes summary measures and charts so a user can inspect a collection before opening individual results.
- **Concept:** A filter narrows what is displayed based on a chosen condition. FinScope applies these controls to the results table only; evaluation continues to use all labeled rows to avoid changing scores just by filtering the view.
- **Check results:** The Streamlit page runner confirmed that Overview, News feed, and Methodology render; all 22 unit checks pass. Page-runner checks verify app behavior, not final visual appearance in every browser or screen size.

## Technology plan

The proposed first implementation uses Python for the analysis logic and Streamlit for a local browser-based interface. Streamlit is a Python library for building interactive data apps. We will keep dependencies small and explain them before setup.

## Run FinScope locally on Windows

1. Install Python from [python.org](https://www.python.org/downloads/). During setup, select the option to add Python to PATH.
2. Open PowerShell in this project folder. If you just installed Python, close and reopen PowerShell first so it can find the new installation.
3. Create a virtual environment, which keeps this project's installed packages separate from other Python projects:

   ```powershell
   $venvPath = Join-Path $env:LOCALAPPDATA "FinScope\venv"
   python -m venv $venvPath
   & "$venvPath\Scripts\Activate.ps1"
   ```

4. Install the package listed in `requirements.txt`:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   streamlit run app.py
   ```

Streamlit should open FinScope in your browser. If it does not, the terminal will show a local address to open. To leave the virtual environment later, enter `deactivate` in PowerShell.

To run the project checks, activate the virtual environment and enter:

```powershell
python -m unittest discover -s tests -v
```

The checks verify the demo and uploaded CSV formats, batch analysis, sentiment and event rules, and evaluation calculations. They do not measure prediction quality on real headlines.

### Setup files

- `app.py` is the application entry point: Streamlit starts here and displays the initial FinScope page.
- `.streamlit/config.toml` sets FinScope's light dashboard palette, typography, and sidebar colors using Streamlit's built-in theme options.
- `data/demo_headlines.csv` contains invented examples for trying the interface. Its `headline_id` identifies a row, `headline` contains its text, and `data_type` marks it as `demo_synthetic`. It contains no evaluation labels.
- `data.py` reads the demo file and validates user-uploaded CSV files.
- `analysis.py` applies both rule sets to a group of headlines and keeps reference labels separate from predictions.
- `sentiment.py` contains the sentiment word lists and score rule. `events.py` contains the event keyword lists and category-selection rule.
- `evaluation.py` calculates accuracy, per-class precision/recall/F1, macro averages, and a confusion matrix from supplied reference labels.
- `tests/` contains software checks for CSV input, batch analysis, sentiment scoring, event extraction, and evaluation calculations. These checks verify the code behaves as written; they are not an evaluation of prediction quality.
- `requirements.txt` lists the Python package the project needs. Keeping dependencies listed makes setup repeatable.
- `.gitignore` tells Git to skip generated Python files, any project-local virtual environment, and a file that could contain Streamlit secrets.

### Learning log update

- **Milestone 2 decision:** Use a local Python and Streamlit app, with one direct dependency. This avoids a paid service, API key, or separate web-server setup.
- **Concept:** A virtual environment is a project-specific space for installed Python packages; it helps keep projects from interfering with one another.
- **Setup note:** Python 3.13 and Streamlit 1.67.0 are installed. Because OneDrive protected the old project-local `.venv` after the folder moved, the replacement environment lives at `%LOCALAPPDATA%\FinScope\venv`; the setup instructions now use that path. The old synced `.venv` is unused.
- **Milestone 3 decision:** Keep demo headlines in a small CSV with an explicit `demo_synthetic` marker and no sentiment or event labels. The interface can browse an example or preview typed text; analysis comes next.
- **Concept:** CSV means comma-separated values, a plain-text table format that can be opened in a spreadsheet. A data loader checks the file's shape before the app uses it.
- **Check results:** The three demo-data unit checks pass. A local browser-server check could not connect because this workspace blocks local socket access; that is an environment restriction, not a successful browser launch.

## Responsible-use notes

- Do not interpret sentiment as a prediction of financial performance.
- Do not claim accuracy until predictions have been compared with suitable independent reference labels.
- Review dataset licenses and privacy before importing external headlines.
- Treat rule-based outputs as fallible: financial wording, negation, context, and company-specific language can mislead simple rules.
