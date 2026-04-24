from env import CrisisEnv
import json

# 1. CRISIS SELECTION MENU
with open('scenarios.json', 'r') as f:
    available = json.load(f)

print("\n⚖️ WELCOME TO CRISISMIND 🧠")
print("---------------------------")
print("Select a Crisis to simulate:")
for key, data in available.items():
    print(f"[{key}] - {data['name']}")

choice = input("\nEnter Scenario Key (e.g., scenario_01): ")

# 2. Start the game with the user's choice
game = CrisisEnv(scenario_key=choice)

# 3. THE GAME LOOP (Theme #2: Long-Horizon)
while True:
    # Get current observations
    obs = game._get_obs()
    advice = game.get_agent_advice()

    print(f"\n--- STEP {obs['step']} / 12 ---")
    print(f"STATS: {obs}")
    
    print("\n💡 AGENT ADVICE:")
    for agent, text in advice.items():
        print(f"- {agent}: {text}")

    print("\nACTIONS: [INVESTIGATE] [APOLOGIZE_PUBLICLY] [PATCH_SYSTEM] [DO_NOTHING] [EXIT]")
    action = input("Your Decision: ").strip().upper()

    if action == "EXIT":
        break

    # Execute the move
    new_obs, reward, done, log = game.step(action)

    print("\n--- TURN RESULTS ---")
    for event in log['events']:
        print(f"• {event}")
    print(f"Turn Reward: {reward}")

    if done:
        print("\n🏆 CRISIS CONCLUDED 🏆")
        print(f"Final Outcome: {new_obs['state']}")
        break