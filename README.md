# 🔒 Deadlock & Resource Allocation Simulator

An interactive web-based simulator for deadlock detection using the Banker's Algorithm. Built with Streamlit for a clean, user-friendly interface.

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   streamlit run app.py
   ```

3. ## Live Demo

Check out the live app here: [Deadlock Simulator](https://deadlock-bmmu.onrender.com/))
## ✨ Features

- **Interactive Configuration**: Set number of processes and resources
- **Matrix Input**: Configure allocation and maximum need matrices
- **Banker's Algorithm**: Complete implementation for deadlock detection
- **Visual Results**: Color-coded status indicators
  - 🟢 Green: Safe processes
  - 🔵 Blue: Waiting processes  
  - 🔴 Red: Deadlocked processes
- **Safe Sequence**: Display execution order if system is safe
- **Real-time Simulation**: Immediate feedback on system state

## 🎯 How to Use

1. **Configure System**: Set number of processes and resources in the sidebar
2. **Input Matrices**: 
   - Set available resources
   - Define allocation matrix (current allocations)
   - Define maximum need matrix (maximum required resources)
3. **Run Simulation**: Click "Run Deadlock Detection" button
4. **View Results**: Check safe sequences or identify deadlocked processes

## 🧮 Algorithm Details

The simulator implements the classic **Banker's Algorithm**:

1. **Calculate Need Matrix**: `Need[i][j] = Max[i][j] - Allocation[i][j]`
2. **Safety Check**: Find if there's a safe sequence where all processes can complete
3. **Deadlock Detection**: If no safe sequence exists, deadlock is detected

## 📋 Example Scenarios

### Safe State Example:
- 3 processes, 3 resources
- Available: [3, 3, 3]
- Allocation: P0=[0,1,0], P1=[2,0,0], P2=[3,0,2]
- Max Need: P0=[7,5,3], P1=[3,2,2], P2=[9,0,2]

### Deadlock Example:
- 3 processes, 3 resources  
- Available: [0, 0, 0]
- Allocation: P0=[2,0,0], P1=[0,2,0], P2=[0,0,2]
- Max Need: P0=[3,0,0], P1=[0,3,0], P2=[0,0,3]

## 🛠️ Technical Stack

- **Python 3.x**
- **Streamlit** - Interactive web framework
- **Pandas** - Data manipulation and display
- **NumPy** - Numerical computations

## 📖 Educational Use

Perfect for:
- Operating Systems courses
- Deadlock theory understanding
- Algorithm visualization
- Interactive learning

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

MIT License - feel free to use for educational purposes.
