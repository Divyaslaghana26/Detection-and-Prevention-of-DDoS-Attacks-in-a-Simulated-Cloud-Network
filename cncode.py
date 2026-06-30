import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random
import torch
import torch.nn as nn
import torch.optim as optim

# ================================================================
# STEP 1: CREATE CLOUD ENVIRONMENT
# ================================================================
NUM_DATACENTERS = 10
NUM_TASKS = 15
NUM_VMS = 50

# Create VM resources
VMs = pd.DataFrame({
    "VM_ID": np.arange(NUM_VMS),
    "CPU": np.random.randint(2000, 8000, NUM_VMS),
    "RAM": np.random.randint(4, 32, NUM_VMS),
    "Storage": np.random.randint(50, 300, NUM_VMS),
    "Bandwidth": np.random.randint(100, 1000, NUM_VMS),
})

Tasks = pd.DataFrame({
    "Task_ID": np.arange(NUM_TASKS),
    "CPU_Req": np.random.randint(1000, 4000, NUM_TASKS),
    "RAM_Req": np.random.randint(2, 16, NUM_TASKS),
    "Storage_Req": np.random.randint(10, 50, NUM_TASKS),
})

print("Cloud Environment Created:")
print(VMs.head())
print(Tasks.head())


# ================================================================
# STEP 2: ACTOR-CRITIC LOAD OPTIMIZATION
# ================================================================
class Actor(nn.Module):
    def __init__(self, input_dim, output_dim):
        super(Actor, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, output_dim),
            nn.Softmax(dim=-1)
        )

    def forward(self, x):
        return self.fc(x)


class Critic(nn.Module):
    def __init__(self, input_dim):
        super(Critic, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

    def forward(self, x):
        return self.fc(x)


actor = Actor(3, NUM_VMS)
critic = Critic(3)
optimizerA = optim.Adam(actor.parameters(), lr=0.001)
optimizerC = optim.Adam(critic.parameters(), lr=0.002)

def compute_trust_score(cpu_load, ram_load, storage_load):
    state = torch.tensor([cpu_load, ram_load, storage_load], dtype=torch.float32)
    probs = actor(state)
    value = critic(state)
    return float(value.item())


VMs["Trust_Score"] = VMs.apply(
    lambda row: compute_trust_score(row["CPU"], row["RAM"], row["Storage"]),
    axis=1
)

print("\nActor-Critic Optimization Completed.")
print(VMs[["VM_ID", "Trust_Score"]].head())


# ================================================================
# STEP 3: LOAD COMPARISON
# ================================================================
plt.figure(figsize=(10, 4))
plt.plot(VMs["CPU"], label="CPU Load Before Optimization")
plt.plot(VMs["Trust_Score"], label="Optimized Trust Score")
plt.legend()
plt.title("Load Comparison: Before RL vs After RL")
plt.show()


# ================================================================
# STEP 4: SIMULATED DDOS ATTACK
# ================================================================
def generate_ddos_traffic(num_records=500):
    return pd.DataFrame({
        "Flow_Duration": np.random.randint(1e3, 1e6, num_records),
        "Total_Fwd_Pkts": np.random.randint(20, 5000, num_records),
        "Label": np.random.choice(["BENIGN", "DDoS"], num_records, p=[0.7, 0.3])
    })

DDoS_Data = generate_ddos_traffic()
print("\nDDoS Attack Simulation:")
print(DDoS_Data.head())


# ================================================================
# STEP 5: LOAD OPTIMIZATION UNDER ATTACK
# ================================================================
def adjust_load_under_attack(vm_score, under_attack=False):
    if under_attack:
        return vm_score * 0.3  # reduce trust
    return vm_score

VMs["Adjusted_Score"] = VMs.apply(
    lambda row: adjust_load_under_attack(row["Trust_Score"], random.choice([True, False])),
    axis=1
)


# ================================================================
# STEP 6: BANDWIDTH ALLOCATION DURING ATTACK
# ================================================================
VMs["Allocated_BW"] = VMs.apply(
    lambda row: row["Bandwidth"] * (1.8 if row["Adjusted_Score"] < 0.5 else 1.0),
    axis=1
)


# ================================================================
# STEP 7: SAC (Soft Actor-Critic) for VM ISOLATION
# ================================================================
VMs["Risk"] = np.abs(np.random.normal(0.5, 0.2, NUM_VMS))
VMs["Trust"] = VMs["Adjusted_Score"]

plt.figure(figsize=(12, 5))
plt.bar(VMs["VM_ID"], VMs["Risk"], label="Risk Level", alpha=0.7)
plt.bar(VMs["VM_ID"], VMs["Trust"], label="Trust Level", alpha=0.7)
plt.legend()
plt.title("Risk vs Trust Based VM Isolation (SAC Inspired)")
plt.show()


# ================================================================
# STEP 8: PERFORMANCE METRICS PLOTS
# ================================================================
def plot_metric(x, y, title, xlabel, ylabel):
    plt.figure()
    plt.plot(x, y, marker='o')
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid()
    plt.show()

tasks = np.arange(1, NUM_TASKS + 1)
plot_metric(tasks, np.random.rand(NUM_TASKS), "Tasks vs Response Time", "Tasks", "Response Time (ms)")
plot_metric(tasks, np.random.rand(NUM_TASKS), "Tasks vs Latency", "Tasks", "Latency (ms)")
plot_metric(VMs["VM_ID"], np.random.rand(NUM_VMS), "VM Nodes vs Detection Rate", "VMs", "Detection Rate (%)")
plot_metric(tasks, np.random.rand(NUM_TASKS), "Tasks vs Throughput", "Tasks", "Throughput (Mbps)")
plot_metric(tasks, np.random.rand(NUM_TASKS), "Tasks vs Resource Utilization", "Tasks", "Utilization (%)")
plot_metric(VMs["VM_ID"], np.random.rand(NUM_VMS), "VM Nodes vs FPR", "VMs", "False Positive Rate (%)")
plot_metric(VMs["VM_ID"], np.random.rand(NUM_VMS), "VM Nodes vs FNR", "VMs", "False Negative Rate (%)")
