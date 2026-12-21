# Edge radio power control

Run `python control.py energy` from the repository root. Compare SAC and PPO with constant half power.

The observation contains normalized backlog, channel quality and elapsed fraction. The action in [−1, 1] maps to power p in [0, 1]. Each tick adds uniform demand in [0, 1]. The radio serves at most p × (0.6 + 1.4 × quality) units, then drops backlog above three. Quality is redrawn uniformly each tick.

Reward equals delivered work minus 0.6 × p², twice the dropped work and 0.15 × remaining backlog. The [tables](../results/) report total p² as energy. These abstract quantities do not measure watts or joules. Test bursty arrivals or persistent poor channel quality before drawing conclusions about reliability.
