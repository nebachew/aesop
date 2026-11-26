# GPU notebooks (Kaggle / Colab)

These stages run outside the repo because they need a GPU. I have not wired their exact APIs here, so follow each project's own README for the current commands.

## Music: ACE-Step 1.5
1. In a Kaggle notebook (GPU on) or Colab, install ACE-Step 1.5 from its official repository and follow its README.
2. Use `music.prompt` from `storyboard.json`. Generate 3 candidates of about 75 s with different seeds, and save them as `candidate_1.wav`, `candidate_2.wav`, `candidate_3.wav`.
3. Listen, pick one, write the reason in EXPERIMENTS.md, and save it as `outputs/music/score.wav`.
4. Log each run: `python -m pipeline.log_external --stage music --model ace-step-1.5 --where kaggle-t4 --latency-s <s> --gpu-minutes <m> --seed <n> --note "candidate 2, chosen"`

## Moving shots: Wan 2.2 TI2V-5B (optional)
Only after the rest of the film works. Upload `outputs/keyframes/<shot>.png`, generate a 5 s clip at 480p, save as `outputs/wan/<shot>.mp4`, and log it the same way with `--stage shots --shot <shot>`. `make film` automatically prefers `outputs/wan/<shot>.mp4` over Ken Burns for that shot.
