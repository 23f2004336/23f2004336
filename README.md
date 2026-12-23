<div align="center">

<img src="cards/banner.svg" width="100%" alt="Shrishti Gupta. I teach transformers to hear music and read Hinglish, then I look for where they break. Data Science at IIT Madras, looking for a first ML internship.">

<a href="https://portfolio-ten-black-uzbt53bex0.vercel.app/"><img src="cards/button-portfolio.svg" width="195" alt="Portfolio"></a>
<a href="https://www.linkedin.com/in/shrishti-gupta-6200823a8"><img src="cards/button-linkedin.svg" width="195" alt="LinkedIn"></a>
<a href="https://huggingface.co/Shrishti03"><img src="cards/button-hugging-face.svg" width="195" alt="Hugging Face"></a>
<a href="mailto:guptashubhi006@gmail.com"><img src="cards/button-email.svg" width="195" alt="Email"></a>

## Try what I built

<a href="https://huggingface.co/spaces/Shrishti03/Messy_Mashup_Music_Genre_Classifier"><img src="cards/messy-mashup.svg" width="410" alt="Messy Mashup: 0.920 test Macro F1, top of 1,389 participants. Open the demo"></a>
<a href="https://huggingface.co/spaces/Shrishti03/hinglish-sentiment"><img src="cards/hinglish-sentiment.svg" width="410" alt="Hinglish Sentiment: Hinglish Macro F1 0.624, up from 0.518. Open the demo"></a>
<a href="https://github.com/23f2004336/ecommerce-purchase-value-prediction"><img src="cards/ecommerce.svg" width="410" alt="Purchase Value: predicts spend from 116K shopping sessions. Open the code"></a>
<a href="https://23f2004336.github.io/misconception-xray/"><img src="cards/misconception-xray.svg" width="410" alt="Misconception X-Ray: finds 23 algebra misconceptions. Open the app"></a>

</div>

<details>
<summary><b>Messy Mashup:</b> closing the gap between clean training audio and noisy test audio</summary>
<br>

The training data was clean stems from single songs. The test set was mashups of several songs with background noise.

- Built about 8,000 synthetic mashups and mixed in ESC-50 noise, so training sounded like the test set.
- Fine-tuned an Audio Spectrogram Transformer in PyTorch and tracked 10 experiments in Weights & Biases.
- Averaged 36 crops per clip at inference, weighted by confidence.

**What I would change:** I split validation by mashup, not by song, so validation F1 (0.92 to 0.95) is optimistic. The 0.920 is the separate test leaderboard score.

[Code](https://github.com/23f2004336/23f2004336-dl-genai-project-t12026) · [Demo](https://huggingface.co/spaces/Shrishti03/Messy_Mashup_Music_Genre_Classifier)

</details>

<details>
<summary><b>Hinglish Sentiment:</b> a good overall score that hid a weak slice</summary>
<br>

| Macro F1 | Overall | Hinglish |
|---|---|---|
| TF-IDF + Logistic Regression | 0.817 | 0.518 |
| mBERT | 0.847 | 0.630 |
| MuRIL | 0.847 | 0.624 |

- Hinglish is only about 5% of the 114K rows, so the overall score barely shows it.
- MuRIL plays safe on Hinglish: it predicts neutral for 71% of rows when 59% are neutral.
- With 485 Hinglish test rows, mBERT and MuRIL are effectively tied.

[Code](https://github.com/23f2004336/hinglish-sentiment) · [Demo](https://huggingface.co/spaces/Shrishti03/hinglish-sentiment)

</details>

<details>
<summary><b>More:</b> purchase value prediction, a hospital system and an algebra tutor</summary>
<br>

- **[Purchase Value](https://github.com/23f2004336/ecommerce-purchase-value-prediction):** predicts session spend from 116K shopping sessions, comparing XGBoost, LightGBM and ensembles, with XGBoost tuned in Optuna.
- **[Hospital Management System](https://github.com/23f2004336/Hospital_Management_System_v2_t12026):** Flask API and Vue 3 app with three roles, JWT login, Celery jobs and Redis caching. Graded S (95/100).
- **[Misconception X-Ray](https://github.com/23f2004336/misconception-xray):** runs fully in the browser and compares 23 known algebra misconceptions against each step. Built with Claude Code.

</details>

<div align="center">

## Your move

<img src="game/board-1.svg" width="100%" alt="The current Connect Four board">

<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+1&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-1.svg" width="100" alt="Drop in column 1"></a>
<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+2&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-2.svg" width="100" alt="Drop in column 2"></a>
<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+3&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-3.svg" width="100" alt="Drop in column 3"></a>
<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+4&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-4.svg" width="100" alt="Drop in column 4"></a>
<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+5&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-5.svg" width="100" alt="Drop in column 5"></a>
<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+6&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-6.svg" width="100" alt="Drop in column 6"></a>
<a href="https://github.com/23f2004336/23f2004336/issues/new?title=Connect+Four%3A+column+7&body=Press+the+green+button+to+drop+your+piece.+The+bot+answers+in+about+a+minute."><img src="game/drop-7.svg" width="100" alt="Drop in column 7"></a>

Pick a column, then submit the issue that opens. The [bot](scripts/game.py) answers in about a minute, then refresh this page.

## A year of commits

<img src="cards/snake.svg" width="100%" alt="A snake eating my commits from the last 12 months">

## Tools I build with

<img src="cards/tech.svg" width="100%" alt="Python, PyTorch, Hugging Face, scikit-learn, Optuna, Weights and Biases, Pandas, NumPy, Flask, SQLAlchemy, Celery, Redis, SQLite and Vue">

</div>
