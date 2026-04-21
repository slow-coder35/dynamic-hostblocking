# SDN Dynamic Host Blocking System

**Project Type:** SDN Mininet based Simulation Project - Orange Problem  
**Controller:** POX OpenFlow Controller  

## 1. Problem Statement
The objective of this project is to implement a controller-based security system that dynamically blocks hosts based on suspicious traffic behavior. 

Using Mininet and the POX controller, the system monitors `PacketIn` events. If a host exceeds a predefined packet threshold (simulating a flood or DoS attack), the controller dynamically installs high-priority OpenFlow rules (match-action) to block the offending host's MAC address. Normal traffic for authorized hosts remains unaffected.

## 2. Project Structure
This repository contains the following critical files:
* `ext/host_blocker.py`: The custom POX controller component containing the traffic monitoring, packet counting, and dynamic rule installation logic.
* `topology.py`: The Mininet script that provisions a simple topology (1 Switch, 2 Hosts) and connects to the POX controller on port 6633.

---

## 3. Execution Commands & Setup
This project requires two separate terminal windows running simultaneously.

### Step 1: Clean the Environment
Before starting, ensure no previous Mininet instances are running in the background to avoid `RTNETLINK` crash errors.
```bash
sudo mn -c

Step 2: Start the Controller (Terminal 1)
Navigate to the POX directory and launch the custom security component.

Bash
cd ~/sdn_project/pox
python3 pox.py host_blocker

Step 3: Start the Network Topology (Terminal 2)
Navigate to the directory containing the topology script and start Mininet.

sudo python3 topology.py
Creates the virtual network (h1, h2, s1) and connects the switch (s1) to the POX controller. You will enter the mininet> CLI.

