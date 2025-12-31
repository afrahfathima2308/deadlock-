import streamlit as st
import pandas as pd
import numpy as np
from typing import List, Tuple, Optional

class DeadlockSimulator:
    """Deadlock & Resource Allocation Simulator using Banker's Algorithm"""
    
    def __init__(self):
        self.processes = 0
        self.resources = 0
        self.allocation = []
        self.max_need = []
        self.available = []
        self.need = []
        self.safe_sequence = []
        self.deadlocked_processes = []
        
    def calculate_need_matrix(self):
        """Calculate need matrix: need[i][j] = max[i][j] - allocation[i][j]"""
        self.need = []
        for i in range(self.processes):
            row = []
            for j in range(self.resources):
                row.append(self.max_need[i][j] - self.allocation[i][j])
            self.need.append(row)
    
    def is_safe_state(self) -> Tuple[bool, List[int]]:
        """Check if current state is safe using Banker's Algorithm"""
        # Calculate need matrix
        self.calculate_need_matrix()
        
        # Initialize work and finish arrays
        work = self.available.copy()
        finish = [False] * self.processes
        safe_sequence = []
        
        # Find a process that can be completed
        while len(safe_sequence) < self.processes:
            found = False
            for i in range(self.processes):
                if not finish[i]:
                    # Check if need[i] <= work
                    can_allocate = all(self.need[i][j] <= work[j] for j in range(self.resources))
                    if can_allocate:
                        # Process i can complete
                        for j in range(self.resources):
                            work[j] += self.allocation[i][j]
                        finish[i] = True
                        safe_sequence.append(i)
                        found = True
                        break
            
            if not found:
                # No process can be completed - unsafe state
                self.deadlocked_processes = [i for i in range(self.processes) if not finish[i]]
                return False, []
        
        self.safe_sequence = safe_sequence
        self.deadlocked_processes = []
        return True, safe_sequence
    
    def check_deadlock(self) -> Tuple[bool, List[int]]:
        """Check for deadlock and return deadlocked processes"""
        is_safe, sequence = self.is_safe_state()
        return not is_safe, self.deadlocked_processes

def create_input_matrix(rows: int, cols: int, default_value: int = 0) -> pd.DataFrame:
    """Create an interactive matrix input using Streamlit"""
    data = []
    for i in range(rows):
        row = []
        for j in range(cols):
            row.append(default_value)
        data.append(row)
    
    df = pd.DataFrame(data, 
                     index=[f"Process {i}" for i in range(rows)],
                     columns=[f"Resource {j}" for j in range(cols)])
    return df

def color_code_status(val, process_idx: int, deadlocked: List[int], safe_sequence: List[int]):
    """Apply vibrant color coding to status values"""
    if process_idx in deadlocked:
        return 'background: linear-gradient(135deg, #fee2e2, #fecaca); color: #dc2626; border-radius: 8px; font-weight: 600;'  # Vibrant red for deadlocked
    elif process_idx in safe_sequence:
        return 'background: linear-gradient(135deg, #dcfce7, #bbf7d0); color: #16a34a; border-radius: 8px; font-weight: 600;'  # Vibrant green for safe
    else:
        return 'background: linear-gradient(135deg, #dbeafe, #bfdbfe); color: #2563eb; border-radius: 8px; font-weight: 600;'  # Vibrant blue for waiting

def main():
    st.set_page_config(
        page_title="Deadlock & Resource Allocation Simulator",
        page_icon="🔒",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for vibrant multi-color theme
    st.markdown("""
    <style>
    /* Main theme colors - vibrant and modern */
    :root {
        --primary-blue: #3B82F6;
        --secondary-blue: #60A5FA;
        --accent-teal: #06B6D4;
        --success-green: #10B981;
        --warning-orange: #F59E0B;
        --danger-red: #EF4444;
        --purple-accent: #8B5CF6;
        --pink-accent: #EC4899;
        --light-bg: #F8FAFC;
        --gradient-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --gradient-secondary: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --gradient-success: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --gradient-warning: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        --gradient-danger: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
    }
    
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Header styling */
    .main-header {
        background: var(--gradient-primary);
        padding: 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-20px) rotate(180deg); }
    }
    
    .main-header h1 {
        color: white;
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        color: white;
        font-size: 1.2rem;
        text-align: center;
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: var(--gradient-secondary);
    }
    
    .sidebar .sidebar-content {
        background: var(--gradient-secondary);
        border-radius: 0 20px 20px 0;
    }
    
    /* Button styling */
    .stButton > button {
        background: var(--gradient-primary);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 15px 35px rgba(102, 126, 234, 0.6);
        background: var(--gradient-secondary);
    }
    
    /* Primary button styling */
    .stButton > button[kind="primary"] {
        background: var(--gradient-danger);
        font-size: 1.1rem;
        padding: 0.7rem 2.5rem;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { box-shadow: 0 8px 25px rgba(250, 112, 154, 0.4); }
        50% { box-shadow: 0 15px 35px rgba(250, 112, 154, 0.8); }
        100% { box-shadow: 0 8px 25px rgba(250, 112, 154, 0.4); }
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: linear-gradient(90deg, #f0f9ff 0%, #e0f2fe 100%);
        border-radius: 15px;
        padding: 8px;
        box-shadow: 0 4px 15px rgba(6, 182, 212, 0.2);
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 12px;
        padding: 12px 24px;
        color: var(--accent-teal);
        font-weight: 600;
        transition: all 0.3s ease;
        border: 2px solid transparent;
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--gradient-success);
        color: white;
        box-shadow: 0 8px 25px rgba(67, 233, 123, 0.4);
        border: 2px solid rgba(255, 255, 255, 0.3);
        transform: translateY(-2px);
    }
    
    /* Metric styling */
    .metric-container {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        padding: 1.5rem;
        border-radius: 20px;
        border-left: 6px solid var(--accent-teal);
        box-shadow: 0 10px 30px rgba(6, 182, 212, 0.2);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .metric-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--gradient-primary);
    }
    
    .metric-container:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(6, 182, 212, 0.3);
    }
    
    /* Dataframe styling */
    .dataframe {
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(59, 130, 246, 0.2);
        border: 2px solid rgba(59, 130, 246, 0.1);
    }
    
    .dataframe th {
        background: var(--gradient-primary);
        color: white;
        font-weight: 600;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
    }
    
    .dataframe td {
        transition: all 0.2s ease;
    }
    
    .dataframe tr:hover td {
        background-color: rgba(59, 130, 246, 0.05);
        transform: scale(1.01);
    }
    
    /* Success/Error message styling */
    .stSuccess {
        background: var(--gradient-success);
        border-radius: 15px;
        border-left: 6px solid var(--success-green);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.3);
    }
    
    .stError {
        background: var(--gradient-danger);
        border-radius: 15px;
        border-left: 6px solid var(--danger-red);
        box-shadow: 0 8px 25px rgba(239, 68, 68, 0.3);
    }
    
    .stInfo {
        background: var(--gradient-secondary);
        border-radius: 15px;
        border-left: 6px solid var(--pink-accent);
        box-shadow: 0 8px 25px rgba(236, 72, 153, 0.3);
    }
    
    /* Number input styling */
    .stNumberInput > div > div > input {
        border-radius: 12px;
        border: 2px solid rgba(59, 130, 246, 0.2);
        transition: all 0.3s ease;
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    }
    
    .stNumberInput > div > div > input:focus {
        border-color: var(--accent-teal);
        box-shadow: 0 0 0 4px rgba(6, 182, 212, 0.2);
        transform: scale(1.02);
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        border-radius: 12px;
        border: 2px solid rgba(59, 130, 246, 0.2);
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    }
    
    /* Sidebar header */
    .css-1v0mbdj {
        color: white;
        font-weight: 700;
        font-size: 1.2rem;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    /* Custom card styling */
    .custom-card {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        padding: 1.5rem;
        border-radius: 20px;
        box-shadow: 0 15px 35px rgba(59, 130, 246, 0.15);
        border: 2px solid rgba(59, 130, 246, 0.1);
        margin: 1rem 0;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .custom-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-primary);
    }
    
    .custom-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 20px 40px rgba(59, 130, 246, 0.25);
    }
    
    /* Spinner styling */
    .stSpinner > div {
        border-top-color: var(--accent-teal);
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background: var(--gradient-primary);
        border-radius: 10px;
    }
    
    /* Additional animations */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .main .block-container {
        animation: fadeInUp 0.6s ease-out;
    }
    </style>
    """, unsafe_allow_html=True)
    
    
    # Main header with gradient background
    st.markdown("""
    <div class="main-header">
        <h1>🔒 Deadlock & Resource Allocation Simulator</h1>
        <p>Interactive dashboard for deadlock detection using Banker's Algorithm</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'simulator' not in st.session_state:
        st.session_state.simulator = DeadlockSimulator()
    
    # Dark theme toggle
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    
    # Sidebar for configuration with custom styling
    st.sidebar.markdown("""
    <div style="background: var(--gradient-primary); 
                padding: 1.5rem; border-radius: 15px; margin-bottom: 1.5rem; text-align: center;
                box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.4rem; font-weight: 700; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">⚙️ Configuration</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Dark mode toggle
    st.sidebar.markdown("---")
    dark_mode = st.sidebar.toggle("🌙 Dark Mode", value=False, help="Switch between light and dark themes")
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    st.session_state.dark_mode = dark_mode
    
    # Add dark theme CSS when dark mode is enabled (after session state initialization)
    if st.session_state.dark_mode:
        st.markdown("""
        <style>
        /* Dark theme overrides */
        .main {
            background-color: #0f172a !important;
            color: #e2e8f0 !important;
        }
        
        .main .block-container {
            background-color: #0f172a !important;
            color: #e2e8f0 !important;
        }
        
        /* Dark theme custom cards */
        .custom-card {
            background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
            color: #e2e8f0 !important;
            border: 2px solid rgba(59, 130, 246, 0.3) !important;
        }
        
        /* Dark theme metric containers */
        .metric-container {
            background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
            color: #e2e8f0 !important;
            border-left: 6px solid var(--accent-teal) !important;
        }
        
        /* Dark theme dataframes */
        .dataframe {
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
            border: 2px solid rgba(59, 130, 246, 0.3) !important;
        }
        
        .dataframe td {
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
        }
        
        .dataframe tr:hover td {
            background-color: rgba(59, 130, 246, 0.2) !important;
        }
        
        /* Dark theme inputs */
        .stNumberInput > div > div > input,
        .stSelectbox > div > div {
            background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
            color: #e2e8f0 !important;
            border: 2px solid rgba(59, 130, 246, 0.3) !important;
        }
        
        /* Dark theme text elements */
        .stMarkdown h1,
        .stMarkdown h2,
        .stMarkdown h3,
        .stMarkdown h4,
        .stMarkdown p,
        .stMarkdown li {
            color: #e2e8f0 !important;
        }
        
        /* Keep vibrant colors in dark mode */
        .stSuccess {
            background: var(--gradient-success) !important;
        }
        
        .stError {
            background: var(--gradient-danger) !important;
        }
        
        .stInfo {
            background: var(--gradient-secondary) !important;
        }
        </style>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        num_processes = st.number_input("🔢 Processes", min_value=1, max_value=10, value=3, help="Number of processes in the system")
    with col2:
        num_resources = st.number_input("📦 Resources", min_value=1, max_value=10, value=3, help="Number of resource types")
    
    simulator = st.session_state.simulator
    simulator.processes = num_processes
    simulator.resources = num_resources
    
    # Main content area
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Input Matrices", "🎯 Simulation", "📈 Results", "ℹ️ About"])
    
    with tab1:
        st.markdown("""
        <div class="custom-card">
            <h2 style="color: var(--dark-purple); margin-bottom: 0.5rem;">📊 Input Matrices</h2>
            <p style="color: var(--primary-purple); margin-bottom: 1rem;">Configure the resource allocation scenario</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Available Resources
        st.markdown("""
        <div class="custom-card">
            <h3 style="color: var(--dark-purple); margin-bottom: 1rem;">💎 Available Resources</h3>
        </div>
        """, unsafe_allow_html=True)
        
        available_inputs = []
        cols = st.columns(min(num_resources, 4))
        for i in range(num_resources):
            with cols[i % 4]:
                available_inputs.append(
                    st.number_input(f"🔹 Resource {i}", min_value=0, value=3, key=f"available_{i}", help=f"Available units of resource {i}")
                )
        simulator.available = available_inputs
        
        # Allocation Matrix
        st.markdown("""
        <div class="custom-card">
            <h3 style="color: var(--dark-purple); margin-bottom: 0.5rem;">🔄 Allocation Matrix</h3>
            <p style="color: var(--primary-purple); margin-bottom: 1rem;">Resources currently allocated to each process</p>
        </div>
        """, unsafe_allow_html=True)
        
        allocation_data = []
        for i in range(num_processes):
            row = []
            cols = st.columns(num_resources)
            for j in range(num_resources):
                with cols[j]:
                    row.append(st.number_input(
                        f"P{i}R{j}", 
                        min_value=0, 
                        value=1 if i < j else 0,
                        key=f"alloc_{i}_{j}",
                        label_visibility="collapsed"
                    ))
            allocation_data.append(row)
        simulator.allocation = allocation_data
        
        # Display allocation matrix nicely
        alloc_df = pd.DataFrame(allocation_data,
                               index=[f"🔄 Process {i}" for i in range(num_processes)],
                               columns=[f"🔹 Resource {j}" for j in range(num_resources)])
        st.dataframe(alloc_df, use_container_width=True)
        
        # Max Need Matrix
        st.markdown("""
        <div class="custom-card">
            <h3 style="color: var(--dark-purple); margin-bottom: 0.5rem;">📈 Maximum Need Matrix</h3>
            <p style="color: var(--primary-purple); margin-bottom: 1rem;">Maximum resources each process might need</p>
        </div>
        """, unsafe_allow_html=True)
        
        max_need_data = []
        for i in range(num_processes):
            row = []
            cols = st.columns(num_resources)
            for j in range(num_resources):
                with cols[j]:
                    row.append(st.number_input(
                        f"P{i}R{j}", 
                        min_value=allocation_data[i][j], 
                        value=allocation_data[i][j] + 2,
                        key=f"max_{i}_{j}",
                        label_visibility="collapsed"
                    ))
            max_need_data.append(row)
        simulator.max_need = max_need_data
        
        # Display max need matrix nicely
        max_df = pd.DataFrame(max_need_data,
                             index=[f"📈 Process {i}" for i in range(num_processes)],
                             columns=[f"🔹 Resource {j}" for j in range(num_resources)])
        st.dataframe(max_df, use_container_width=True)
    
    with tab2:
        st.markdown("""
        <div class="custom-card">
            <h2 style="color: var(--dark-purple); margin-bottom: 0.5rem;">🎯 Run Simulation</h2>
            <p style="color: var(--primary-purple); margin-bottom: 1rem;">Execute the Banker's Algorithm to detect deadlocks</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Add simulation options
        col1, col2 = st.columns(2)
        with col1:
            show_steps = st.checkbox("📋 Show Step-by-Step", value=True, help="Display detailed algorithm steps")
        with col2:
            show_visualization = st.checkbox("📊 Show Visualization", value=True, help="Display interactive charts")
        
        # Matrix validation status
        matrix_valid = (len(simulator.allocation) == simulator.processes and 
                       len(simulator.max_need) == simulator.processes and
                       len(simulator.available) == simulator.resources)
        
        if matrix_valid:
            st.success("✅ All matrices are properly configured!")
        else:
            st.warning("⚠️ Please configure all matrices in the Input Matrices tab before running simulation.")
        
        # Center the button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🚀 Run Deadlock Detection", type="primary", use_container_width=True):
                # Validate matrix dimensions before running simulation
                if (len(simulator.allocation) != simulator.processes or 
                    len(simulator.max_need) != simulator.processes or
                    len(simulator.available) != simulator.resources):
                    st.error("⚠️ Matrix dimensions don't match configuration. Please check your inputs and try again.")
                else:
                    with st.spinner("Running Banker's Algorithm..."):
                        # Run the simulation
                        is_safe, safe_sequence = simulator.is_safe_state()
                        has_deadlock, deadlocked_processes = simulator.check_deadlock()
                        
                        # Store results in session state
                        st.session_state.is_safe = is_safe
                        st.session_state.safe_sequence = safe_sequence
                        st.session_state.has_deadlock = has_deadlock
                        st.session_state.deadlocked_processes = deadlocked_processes
                        st.session_state.need_matrix = simulator.need
                        st.session_state.show_steps = show_steps
                        st.session_state.show_visualization = show_visualization
                        
                        st.success("✅ Simulation completed!")
                    
                    # Show step-by-step if enabled
                    if show_steps and 'safe_sequence' in st.session_state:
                        st.markdown("""
                        <div class="custom-card">
                            <h3 style="color: var(--accent-teal); margin-bottom: 1rem;">📋 Algorithm Steps</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        steps_col1, steps_col2 = st.columns(2)
                        with steps_col1:
                            st.markdown("**Step 1: Calculate Need Matrix**")
                            st.code(f"Need[i][j] = Max[i][j] - Allocation[i][j]", language="text")
                            
                        with steps_col2:
                            st.markdown("**Step 2: Initialize Work & Finish**")
                            st.code(f"Work = Available = {simulator.available}\nFinish = [False] * {simulator.processes}", language="text")
                        
                        if st.session_state.is_safe:
                            st.markdown("**Step 3: Safe Sequence Found**")
                            st.code(f"Safe Sequence: {[f'P{i}' for i in safe_sequence]}", language="text")
                        else:
                            st.markdown("**Step 3: No Safe Sequence**")
                            st.code(f"Deadlocked Processes: {[f'P{i}' for i in deadlocked_processes]}", language="text")
                    
                    # Show visualization if enabled
                    if show_visualization and 'safe_sequence' in st.session_state:
                        st.markdown("""
                        <div class="custom-card">
                            <h3 style="color: var(--accent-teal); margin-bottom: 1rem;">📊 Resource Allocation Visualization</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Create resource allocation chart
                        viz_col1, viz_col2 = st.columns(2)
                        
                        with viz_col1:
                            # Process status chart
                            process_data = []
                            for i in range(simulator.processes):
                                if i in st.session_state.deadlocked_processes:
                                    status = "Deadlocked"
                                    color = "#EF4444"
                                elif i in st.session_state.safe_sequence:
                                    status = "Safe"
                                    color = "#10B981"
                                else:
                                    status = "Waiting"
                                    color = "#3B82F6"
                                
                                # Safely calculate sums with bounds checking
                                allocated = sum(simulator.allocation[i]) if i < len(simulator.allocation) else 0
                                max_need = sum(simulator.max_need[i]) if i < len(simulator.max_need) else 0
                                need = sum(st.session_state.need_matrix[i]) if i < len(st.session_state.need_matrix) else 0
                                
                                process_data.append({
                                    "Process": f"P{i}",
                                    "Status": status,
                                    "Allocated": allocated,
                                    "Max Need": max_need,
                                    "Need": need
                                })
                            
                            import plotly.express as px
                            import plotly.graph_objects as go
                            
                            # Create process status bar chart
                            fig = px.bar(process_data, 
                                        x="Process", 
                                        y=["Allocated", "Need"], 
                                        title="Process Resource Usage",
                                        color_discrete_map={"Allocated": "#3B82F6", "Need": "#F59E0B"})
                            fig.update_layout(
                                plot_bgcolor='rgba(0,0,0,0)',
                                paper_bgcolor='rgba(0,0,0,0)',
                                font=dict(color='#1e293b')
                            )
                            st.plotly_chart(fig, use_container_width=True)
                        
                        with viz_col2:
                            # Resource availability pie chart
                            total_available = sum(simulator.available)
                            allocated_total = sum(sum(row) for row in simulator.allocation)
                            free_resources = total_available - allocated_total
                            
                            fig = go.Figure(data=[go.Pie(
                                labels=['Allocated', 'Available'],
                                values=[allocated_total, free_resources],
                                marker_colors=['#EF4444', '#10B981'],
                                hole=0.3
                            )])
                            fig.update_layout(
                                title="Resource Distribution",
                                plot_bgcolor='rgba(0,0,0,0)',
                                paper_bgcolor='rgba(0,0,0,0)',
                                font=dict(color='#1e293b')
                            )
                            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown("""
        <div class="custom-card">
            <h2 style="color: var(--dark-purple); margin-bottom: 0.5rem;">📈 Simulation Results</h2>
            <p style="color: var(--primary-purple); margin-bottom: 1rem;">Analysis of the Banker's Algorithm execution</p>
        </div>
        """, unsafe_allow_html=True)
        
        if 'is_safe' in st.session_state:
            # Overall Status with custom styling
            st.markdown("""
            <div class="custom-card">
                <h3 style="color: var(--dark-purple); margin-bottom: 1rem;">📊 System Status Overview</h3>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.session_state.is_safe:
                    st.markdown("""
                    <div class="metric-container">
                        <h4 style="color: #10B981; margin-bottom: 0.5rem;">System State</h4>
                        <h2 style="color: #059669; margin: 0;">✅ Safe</h2>
                        <p style="color: #065F46; margin: 0;">No deadlock</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="metric-container">
                        <h4 style="color: #EF4444; margin-bottom: 0.5rem;">System State</h4>
                        <h2 style="color: #DC2626; margin: 0;">❌ Unsafe</h2>
                        <p style="color: #991B1B; margin: 0;">Deadlock detected</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-container">
                    <h4 style="color: var(--primary-purple); margin-bottom: 0.5rem;">Deadlocked Processes</h4>
                    <h2 style="color: var(--dark-purple); margin: 0;">{len(st.session_state.deadlocked_processes)}</h2>
                    <p style="color: var(--primary-purple); margin: 0;">Processes in deadlock</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                if st.session_state.is_safe:
                    st.markdown(f"""
                    <div class="metric-container">
                        <h4 style="color: var(--primary-purple); margin-bottom: 0.5rem;">Safe Sequence Length</h4>
                        <h2 style="color: var(--dark-purple); margin: 0;">{len(st.session_state.safe_sequence)}</h2>
                        <p style="color: var(--primary-purple); margin: 0;">Execution steps</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Safe Sequence
            if st.session_state.is_safe and st.session_state.safe_sequence:
                st.markdown("""
                <div class="custom-card">
                    <h3 style="color: #10B981; margin-bottom: 1rem;">✅ Safe Execution Sequence</h3>
                </div>
                """, unsafe_allow_html=True)
                sequence_str = " → ".join([f"P{i}" for i in st.session_state.safe_sequence])
                st.success(f"**Safe sequence:** {sequence_str}")
                st.markdown("This sequence ensures all processes can complete without deadlock.")
            
            # Deadlocked Processes
            if st.session_state.has_deadlock and st.session_state.deadlocked_processes:
                st.markdown("""
                <div class="custom-card">
                    <h3 style="color: #EF4444; margin-bottom: 1rem;">❌ Deadlocked Processes</h3>
                </div>
                """, unsafe_allow_html=True)
                deadlocked_str = ", ".join([f"P{i}" for i in st.session_state.deadlocked_processes])
                st.error(f"**Deadlocked processes:** {deadlocked_str}")
                st.markdown("These processes cannot proceed and are in a deadlock state.")
            
            # Need Matrix
            st.markdown("""
            <div class="custom-card">
                <h3 style="color: var(--dark-purple); margin-bottom: 0.5rem;">🧮 Need Matrix</h3>
                <p style="color: var(--primary-purple); margin-bottom: 1rem;">Calculated as: Need[i][j] = Max[i][j] - Allocation[i][j]</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Ensure need matrix dimensions match current configuration
            if len(st.session_state.need_matrix) == simulator.processes:
                need_df = pd.DataFrame(st.session_state.need_matrix,
                                      index=[f"🧮 Process {i}" for i in range(simulator.processes)],
                                      columns=[f"🔹 Resource {j}" for j in range(simulator.resources)])
            else:
                st.error("⚠️ Matrix dimensions don't match current configuration. Please run simulation again.")
                need_df = pd.DataFrame()
            
            # Apply color coding
            styled_need = need_df.style.apply(
                lambda row: [color_code_status(val, idx, st.session_state.deadlocked_processes, st.session_state.safe_sequence) 
                           for idx, val in enumerate(row)],
                axis=1
            )
            st.dataframe(styled_need, use_container_width=True)
            
            # Current State Summary
            st.subheader("📋 Current State Summary")
            
            summary_data = {
                'Process': [f"P{i}" for i in range(simulator.processes)],
                'Status': [],
                'Allocated': [],
                'Max Need': [],
                'Need': []
            }
            
            for i in range(simulator.processes):
                if i in st.session_state.deadlocked_processes:
                    summary_data['Status'].append("❌ Deadlocked")
                elif i in st.session_state.safe_sequence:
                    summary_data['Status'].append("✅ Safe")
                else:
                    summary_data['Status'].append("⏳ Waiting")
                
                # Ensure we have valid allocation and max_need data
                allocated_sum = sum(simulator.allocation[i]) if i < len(simulator.allocation) else 0
                max_need_sum = sum(simulator.max_need[i]) if i < len(simulator.max_need) else 0
                
                summary_data['Allocated'].append(allocated_sum)
                summary_data['Max Need'].append(max_need_sum)
                
                # Safely access need_matrix with bounds checking
                if i < len(st.session_state.need_matrix):
                    need_sum = sum(st.session_state.need_matrix[i])
                else:
                    need_sum = 0
                summary_data['Need'].append(need_sum)
            
            summary_df = pd.DataFrame(summary_data)
            st.dataframe(summary_df, use_container_width=True)
            
        else:
            st.info("👆 Please run the simulation first using the 'Run Deadlock Detection' button.")
    
    with tab4:
        st.markdown("""
        <div class="custom-card">
            <h2 style="color: var(--dark-purple); margin-bottom: 0.5rem;">ℹ️ About This Simulator</h2>
            <p style="color: var(--primary-purple); margin-bottom: 1rem;">Learn about the Deadlock & Resource Allocation Simulator</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="custom-card">
            <h3 style="color: var(--dark-purple); margin-bottom: 1rem;">🔒 Deadlock & Resource Allocation Simulator</h3>
            <p style="color: var(--primary-purple); margin-bottom: 1.5rem; font-size: 1.1rem;">
                This interactive dashboard demonstrates deadlock detection using the <strong>Banker's Algorithm</strong>, 
                a classic algorithm for deadlock avoidance in operating systems.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="custom-card">
                <h4 style="color: var(--dark-purple); margin-bottom: 1rem;">🎯 Key Features:</h4>
                <ul style="color: var(--primary-purple); line-height: 1.8;">
                    <li><strong>Interactive Input</strong>: Configure processes, resources, and allocation matrices</li>
                    <li><strong>Banker's Algorithm</strong>: Implements the complete safety algorithm</li>
                    <li><strong>Visual Results</strong>: Color-coded status indicators and clear result displays</li>
                    <li><strong>Real-time Simulation</strong>: Immediate feedback on system safety</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="custom-card">
                <h4 style="color: var(--dark-purple); margin-bottom: 1rem;">🧮 Algorithm Details:</h4>
                <p style="color: var(--primary-purple); margin-bottom: 1rem;">The Banker's Algorithm works by:</p>
                <ol style="color: var(--primary-purple); line-height: 1.8;">
                    <li>Calculating the <strong>need matrix</strong> (Max - Allocation)</li>
                    <li>Finding a <strong>safe sequence</strong> where all processes can complete</li>
                    <li>If no safe sequence exists, <strong>deadlock is detected</strong></li>
                </ol>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="custom-card">
            <h4 style="color: var(--primary-blue); margin-bottom: 1rem;">🎨 Vibrant Color Coding System:</h4>
            <div style="display: flex; gap: 1.5rem; flex-wrap: wrap;">
                <div style="flex: 1; min-width: 200px;">
                    <div style="background: linear-gradient(135deg, #dcfce7, #bbf7d0); color: #16a34a; padding: 1rem; border-radius: 15px; text-align: center; box-shadow: 0 8px 25px rgba(22, 163, 74, 0.2); border: 2px solid rgba(22, 163, 74, 0.3);">
                        🟢 <strong>Vibrant Green</strong><br>Safe processes (can complete)
                    </div>
                </div>
                <div style="flex: 1; min-width: 200px;">
                    <div style="background: linear-gradient(135deg, #dbeafe, #bfdbfe); color: #2563eb; padding: 1rem; border-radius: 15px; text-align: center; box-shadow: 0 8px 25px rgba(37, 99, 235, 0.2); border: 2px solid rgba(37, 99, 235, 0.3);">
                        🔵 <strong>Ocean Blue</strong><br>Waiting processes
                    </div>
                </div>
                <div style="flex: 1; min-width: 200px;">
                    <div style="background: linear-gradient(135deg, #fee2e2, #fecaca); color: #dc2626; padding: 1rem; border-radius: 15px; text-align: center; box-shadow: 0 8px 25px rgba(220, 38, 38, 0.2); border: 2px solid rgba(220, 38, 38, 0.3);">
                        🔴 <strong>Coral Red</strong><br>Deadlocked processes
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="custom-card">
            <h4 style="color: var(--primary-blue); margin-bottom: 1rem;">🔧 Technical Implementation:</h4>
            <ul style="color: var(--accent-teal); line-height: 1.8;">
                <li>Built with <strong>Streamlit</strong> for interactive web interface</li>
                <li>Pure <strong>Python</strong> implementation with no external dependencies</li>
                <li><strong>Banker's Algorithm</strong> for deadlock detection</li>
                <li><strong>Pandas</strong> for data manipulation and display</li>
                <li>Custom <strong>CSS styling</strong> with vibrant multi-color theme</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="custom-card" style="background: var(--gradient-secondary); border-left: 6px solid var(--pink-accent);">
            <h4 style="color: white; margin-bottom: 1rem;">💡 Pro Tip:</h4>
            <p style="color: white; margin: 0; font-size: 1.1rem; text-shadow: 0 1px 2px rgba(0,0,0,0.3);">
                Try modifying the allocation and maximum need matrices to see different deadlock scenarios! 
                Experiment with different values to understand how the Banker's Algorithm works in practice.
            </p>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
