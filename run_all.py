import subprocess
import time

def run_in_terminal(command, title, working_dir=None):
    """Run a command in a new terminal window"""
    if working_dir:
        command = f"cd {working_dir} && {command}"

    # For GNOME-based terminals (Ubuntu, Fedora, Garuda, etc.)
    terminal_cmd = [
        "ptyxis",
        "--title", title,
        "--", "bash", "-c", f"{command}; exec bash"
    ]

    # For other terminals, you might need to adjust this
    # For xterm: ["xterm", "-title", title, "-e", "bash", "-c", command]
    # For konsole: ["konsole", "--title", title, "-e", "bash", "-c", command]

    try:
        subprocess.Popen(terminal_cmd)
        print(f"Started {title} in new terminal")
        return True
    except Exception as e:
        print(f"Failed to start {title}: {e}")
        return False

def main():
    print("Starting Supply Chain System in separate terminals...")

    # Start Redis if not already running
    try:
        subprocess.run(["sudo", "systemctl", "start", "redis"], check=True)
        print("Redis started")
        time.sleep(1)  # Give Redis time to start
    except:
        print("Redis may already be running")

    # Start components in separate terminals
    run_in_terminal("python main.py", "Simulator", "simulator")
    time.sleep(2)  # Wait for simulator to initialize

    run_in_terminal("python simple_agent.py", "Product Agent", "mas/agents")
    run_in_terminal("python LogisticAgent.py", "Logistics Agent", "mas/agents")

    print("All components started in separate terminals!")
    print("You can now see each component's output in its own window.")
    print("Close the terminal windows to stop individual components.")

if __name__ == "__main__":
    main()
