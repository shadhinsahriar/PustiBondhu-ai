# Intelligence modules

Standalone AI tools for Pushtibondhu. They are **not yet connected to the web app**.
They read `data/Food-db.csv` and never open the database.

    python -m intelligence.cli search "lentil"
    python -m intelligence.cli ask "How much protein is in lentils?"
    python -m intelligence.cli image meal.jpg
    python -m intelligence.cli report report.txt
    python -m intelligence.cli top protein_g
    python -m intelligence.cli forecast 4200 5100 4800
    python -m intelligence.cli evaluate

`ask` and `image` need [Ollama](https://ollama.com):

    ollama pull llama3.2
    ollama pull llava

Without it, `ask` shows the retrieved records only. Model answers and image results can be wrong.
