# NeuroGlove · Adaptive sampling

Run `python control.py glove` from the repository root. DQN selects and evaluates its bootstrap action with a target network. Double DQN selects with the online network and evaluates with the target network.

The state combines a low-cost motion proxy, the last sample and elapsed fraction. A hidden scalar follows smoothed random motion with additional noise. Hold the last sample for free, sample normally for 0.035 units or sample precisely for 0.105. The two sampling noise standard deviations are 0.06 and 0.015. The reward is negative absolute reconstruction error minus cost. The fixed baseline samples normally every tick.

Read [error, cost and counts](../results/) together. The agent can increase error while improving return. This synthetic scalar is not EMG. The simulator assumes ground truth for training and provides no diagnosis or physical battery estimate. A follow-up could impose a maximum consecutive hold time and report peak error.
