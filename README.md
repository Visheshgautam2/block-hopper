# 🧱 Block Hopper

A 2D arcade-style infinite climbing game built using Python and Pygame.  
The game focuses on **precision, timing, and risk management** where every jump matters.

---

## 🎮 Gameplay

You control a block that climbs upward by jumping across platforms.

- Hold **SPACE** to charge your jump  
- Release to jump  
- Longer hold = higher jump  
- Holding too long can **break the platform**

> 🎯 Goal: Climb as high as possible without falling.

---

## ⚡ Features

### 🎯 Charge-Based Jump System
- Variable jump height based on hold duration
- Rewards precision and timing

### 🧱 Platform Types
- **Normal Platform** → Safe landing  
- **Weak Platform** → Breaks if overcharged  
- **Countdown Platform** → Disappears after a few seconds  
- **Booster Platform** → Launches player upward instantly  

### ⬆️ Infinite World
- Smooth vertical camera movement  
- Dynamic platform generation  

---

## 🎮 Controls

| Key           | Action              |
|--------------|--------------------|
| SPACE        | Charge & Jump      |
| LEFT ARROW   | Move Left          |
| RIGHT ARROW  | Move Right         |

---

## 🛠️ Tech Stack

- Python  
- Pygame  

---

## 🚀 Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/block-hopper.git
cd block-hopper
pip install pygame
python game.py
