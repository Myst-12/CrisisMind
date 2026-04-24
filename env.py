import json
import random

class CrisisEnv:
    def __init__(self, scenario_key=None):
        # Load all scenarios
        with open('scenarios.json', 'r') as f:
            self.all_scenarios = json.load(f)
        
        # If the user didn't pick one, we ask them or default
        if scenario_key is None:
            self.scenario = self.all_scenarios["scenario_01"]
        else:
            self.scenario = self.all_scenarios.get(scenario_key, self.all_scenarios["scenario_01"])
        
        self.max_steps = 12
        self.reset()

    def reset(self):
        """Starts the game fresh. Resets all counters and states."""
        self.step_count = 1
        self.is_solved = False
        
        # State Variables (0-100 scale)
        # These are the 'Metrics' Person 3 will plot on the UI
        self.state = {
            "reputation": 100,
            "legal_risk": 0,
            "funds": 100,
            "severity": 10  # Technical damage/spread level
        }
        
        # The 'Time Bomb' list for delayed consequences
        self.delayed_events = [] 

        print(f"\n🚀 MISSION START: {self.scenario['name']}")
        print(f"SITUATION: {self.scenario['initial_event']}")
        return self._get_obs()

    def _get_obs(self):
        """Standardized observation format for Person 2's AI Model."""
        return {
            "reputation": self.state["reputation"],
            "legal_risk": self.state["legal_risk"],
            "financial_loss": 100 - self.state["funds"], # Converts 'funds' to 'loss'
            "step": self.step_count
        }

    def get_agent_advice(self):
        """
        Theme #1: Multi-Agent Interaction. 
        Provides conflicting advice that the CEO must weigh.
        """
        return {
            "LEGAL": "Maintain strict confidentiality. Admitting fault now will guarantee a lost lawsuit later.",
            "PR": "Public trust is failing. A transparent apology now stops the reputation bleed.",
            "ENGINEER": "System integrity is low. We must divert all funds to technical forensics and patching.",
            "INVESTOR": "The market hates uncertainty. Make a definitive move to stabilize our stock price."
        }

    def step(self, action):
        """
        Theme #2: Long-Horizon Decision Making.
        Processes one turn and returns the result.
        """
        action = action.upper()
        step_events = [] # Captures everything that happened this turn for the logs

        # 1. Action Logic (The 'Physics' of the world)
        if action == "INVESTIGATE":
            self.state["funds"] -= 10
            # Reveal the clue specific to the current scenario
            discovery = self.scenario['discovery_clue']
            step_events.append(f"🔍 INVESTIGATION: {discovery}")
            self.is_solved = True # Root cause found

        elif action == "APOLOGIZE_PUBLICLY":
            self.state["reputation"] += 15
            # SCHEDULE A DELAYED CONSEQUENCE (The Trap)
            self.delayed_events.append({
                "trigger_step": self.step_count + 3,
                "impact": {"legal_risk": 30},
                "msg": "⚠️ LEGAL BLOWBACK: Your early apology was used in court as an admission of guilt!"
            })
            step_events.append("📢 Public apology sent. Reputation stabilized.")

        elif action == "PATCH_SYSTEM":
            self.state["funds"] -= 20
            self.state["severity"] -= 5
            step_events.append("🛠️ Technical patches applied. Data leak contained.")

        elif action == "DO_NOTHING":
            self.state["reputation"] -= 5
            self.state["legal_risk"] += 2
            step_events.append("⏳ Action delayed. No immediate change.")
        
        else:
            step_events.append(f"❓ Unknown action '{action}' attempted.")

        # 2. Theme #3: Stochastic (Random) Events
        # Adds unpredictability so the AI can't just memorize a path
        if self.step_count == 6 and random.random() < 0.3:
            msg = "🔥 WHISTLEBLOWER! Internal emails leaked to the press!"
            print(f"\n{msg}")
            step_events.append(msg)
            self.state["reputation"] -= 20
            self.state["legal_risk"] += 10

        # 3. Process Delayed Effects (Check for Time Bombs)
        triggered_msgs = self._trigger_delayed_events()
        step_events.extend(triggered_msgs)

        # 4. Reward Calculation
        # Reward = Reputation - Risk - (Severity * 2)
        reward = self.state["reputation"] - self.state["legal_risk"] - (self.state["severity"] * 2)
        
        # 5. Finalize turn
        done = self.step_count >= self.max_steps
        
        # Log entry for Person 3's UI and Person 2's training data
        log_entry = {
            "step": self.step_count,
            "action": action,
            "reward": reward,
            "events": step_events,
            "current_state": self.state.copy()
        }

        self.step_count += 1
        return self._get_obs(), reward, done, log_entry

    def _trigger_delayed_events(self):
        """Checks the queue for any consequences that are due now."""
        msgs = []
        for event in self.delayed_events[:]:
            if event["trigger_step"] == self.step_count:
                print(f"\n{event['msg']}")
                msgs.append(event['msg'])
                for key, value in event["impact"].items():
                    if key in self.state:
                        self.state[key] += value
                self.delayed_events.remove(event)
        return msgs

# --- TEST SCRIPT ---
if __name__ == "__main__":
    # Test Scenario 2 (Ransomware)
    env = CrisisEnv(scenario_key="scenario_02")
    print(f"ADVICE: {env.get_agent_advice()}")
    
    # Simulate a smart first move
    obs, reward, done, log = env.step("INVESTIGATE")
    print(f"TURN LOG: {log}")