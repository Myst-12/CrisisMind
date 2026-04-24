from env import CrisisEnv
import json

game = CrisisEnv()
advice = game.get_agent_advice()

# We are going to record what a 'Good CEO' would do
# This helps Person 2 build the synthetic dataset
sample = {
    "input": {
        "state": game.state,
        "advice": advice
    },
    "ideal_action": "INVESTIGATE",
    "reasoning": "We cannot act without knowing if the leak is internal or external."
}

with open("data_preview.json", "w") as f:
    json.dump(sample, f, indent=4)

print("✅ Data preview generated for Person 2!")