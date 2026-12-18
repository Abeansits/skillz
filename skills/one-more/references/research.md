# What we can forecast

The research gives us hypotheses to test. The suggested edits below are design inferences. None of these studies establishes a universal reaction time, win rate, tutorial length or enjoyment score.

## Before anyone plays a new build

**Rules can say something about appeal.** In [Collins et al., Nature (2026)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13372689/), 246 people judged expected fun without playing. Across 121 two-player board games, a model using simulated balance, how much thinking improves the outcome, and length (including a quadratic term) fit the average ratings with R² = 0.57. That describes variance across game means in the fit. It does **not** mean 57% accuracy on players. In a separate generalization analysis, features from a bounded, relatively shallow player model outperformed features from random and expert models.

Try one mildly attentive policy against random actions, then against itself. If paying attention buys nothing, find out why. For a cooperative toy, replace seat balance with a concrete question about both players' opportunities to contribute. That extension is speculative.

**A better solver can be a worse judge.** [Collins et al., ICLR (2026)](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ffe6ee4aecfa506a1317a46ae0698d31-Abstract-Conference.html) compared language models with judgments about the same family of games. Agreement varied across models, especially for fun. This is related evidence on overlapping material. Ask reviewers to predict one observable choice and retain the strongest contrary reading. Agreement between reviewers is weak evidence of generalization.

## Once there is a playable

**Learning, expectation and success interact.** [Brändle and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC12488971/) studied puzzle, racing and platform games and ran controlled experiments. The shape of enjoyment across difficulty also depended on expectations and outcomes. Try a fair chance to form a plan, see a mistake and apply a better idea on the next attempt. Check whether the promised challenge matches the experienced one before making a game easier.

**Make actions matter.** [Ryan, Rigby and Przybylski](https://selfdeterminationtheory.org/wp-content/uploads/2020/10/2006_RyanRigbyPrzybylski_MandE.pdf) link perceived autonomy and competence to enjoyment. A menu of upgrades does not establish either perception. Compare two tactics and watch for an intentional switch. Ask what the player felt able to influence.

**The eye has a job.** [Simons and Chabris](https://journals.sagepub.com/doi/10.1068/p281059) showed how observers focused on a task can miss a conspicuous unexpected event. Expected game warnings are a different situation. In [Peacocke et al.'s four display experiments](https://www.csit.carleton.ca/~rteather/pdfs/Entertainment-Computing-HUDS.pdf), the most useful display depended on the information. Spatial cues worked well for ammunition, a HUD for health. Compare the same warning in two places and hold timing, size, opacity, contrast and stakes steady. A vote for one location cannot reveal where the eyes went.

**Make success legible.** In [Kao et al., CHI (2024)](https://people.csail.mit.edu/dkao/pdf/3613904.3642656.pdf), a preregistered action RPG study of 1,699 participants, feedback contingent on success supported several motives. More amplification reduced them in that implementation. Test whether players can tell what they caused. Try increasing the difference between an ordinary hit and a well-timed one. Keep the path to the next action clear.

## Distinguish experience from its proxies

- [Pedersen, Togelius and Yannakakis](https://www.um.edu.mt/library/oar/bitstream/123456789/22955/1/Modeling_player_experience_in_Super_Mario_Bros.pdf) modeled platformer preferences using level **and player behavior** features. Fun proved harder to predict than frustration in that study. Results using player traces have different inputs from a rules-only forecast.
- [Roohi et al.](https://acris.aalto.fi/ws/portalfiles/portal/76132762/SCI_Roohi_Predicting_Game_Difficulty_and_Engagement_Using_AI_Players.pdf) used AI play and human level data to predict pass and churn rates. A player can leave satisfied or stay confused. Never rename those measures enjoyment.
- [Hunicke, LeBlanc and Zubek's MDA framework](https://aaai.org/papers/ws04-04-001-mda-a-formal-approach-to-game-design-and-game-research/) distinguishes rules, behavior in motion and player experience. It is a design vocabulary. Use it to trace the desired feeling back to the mechanism and to identify where evidence stops.
- Score a frozen probability with a [binary Brier score](https://journals.ametsoc.org/view/journals/wefo/22/5/waf1034_1.xml). The arithmetic compares probabilistic predictions of a defined event. It cannot validate the choice of event. Keep a voluntary replay, a stated preference and an account of enjoyment separate.
