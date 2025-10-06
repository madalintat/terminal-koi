# 🐟 Terminal Koi Pond

<div align="center">

**A mesmerizing lofi terminal visualization with emergent AI**

*Watch koi fish swim gracefully through a Japanese-inspired pond, right in your terminal*

</div>

---

## ✨ Features

🐠 **Emergent AI Behavior** - Koi fish exhibit realistic flocking, energy management, and natural swimming patterns
🌸 **Beautiful Scenery** - Cherry blossom petals, traditional Japanese architecture, distant mountains
🪷 **Rich Ecosystem** - Lily pads, dragonflies, birds, clouds, and dynamic water effects
🎨 **Stunning Visuals** - Full color terminal graphics with smooth animations
⚙️ **Highly Customizable** - Control every aspect with command-line flags
🧘 **Peaceful & Relaxing** - Perfect background for coding, studying, or meditation

---

## 🚀 Quick Start

```bash
# Make the script executable
chmod +x koi.py

# Run with default settings
./koi.py

# Or use Python directly
python3 koi.py
```

Press `Q` or `ESC` to quit. Sit back and enjoy the zen!

---

## 🎮 Command-Line Options

### Basic Options

| Flag | Long Form | Description | Default |
|------|-----------|-------------|---------|
| `-k` | `--koi` | Number of koi fish | 6 |
| `-l` | `--lilypads` | Number of lily pads | 8 |
| `-d` | `--dragonflies` | Number of dragonflies | 2 |

### Performance Options

| Flag | Long Form | Description | Default |
|------|-----------|-------------|---------|
| `-s` | `--speed` | Animation speed multiplier | 1.0 |
| `-f` | `--fps` | Frames per second | 30 |

### Visual Options

| Flag | Description |
|------|-------------|
| `--no-petals` | Disable falling sakura petals |
| `--no-birds` | Disable flying birds |
| `--no-clouds` | Disable drifting clouds |
| `--minimal` | Minimal mode (disables petals, birds, and clouds) |

---

## 🎯 Example Usage

### Crowded Pond
```bash
./koi.py -k 15 -l 12 -d 5
```
Create a bustling ecosystem with many koi and dragonflies!

### Zen Mode
```bash
./koi.py -k 3 -l 4 -s 0.5 --minimal
```
Slow, peaceful animation with minimal distractions.

### Performance Mode
```bash
./koi.py -f 60 -s 2.0
```
Buttery smooth 60 FPS with faster animation.

### Custom Scene
```bash
./koi.py -k 8 -l 10 -d 3 --no-birds
```
Personalize your pond exactly how you like it!

---

## 🧠 Emergent AI Behaviors

The koi fish aren't just randomly moving - they're powered by sophisticated emergent AI:

- **Flocking Intelligence** - Separation, alignment, and cohesion with nearby koi
- **Energy Management** - Fish get tired and rest near lily pads to recover
- **Food Seeking** - Koi search for food and compete for resources
- **Circadian Rhythm** - Activity levels change based on simulated time of day
- **Natural Movement** - Smooth turning, realistic swimming patterns, and tail physics
- **Ecosystem Awareness** - Dragonflies flee from koi and rest on lily pads

---

## 🎨 What You'll See

### Environment Layers
- 🏔️ **Distant Mountains** - Majestic peaks in the background
- ☁️ **Drifting Clouds** - Slowly moving across the sky
- 🏯 **Japanese Architecture** - Traditional buildings with twinkling lanterns
- 🌸 **Cherry Blossoms** - Gentle sakura petals falling through the scene
- 🕊️ **Flying Birds** - Occasional birds crossing the sky
- 💧 **Water Effects** - Ripples, shimmer, and reflections

### Living Creatures
- 🐟 **Koi Fish** - The stars of the show with emergent behaviors
- 🪲 **Dragonflies** - Darting around and landing on lily pads
- 🪷 **Lily Pads** - Gently swaying platforms for rest

### Dynamic Effects
- 🌀 **Ripples** - Expanding water circles from koi movement
- ✨ **Water Shimmer** - Subtle light dancing on the surface
- 🍱 **Food Spots** - Temporary feeding locations that attract koi
- 💡 **Lantern Lights** - Twinkling lights in buildings
- 🎭 **Visual Feedback** - Koi change color when feeding (yellow) or resting (cyan)

---

## 🖥️ Requirements

- Python 3.6 or higher
- Terminal with color support (256 colors recommended)
- Minimum terminal size: 60x20 characters
- Works on macOS, Linux, and Windows (with proper terminal)

**No external dependencies required!** Uses only Python standard library (`curses`, `math`, `random`, `time`, `argparse`, `dataclasses`).

---

## 💡 Tips

- **Terminal Size** - Larger terminals provide more swimming space and better visuals
- **Color Support** - Use a modern terminal emulator for best colors (iTerm2, Alacritty, Windows Terminal)
- **Font** - Monospace fonts with good Unicode support work best
- **Performance** - If experiencing lag, try `--minimal` or lower `-f` (FPS)
- **Speed** - Use `-s 0.3` for ultra-relaxing slow-motion mode
- **Background** - Perfect for keeping open in a terminal tab while you work

---

## 🎓 Educational Value

This project demonstrates several advanced programming concepts:

- **Emergent Behavior** - Complex patterns arising from simple rules
- **Boids Algorithm** - Classic flocking simulation (separation, alignment, cohesion)
- **State Machines** - Energy management and behavior switching
- **Delta Time** - Frame-rate independent animation
- **Vector Math** - Angles, forces, and smooth interpolation
- **Terminal Graphics** - Using curses for real-time visualization

Perfect for learning about:
- AI and agent-based simulation
- Game development concepts
- Object-oriented design with dataclasses
- Real-time animation techniques

---

## 🌟 Fun Facts

- Each koi has its own personality with unique speeds and turning rates
- Dragonflies actively avoid koi when they get too close
- The circadian rhythm affects how active the koi are
- Buildings have randomly generated window patterns (seeded for consistency)
- Koi seek shade under lily pads when tired
- Multiple food spots can appear, creating competition among koi

---

## 📝 License

This project is open source. Feel free to modify, share, and enjoy!

---

## 🙏 Credits

Created with ❤️ for terminal enthusiasts and lofi lovers everywhere.

*May your terminal be ever peaceful and your koi forever graceful.*

---

<div align="center">

**Enjoy your zen garden** 🧘‍♂️✨

```
     ><>
  ><>   ><>
     (@)
  ><>   ><>
     ><>
```

</div>
