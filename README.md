\# Procurement Agent for SAP MM (read-only, sample data)



A small AI agent that answers questions about purchase orders, goods receipts, and invoices using fictional SAP MM-shaped data.



\## What It Can Do

\- \*"Which purchase orders are overdue?"\*

\- \*"Show details for PO 4500010"\*

\- \*"Check the invoice for PO 4500010"\*

\- \*"Which invoices have problems and what should I do?"\*



\*(The agent is read-only. It suggests actions; a human decides.)\*



\## Step 1: Install Python

1\. Download Python 3.10 or newer from \[python.org](https://python.org) and install it (check \*\*"Add Python to PATH"\*\* on Windows).

2\. Open a terminal and verify with `python --version`.



\## Step 2: Set Up the Project

```bash

python -m venv venv

venv\\Scripts\\activate

pip install -r requirements.txt

```



\## Step 3: Create the Fictional SAP Data

```bash

python generate\_data.py

```

This creates three CSV files inside `data/`:

\- `pos.csv`: Purchase orders (like `EKKO`/`EKPO`)

\- `gr.csv`: Goods receipts (like `MKPF`/`MSEG`, `MB51`)

\- `invoices.csv`: Vendor invoices (like `RBKP`/`RSEG`, `MIRO`)



\## Step 4: Test the Tools Without AI

```bash

python test\_tools.py

```



\## Step 5: Get a Free Groq API Key

1\. Create a free account at \[://groq.com](https://://groq.com) and generate an API key (`gsk\_...`).

2\. Create a `.env` file in this project folder and add:

&#x20;  ```text

&#x20;  GROQ\_API\_KEY=your\_gsk\_key\_here

&#x20;  ```



\## Step 6: Run the Agent

```bash

python agent.py

```

