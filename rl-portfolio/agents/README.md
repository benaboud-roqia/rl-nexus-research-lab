# Cooperative dispatch with independent Q-learning

Run `python agents/train.py` from the repository root. Two autonomous workers each observe the lengths of two queues and choose one queue simultaneously. Each can serve one job per tick. They can split up or jointly serve a backlog. Each queue holds four jobs. Arrivals are independent binomial draws with two trials and probabilities 0.55 and 0.25.

Each worker learns a separate 5 × 5 × 2 Q-table from the same reward. Each completion earns one, overflow costs two per job, and each pending job before clipping costs 0.1. Discount is 0.9, learning rate 0.08 and exploration decays from 0.8 to 0.03. The fixed baseline dedicates one worker to each queue.

Training uses 1,500 episodes with even seeds. Evaluation averages 100 greedy 64-tick episodes with odd seeds. [Results](../results/) include lost and served jobs. Workers share observations and payoffs, with no explicit messages. Try reversing the demand imbalance at evaluation to measure specialization.
