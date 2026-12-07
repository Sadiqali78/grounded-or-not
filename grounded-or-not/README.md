# Grounded or not

A small Python checker that compares an AI support answer with a reference policy. It returns a verdict for each extracted claim in answer order and includes the matching policy statement for supported claims.

## Run the CLI demo

Requires Python 3.10 or later. The CLI and tests use the standard library.

```sh
python grounded.py --demo
```

The demo uses a fictional online grocery delivery policy.

| Case | What the demo checks | Expected verdicts |
| --- | --- | --- |
| Supported | Customers can cancel within 30 minutes of placing an order. | `supported` |
| Unsupported | Sunday delivery is free. The policy gives no information about Sunday delivery fees. | `unsupported` |
| Mixed | Approved refunds are credited within 5 business days. Customers have 60 minutes to cancel an order. The policy allows only 30 minutes. | `supported`, `unsupported` |

## Check your own text

Save the reference policy as `policy.txt` and the AI answer as `answer.txt`. Use UTF-8 for both files, then run the following command.

```sh
python grounded.py policy.txt answer.txt
```

The CLI prints JSON with `claim`, `status`, and `evidence` fields. In Python, import `check` from `grounded.py` and call `check(reference, answer)` with two strings.

## Run the browser demo

The Streamlit app uses the same `check` function as the CLI. Keep `app.py`, `requirements.txt`, and `grounded.py` in the same folder. Open a terminal in that folder and install Streamlit in a project virtual environment if it is needed.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal. The **Reference policy** and **AI answer** fields come with an editable grocery delivery example. Click **Check claims** to see the verdict and matching evidence for each claim.

### Deploy a public demo

1. Commit `app.py`, `requirements.txt`, and `grounded.py` at the root of the public GitHub repository.
2. In Streamlit Community Cloud, create an app and select the repository and branch. Set the main file path to `app.py` and deploy. [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
3. Open the generated `streamlit.app` URL in a private browser window and run the sample before sharing the link.

## How it works

The checker splits the policy and answer into statements at sentence boundaries, line breaks, and semicolons. It removes common leading bullet markers and compares whole statements after normalizing case, repeated whitespace, and a final period.

A matching statement receives `supported` with the original policy text as evidence. A claim with no match receives `unsupported` with `null` evidence. Whole-statement matching catches the switch from 30 to 60 minutes in the mixed example. The `unsupported` verdict covers both absent details and details that conflict with the policy.

## Run the tests

```sh
python -m unittest -v
```

One test checks the three demo cases. A second runs the CLI with temporary files and checks how it handles an omitted policy condition, a change in negation, and matching evidence for a fee with a decimal amount.

## Limitations and next step

The checker can miss valid paraphrases. For example, it may mark “You have half an hour to cancel your order” as unsupported when the policy says customers can cancel within 30 minutes. A compound sentence may receive one verdict for multiple claims. The splitter can also misread abbreviations or line breaks, and the checker cannot resolve an exception stated elsewhere in the policy.

With more time, I would add a check for whether a candidate policy statement supports the meaning of a claim. I would evaluate it on valid paraphrases, changed numbers, and omitted conditions.
