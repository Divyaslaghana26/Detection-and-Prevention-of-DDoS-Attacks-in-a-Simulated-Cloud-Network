import numpy as np
import pandas as pd
import random
import tkinter as tk
from tkinter import ttk, messagebox
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

# ============================================================
# STEP 1: CREATE SIMULATED CLOUD ENVIRONMENT
# ============================================================
NUM_VMS = 10

VMs = pd.DataFrame({
    "VM_ID": np.arange(NUM_VMS),
    "CPU": np.random.randint(2000, 8000, NUM_VMS),
    "RAM": np.random.randint(4, 32, NUM_VMS),
    "Bandwidth": np.random.randint(100, 1000, NUM_VMS),
    "Trust": np.random.uniform(0.7, 1.0, NUM_VMS),
    "Status": "ACTIVE",
    "Attack_Count": 0        # ⭐ NEW COLUMN
})

# ============================================================
# STEP 2: TRAIN SIMPLE ML MODEL (Random Forest)
# ============================================================
data_size = 1000
X = pd.DataFrame({
    "Flow_Duration": np.random.randint(100, 100000, data_size),
    "Packet_Rate": np.random.randint(100, 15000, data_size),
})

y = np.where(X["Packet_Rate"] > 5000, 1, 0)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

x_train, x_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2)

rf = RandomForestClassifier(n_estimators=120)
rf.fit(x_train, y_train)

# ============================================================
# STEP 3: DDoS DETECTION FUNCTION
# ============================================================
def detect_ddos(flow_duration, packet_rate):
    inp = scaler.transform([[flow_duration, packet_rate]])
    pred = rf.predict(inp)[0]
    return "DDoS" if pred == 1 else "BENIGN"

# ============================================================
# STEP 4: PREVENTION FUNCTION
# ============================================================
def prevent_attack(vm_id):
    VMs.loc[vm_id, "Trust"] *= 0.2
    VMs.loc[vm_id, "Bandwidth"] *= 0.3
    VMs.loc[vm_id, "Status"] = "ISOLATED"

# ============================================================
# STEP 5: TKINTER GUI SETUP
# ============================================================
root = tk.Tk()
root.title("DDoS Detection & Prevention Simulator")
root.geometry("950x600")
root.configure(bg="#DDEEFF")

title_label = tk.Label(root, text="Cloud DDoS Detection & Prevention Simulator",
                       font=("Arial", 18, "bold"), bg="#DDEEFF")
title_label.pack(pady=10)

# ⭐ ADD "Attack_Count" COLUMN
tree = ttk.Treeview(root,
                    columns=("CPU","RAM","BW","Trust","Status","Attack_Count"),
                    show='headings',
                    height=10)
tree.pack(pady=20)

for col in ["CPU","RAM","BW","Trust","Status","Attack_Count"]:
    tree.heading(col, text=col)
    tree.column(col, width=120)

# Insert VM data
def update_vm_table():
    tree.delete(*tree.get_children())
    for _, row in VMs.iterrows():
        tree.insert("", "end", values=(
            row["CPU"],
            row["RAM"],
            int(row["Bandwidth"]),
            round(row["Trust"], 3),
            row["Status"],
            row["Attack_Count"]      # ⭐ NEW VALUE
        ))

update_vm_table()

# ============================================================
# STEP 6: ATTACK SIMULATION
# ============================================================
log_box = tk.Text(root, height=10, width=115)
log_box.pack(pady=10)

def simulate_attacks():
    try:
        num_attacks = int(entry_attacks.get())
    except:
        messagebox.showerror("Error", "Enter a valid number of attacks!")
        return

    log_box.delete(1.0, tk.END)
    log_box.insert(tk.END, f"Simulating {num_attacks} attacks...\n\n")

    for i in range(num_attacks):
        vm = random.randint(0, NUM_VMS - 1)
        flow = random.randint(1000, 90000)
        pkts = random.randint(500, 15000)

        # ⭐ INCREASE ATTACK COUNT
        VMs.loc[vm, "Attack_Count"] += 1

        detection = detect_ddos(flow, pkts)

        if detection == "DDoS":
            prevent_attack(vm)
            log_box.insert(tk.END,
                f"⚠️ Attack {i+1}: VM {vm} | DDoS DETECTED → VM ISOLATED\n")
        else:
            log_box.insert(tk.END,
                f"✔ Attack {i+1}: VM {vm} | Normal Traffic\n")

    update_vm_table()
    log_box.insert(tk.END, "\nSimulation complete.\n")

# ============================================================
# STEP 7: USER INPUT + BUTTON
# ============================================================
frame = tk.Frame(root, bg="#DDEEFF")
frame.pack()

tk.Label(frame, text="Enter Number of DDoS Attacks:",
         font=("Arial", 12), bg="#DDEEFF").grid(row=0, column=0)

entry_attacks = tk.Entry(frame, font=("Arial", 12), width=10)
entry_attacks.grid(row=0, column=1, padx=10)

simulate_btn = tk.Button(frame, text="Run Simulation",
                         font=("Arial", 12, "bold"),
                         command=simulate_attacks,
                         bg="#4CAF50", fg="white")
simulate_btn.grid(row=0, column=2, padx=10)

root.mainloop()
